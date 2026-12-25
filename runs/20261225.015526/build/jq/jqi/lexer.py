"""Tokenization of jq programs (LANG-001), following upstream ``sources/lexer.l``.

Each step tries every rule that is active in the current start state, takes the longest match,
and among equal lengths takes the earlier rule. A state stack tracks brackets, string
interpolation, strings and comments, as flex start conditions do.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from jqi.decoder import JsonError, decode_json_string
from jqi.errors import CompileError
from jqi.values import JNum

__all__ = ["Token", "tokenize"]

_KEYWORDS = [
    "as", "import", "include", "module", "def", "if", "then", "else", "elif", "and", "or",
    "end", "reduce", "foreach", "try", "catch", "label", "break",
]
_MULTI_OPERATORS = [
    "!=", "==", "//", "$__loc__", "|=", "+=", "-=", "*=", "/=", "%=", "//=", "<=", ">=", "..", "?//",
]
_SINGLE_CHARACTERS = [".", "?", "=", ";", ",", ":", "|", "+", "-", "*", "/", "%", "$", "<", ">"]

# Start states. INITIAL and the three bracket states and the interpolation state are inclusive:
# the normal rules apply in them. STRING and COMMENT are exclusive.
_NORMAL = frozenset({"INITIAL", "PAREN", "BRACKET", "BRACE", "QQINTERP"})
_STRING = frozenset({"STRING"})
_COMMENT = frozenset({"COMMENT"})

_OPENERS = {"(": "PAREN", "[": "BRACKET", "{": "BRACE"}
_CLOSERS = {"PAREN": ")", "BRACKET": "]", "BRACE": "}", "QQINTERP": ")"}


@dataclass(frozen=True, slots=True)
class Token:
    """One lexical token. ``start`` and ``end`` are character offsets, ``end`` exclusive."""

    kind: str
    value: Any
    start: int
    end: int
    line: int


Action = Callable[["_Lexer", str], "tuple[str, Any] | None"]


@dataclass(frozen=True, slots=True)
class _Rule:
    pattern: re.Pattern[str]
    scopes: frozenset[str]
    action: Action


class _Lexer:
    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0
        self.line = 1
        self.stack: list[str] = []

    def state(self) -> str:
        return self.stack[-1] if self.stack else "INITIAL"

    def run(self) -> list[Token]:
        tokens: list[Token] = []
        text = self.text
        while self.pos < len(text):
            state = self.state()
            best: tuple[_Rule, re.Match[str]] | None = None
            best_length = 0
            for rule in _RULES:
                if state not in rule.scopes:
                    continue
                match = rule.pattern.match(text, self.pos)
                if match is not None and match.end() - self.pos > best_length:
                    best = (rule, match)
                    best_length = match.end() - self.pos
            if best is None:  # every character is covered by a rule; kept as a guard
                raise CompileError(f"invalid character at line {self.line}")
            rule, match = best
            lexeme = match.group()
            start, line = self.pos, self.line
            self.pos = match.end()
            self.line += lexeme.count("\n")
            result = rule.action(self, lexeme)
            if result is not None:
                kind, value = result
                tokens.append(Token(kind, value, start, self.pos, line))
        return tokens


# --- actions ---------------------------------------------------------------------------------


def _plain(kind: str) -> Action:
    return lambda lexer, lexeme: (kind, None)


def _ident(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    return ("IDENT", lexeme)


def _field(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    return ("FIELD", lexeme[1:])


def _binding(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    return ("BINDING", lexeme[1:])


def _format(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    return ("FORMAT", lexeme[1:])


def _literal(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    return ("LITERAL", JNum(float(lexeme), lexeme))


def _skip(lexer: _Lexer, lexeme: str) -> None:
    return None


def _comment_start(lexer: _Lexer, lexeme: str) -> None:
    lexer.stack.append("COMMENT")
    return None


def _comment_end(lexer: _Lexer, lexeme: str) -> None:
    lexer.stack.pop()
    return None


def _open(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    lexer.stack.append(_OPENERS[lexeme])
    return (lexeme, None)


def _close(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    state = lexer.state()
    if _CLOSERS.get(state) != lexeme:
        raise CompileError(f"invalid character '{lexeme}' at line {lexer.line}")
    lexer.stack.pop()
    return ("QQSTRING_INTERP_END" if state == "QQINTERP" else lexeme, None)


def _string_open(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    lexer.stack.append("STRING")
    return ("QQSTRING_START", None)


def _string_close(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    lexer.stack.pop()
    return ("QQSTRING_END", None)


def _interpolation_open(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    lexer.stack.append("QQINTERP")
    return ("QQSTRING_INTERP_START", None)


def _string_text(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    return ("QQSTRING_TEXT", lexeme)


def _string_escapes(lexer: _Lexer, lexeme: str) -> tuple[str, Any]:
    try:
        decoded = decode_json_string('"' + lexeme + '"')
    except JsonError as error:
        raise CompileError(f"invalid escape in string at line {lexer.line}") from error
    return ("QQSTRING_TEXT", decoded)


def _invalid(lexer: _Lexer, lexeme: str) -> None:
    raise CompileError(f"invalid character {lexeme!r} at line {lexer.line}")


# --- rules, in lexer.l order -----------------------------------------------------------------

_RULES: list[_Rule] = []


def _rule(pattern: str, action: Action, scopes: frozenset[str] = _NORMAL) -> None:
    _RULES.append(_Rule(re.compile(pattern), scopes, action))


_rule(r"#", _comment_start)
_rule(r"\\(?:\\|\r?\n)|.", _skip, _COMMENT)
_rule(r"\r?\n", _comment_end, _COMMENT)

for _word in _KEYWORDS + _MULTI_OPERATORS:
    _rule(re.escape(_word), _plain(_word))
for _char in _SINGLE_CHARACTERS:
    _rule(re.escape(_char), _plain(_char))

_rule(r"[\[{(]", _open)
_rule(r"[\]})]", _close)
_rule(r"@[a-zA-Z0-9_]+", _format)
_rule(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", _literal)
_rule(r'"', _string_open)

_rule(r"\\\(", _interpolation_open, _STRING)
_rule(r'"', _string_close, _STRING)
_rule(r"(?:\\[^u(]|\\u[a-zA-Z0-9]{0,4})+", _string_escapes, _STRING)
_rule(r'[^\\"]+', _string_text, _STRING)

_rule(r"(?:[a-zA-Z_][a-zA-Z_0-9]*::)*[a-zA-Z_][a-zA-Z_0-9]*", _ident)
_rule(r"\.[a-zA-Z_][a-zA-Z_0-9]*", _field)
_rule(r"\$(?:[a-zA-Z_][a-zA-Z_0-9]*::)*[a-zA-Z_][a-zA-Z_0-9]*", _binding)
_rule(r"[ \r\n\t]+", _skip)
_rule(r".", _invalid, _NORMAL | _STRING)


def tokenize(program: str) -> list[Token]:
    """Return the tokens of ``program``, with no end-of-input token.

    A character that no rule accepts, a closer that does not match the innermost opener, or an
    invalid string escape raises ``CompileError``. An unterminated string or an unclosed bracket
    yields the tokens read so far; the parser rejects those.
    """
    return _Lexer(program).run()
