"""Tokenizer for jq programs, following the rules of sources/lexer.l.

Matching is longest match; on a tie the rule listed earlier wins, as flex does. Rules are listed
in the same order as lexer.l so that ties resolve the same way (for example ``and`` is a keyword
and ``andy`` is an identifier).

Start states mirror lexer.l. ``INITIAL``, ``IN_PAREN``, ``IN_BRACKET``, ``IN_BRACE`` and
``IN_QQINTERP`` are inclusive: the code rules apply in each of them. ``IN_QQSTRING`` and
``IN_COMMENT`` are exclusive: only their own rules apply.
"""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass

from jqi import jsonio
from jqi.values import JqError, Number

__all__ = ["CompileError", "Token", "tokenize"]


class CompileError(Exception):
    """The single compile error type of the front end."""


@dataclass(frozen=True, slots=True)
class Token:
    """One lexical token. ``start``/``end`` are character offsets; ``line`` is 1-based."""

    kind: str
    value: object
    start: int
    end: int
    line: int


# ----- rules -------------------------------------------------------------------------------

_KEYWORD_AND_OPERATOR_KINDS = (
    "!=", "==", "as", "import", "include", "module", "def", "if", "then", "else", "elif",
    "and", "or", "end", "reduce", "foreach", "//", "try", "catch", "label", "break",
    "$__loc__", "|=", "+=", "-=", "*=", "/=", "%=", "//=", "<=", ">=", "..", "?//",
)

_NUMBER = r"([0-9]+(\.[0-9]*)?|\.[0-9]+)([eE][+-]?[0-9]+)?"
_IDENT = r"([a-zA-Z_][a-zA-Z_0-9]*::)*[a-zA-Z_][a-zA-Z_0-9]*"

# Code rules, active in INITIAL and in the inclusive states. Order matches lexer.l.
_CODE_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"#"), "comment"),
    *((re.compile(re.escape(text)), "op") for text in _KEYWORD_AND_OPERATOR_KINDS),
    *((re.compile(re.escape(text)), "op") for text in ".?=;,:|+-*/%$<>"),
    (re.compile(r"[\[{(]"), "enter"),
    (re.compile(r"[\]})]"), "exit"),
    (re.compile(r"@[a-zA-Z0-9_]+"), "format"),
    (re.compile(_NUMBER), "literal"),
    (re.compile(r'"'), "qq_open"),
    (re.compile(_IDENT), "ident"),
    (re.compile(r"\.[a-zA-Z_][a-zA-Z_0-9]*"), "field"),
    (re.compile(r"\$(?:[a-zA-Z_][a-zA-Z_0-9]*::)*[a-zA-Z_][a-zA-Z_0-9]*"), "binding"),
    (re.compile(r"[ \r\n\t]+"), "skip"),
    (re.compile(r"."), "invalid"),
)

# Rules of IN_QQSTRING (exclusive).
_STRING_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\\\("), "interp_open"),
    (re.compile(r'"'), "qq_close"),
    (re.compile(r"(?:\\[^u(]|\\u[a-zA-Z0-9]{0,4})+"), "escape"),
    (re.compile(r'[^\\"]+'), "text"),
    (re.compile(r"."), "invalid"),
)

# Rules of IN_COMMENT (exclusive). Comments end at LF or CRLF unless the line ends in an odd
# number of backslashes, which continues the comment onto the next line.
_COMMENT_END = re.compile(r"\r?\n")
_COMMENT_BODY = re.compile(r"\\(?:\\|\r?\n)|.")

_OPENERS = {"(": "IN_PAREN", "[": "IN_BRACKET", "{": "IN_BRACE"}
_CLOSERS = {"IN_PAREN": ")", "IN_BRACKET": "]", "IN_BRACE": "}"}


