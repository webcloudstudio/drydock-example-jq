"""Tokenizer for jq programs, following ``sources/lexer.l``.

Rules that match the same text keep the earlier rule's token, as flex does. Keywords are listed
before identifiers, so ``if`` is the keyword and ``iffy`` is an identifier.

A state stack tracks the open ``(``, ``[``, ``{`` and string interpolations ``\\(``. A closer that
does not match the innermost open item is an invalid character. A string body is its own mode:
text runs, escapes and interpolations are tokens, and a quote closes the string.

Each token's ``kind`` is a keyword's text (``"if"``), a punctuation string (``"|"``), or one of the
upper-case names below. The end of input is the kind ``"EOF"``.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from jqlang.errors import CompileError
from jqlang.values import Number

IDENT = "IDENT"
FIELD = "FIELD"
BINDING = "BINDING"
LITERAL = "LITERAL"
FORMAT = "FORMAT"
LOC = "$__loc__"
REC = ".."
EOF = "EOF"
QQSTRING_START = "QQSTRING_START"
QQSTRING_TEXT = "QQSTRING_TEXT"
QQSTRING_INTERP_START = "QQSTRING_INTERP_START"
QQSTRING_INTERP_END = "QQSTRING_INTERP_END"
QQSTRING_END = "QQSTRING_END"

KEYWORDS = frozenset(
    {
        "as", "def", "module", "import", "include", "if", "then", "else", "elif", "and", "or",
        "end", "reduce", "foreach", "try", "catch", "label", "break",
    }
)

_OPERATORS = sorted(
    [
        "!=", "==", "//", "?//", "//=", "|=", "+=", "-=", "*=", "/=", "%=", "<=", ">=",
        ".", "?", "=", ";", ",", ":", "|", "+", "-", "*", "/", "%", "$", "<", ">",
    ],
    key=len,
    reverse=True,
)

_IDENT_RE = re.compile(r"(?:[a-zA-Z_][a-zA-Z_0-9]*::)*[a-zA-Z_][a-zA-Z_0-9]*")
_BINDING_RE = re.compile(r"\$(?:[a-zA-Z_][a-zA-Z_0-9]*::)*[a-zA-Z_][a-zA-Z_0-9]*")
_FIELD_RE = re.compile(r"\.[a-zA-Z_][a-zA-Z_0-9]*")
_FORMAT_RE = re.compile(r"@[a-zA-Z0-9_]+")
_NUMBER_RE = re.compile(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")

# Open brackets on the state stack. A string body and an interpolation are separate entries.
_PAREN = "("
_BRACKET = "["
_BRACE = "{"
_INTERP = "interp"
_STRING = "string"

_CLOSER_OPENS = {")": _PAREN, "]": _BRACKET, "}": _BRACE}


@dataclass(frozen=True)
class Token:
    """One lexical token. ``value`` holds the name, text, or number for the kinds that carry one."""

    kind: str
    value: Any
    pos: int


def tokenize(source: str) -> list[Token]:
    """Return every token of ``source``, ending with an ``EOF`` token.

    Raises :class:`jqlang.errors.CompileError` for an invalid character, a closer that does not
    match, an invalid escape in a string, or an unterminated string.
    """
    tokens: list[Token] = []
    stack: list[str] = []
    n = len(source)
    i = 0
    while True:
        if stack and stack[-1] == _STRING:
            i = _string_token(source, i, stack, tokens)
            continue
        if i >= n:
            break
        c = source[i]
        if c in " \r\n\t":
            i += 1
            continue
        if c == "#":
            i = _skip_comment(source, i)
            continue
        if "0" <= c <= "9" or (c == "." and i + 1 < n and "0" <= source[i + 1] <= "9"):
            m = _NUMBER_RE.match(source, i)
            assert m is not None
            tokens.append(Token(LITERAL, Number(m.group()), i))
            i = m.end()
            continue
        if c.isascii() and (c.isalpha() or c == "_"):
            m = _IDENT_RE.match(source, i)
            assert m is not None
            text = m.group()
            kind = text if text in KEYWORDS else IDENT
            tokens.append(Token(kind, text, i))
            i = m.end()
            continue
        if c == "$":
            m = _BINDING_RE.match(source, i)
            if m is None:
                tokens.append(Token("$", "$", i))
                i += 1
            elif m.group() == "$__loc__":
                tokens.append(Token(LOC, LOC, i))
                i = m.end()
            else:
                tokens.append(Token(BINDING, m.group()[1:], i))
                i = m.end()
            continue
        if c == "@":
            m = _FORMAT_RE.match(source, i)
            if m is None:
                raise CompileError(f"invalid character '@' at offset {i}")
            tokens.append(Token(FORMAT, m.group()[1:], i))
            i = m.end()
            continue
        if c == ".":
            if source.startswith("..", i):
                tokens.append(Token(REC, REC, i))
                i += 2
                continue
            m = _FIELD_RE.match(source, i)
            if m is not None:
                tokens.append(Token(FIELD, m.group()[1:], i))
                i = m.end()
                continue
            tokens.append(Token(".", ".", i))
            i += 1
            continue
        if c == '"':
            stack.append(_STRING)
            tokens.append(Token(QQSTRING_START, '"', i))
            i += 1
            continue
        if c in "([{":
            stack.append({"(": _PAREN, "[": _BRACKET, "{": _BRACE}[c])
            tokens.append(Token(c, c, i))
            i += 1
            continue
        if c in _CLOSER_OPENS:
            i = _close(c, i, stack, tokens)
            continue
        for op in _OPERATORS:
            if source.startswith(op, i):
                tokens.append(Token(op, op, i))
                i += len(op)
                break
        else:
            raise CompileError(f"invalid character {c!r} at offset {i}")

    if stack and stack[-1] == _STRING:  # pragma: no cover - handled inside _string_token
        raise CompileError("unterminated string")
    tokens.append(Token(EOF, None, n))
    return tokens


def _close(c: str, i: int, stack: list[str], tokens: list[Token]) -> int:
    """Emit the token for a closer, popping the state it closes."""
    top = stack[-1] if stack else None
    if c == ")" and top == _INTERP:
        stack.pop()
        tokens.append(Token(QQSTRING_INTERP_END, ")", i))
        return i + 1
    if top is not None and top == _CLOSER_OPENS[c]:
        stack.pop()
        tokens.append(Token(c, c, i))
        return i + 1
    raise CompileError(f"invalid character {c!r} at offset {i}")


def _skip_comment(source: str, i: int) -> int:
    """Return the offset just past a ``#`` comment that starts at ``i``.

    The comment ends after the first newline that is not continued. A backslash pair is consumed
    as a unit, so a line that ends in an odd number of backslashes continues the comment onto the
    next line, as ``\\\\\\n`` and ``\\\\\\r\\n`` do in ``lexer.l``.
    """
    n = len(source)
    j = i + 1
    while j < n:
        c = source[j]
        if c == "\\":
            if j + 1 < n and source[j + 1] == "\\":
                j += 2
            elif j + 1 < n and source[j + 1] == "\n":
                j += 2
            elif source.startswith("\r\n", j + 1):
                j += 3
            else:
                j += 1
            continue
        if c == "\n":
            return j + 1
        j += 1
    return n


def _string_token(source: str, i: int, stack: list[str], tokens: list[Token]) -> int:
    """Emit one token from inside a string body and return the next offset."""
    n = len(source)
    if i >= n:
        raise CompileError("unterminated string")
    if source.startswith("\\(", i):
        stack.append(_INTERP)
        tokens.append(Token(QQSTRING_INTERP_START, "\\(", i))
        return i + 2
    c = source[i]
    if c == '"':
        stack.pop()
        tokens.append(Token(QQSTRING_END, '"', i))
        return i + 1
    if c == "\\":
        end = _escape_run_end(source, i)
        tokens.append(Token(QQSTRING_TEXT, _decode_escapes(source[i:end], i), i))
        return end
    j = i
    while j < n and source[j] not in '\\"':
        j += 1
    tokens.append(Token(QQSTRING_TEXT, source[i:j], i))
    return j


def _escape_run_end(source: str, i: int) -> int:
    """Return the end of a run of escapes starting at ``i``, as ``(\\\\[^u(]|\\\\u[a-zA-Z0-9]{0,4})+``."""
    n = len(source)
    j = i
    while j < n and source[j] == "\\" and not source.startswith("\\(", j):
        if j + 1 >= n:
            raise CompileError(f"invalid escape at offset {j}")
        if source[j + 1] == "u":
            k = j + 2
            while k < n and k < j + 6 and source[k].isascii() and source[k].isalnum():
                k += 1
            j = k
        else:
            j += 2
    return j


def _decode_escapes(raw: str, pos: int) -> str:
    """Decode a run of JSON escapes. A malformed escape is a compile error."""
    try:
        return json.loads('"' + raw + '"')
    except ValueError:
        raise CompileError(f"invalid escape {raw!r} at offset {pos}") from None