class _Scanner:
    def __init__(self, source: str) -> None:
        self.source = source
        self.pos = 0
        self.stack = ["INITIAL"]
        self.tokens: list[Token] = []
        self.newlines = [i for i, char in enumerate(source) if char == "\n"]

    @property
    def state(self) -> str:
        return self.stack[-1]

    def run(self) -> list[Token]:
        source = self.source
        while self.pos < len(source):
            if self.state == "IN_COMMENT":
                self._comment()
                continue
            rules = _STRING_RULES if self.state == "IN_QQSTRING" else _CODE_RULES
            name, text = self._longest(rules)
            start = self.pos
            self.pos += len(text)
            token = self._handle(name, text, start)
            if token is not None:
                self.tokens.append(token)
        self.tokens.append(self._token("EOF", None, len(source), len(source)))
        return self.tokens

    def _longest(self, rules: tuple[tuple[re.Pattern[str], str], ...]) -> tuple[str, str]:
        best_name, best_text = "", ""
        for pattern, name in rules:
            match = pattern.match(self.source, self.pos)
            if match is not None and len(match.group(0)) > len(best_text):
                best_name, best_text = name, match.group(0)
        if not best_text:  # unreachable: every state has a rule matching any character
            raise CompileError(f"line {self._line(self.pos)}: no lexer rule matches")
        return best_name, best_text

    def _comment(self) -> None:
        match = _COMMENT_END.match(self.source, self.pos)
        if match is not None:
            self.pos = match.end()
            self.stack.pop()
            return
        self.pos = _COMMENT_BODY.match(self.source, self.pos).end()

    def _line(self, offset: int) -> int:
        return bisect.bisect_left(self.newlines, offset) + 1

    def _token(self, kind: str, value: object, start: int, end: int) -> Token:
        return Token(kind, value, start, end, self._line(start))

    def _handle(self, name: str, text: str, start: int) -> Token | None:
        end = start + len(text)
        if name == "skip":
            return None
        if name == "comment":
            self.stack.append("IN_COMMENT")
            return None
        if name == "op":
            return self._token(text, None, start, end)
        if name == "enter":
            self.stack.append(_OPENERS[text])
            return self._token(text, None, start, end)
        if name == "exit":
            return self._exit(text, start, end)
        if name == "format":
            return self._token("FORMAT", text[1:], start, end)
        if name == "literal":
            return self._token("LITERAL", Number(text), start, end)
        if name == "qq_open":
            self.stack.append("IN_QQSTRING")
            return self._token("QQSTRING_START", None, start, end)
        if name == "ident":
            return self._token("IDENT", text, start, end)
        if name == "field":
            return self._token("FIELD", text[1:], start, end)
        if name == "binding":
            return self._token("BINDING", text[1:], start, end)
        if name == "interp_open":
            self.stack.append("IN_QQINTERP")
            return self._token("QQSTRING_INTERP_START", None, start, end)
        if name == "qq_close":
            self.stack.pop()
            return self._token("QQSTRING_END", None, start, end)
        if name == "escape":
            return self._token("QQSTRING_TEXT", self._decode(text, start), start, end)
        if name == "text":
            return self._token("QQSTRING_TEXT", text, start, end)
        if name == "invalid":
            return self._token("INVALID_CHARACTER", None, start, end)
        raise AssertionError(f"unknown rule {name}")  # pragma: no cover

    def _exit(self, text: str, start: int, end: int) -> Token:
        state = self.state
        if state == "IN_QQINTERP" and text == ")":
            self.stack.pop()
            return self._token("QQSTRING_INTERP_END", None, start, end)
        if _CLOSERS.get(state) == text:
            self.stack.pop()
            return self._token(text, None, start, end)
        # A mismatched closer is rejected and, as in lexer.l, does not pop the state.
        return self._token("INVALID_CHARACTER", None, start, end)

    def _decode(self, text: str, start: int) -> str:
        try:
            value = jsonio.parse_value(f'"{text}"')
        except JqError:
            raise CompileError(
                f"line {self._line(start)}: invalid escape sequence in string: {text}"
            ) from None
        assert isinstance(value, str)
        return value


def tokenize(source: str) -> list[Token]:
    """Tokenize jq program text. The list always ends with one ``EOF`` token."""
    return _Scanner(source).run()
