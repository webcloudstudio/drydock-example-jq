"""jq-specific JSON reader and writer.

Both directions use explicit stacks, never Python recursion. The reader accepts jq's number
forms and the NaN and Infinity spellings; the writer keeps unmodified number literals when asked.
"""

from __future__ import annotations

import re
from typing import Iterator, NamedTuple

from jqi.values import JqError, Number, format_number, type_name

__all__ = ["parse_stream", "parse_value", "parse_number", "dumps"]

MAX_DEPTH = 10000
DEPTH_MESSAGE = "Exceeds depth limit for parsing"
SKIPPED_TEXT = "<skipped: too deep>"
BOM = "\ufeff"

_WHITESPACE = " \t\r\n"
_DELIMITERS = "[]{},:\""
_PUNCTUATION = "[]{},:"

_NUMBER = re.compile(r"[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
_NON_FINITE = re.compile(r"[+-]?(?:nan|infinity|inf)", re.IGNORECASE)
_LITERAL_JSON_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_STRING_SPECIAL = re.compile(r'["\\]')
_HEX4 = re.compile(r"[0-9a-fA-F]{4}")
_ESCAPES = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
_WRITE_ESCAPE = re.compile(r'["\\\x00-\x1f\x7f]')
_WRITE_ESCAPES = {'"': '\\"', "\\": "\\\\", "\n": "\\n", "\r": "\\r", "\t": "\\t", "\b": "\\b", "\f": "\\f"}

_STRING, _PUNCT, _BARE = "string", "punct", "bare"


class _Token(NamedTuple):
    kind: str
    value: object
    pos: int  # index used for error reporting
    eof: bool  # the token ended at the end of input


def parse_number(text: str) -> Number | None:
    """Number when the whole string is a jq number (or NaN/Infinity), otherwise None."""
    if _NUMBER.fullmatch(text) or _NON_FINITE.fullmatch(text):
        return Number(text)
    return None


class _Reader:
    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 1 if text.startswith(BOM) else 0

    # ----- errors -------------------------------------------------------------------------

    def _error_at(self, reason: str, pos: int, eof: bool) -> JqError:
        text = self.text
        pos = min(pos, max(len(text) - 1, 0))
        line = text.count("\n", 0, pos) + 1
        column = pos - text.rfind("\n", 0, pos)
        at_eof = " at EOF" if eof else ""
        return JqError(f"{reason}{at_eof} at line {line}, column {column}")

    def _error_eof(self, reason: str) -> JqError:
        return self._error_at(reason, len(self.text) - 1, eof=True)

    def _error(self, reason: str, token: _Token | None) -> JqError:
        if token is None:
            return self._error_eof(reason)
        return self._error_at(reason, token.pos, token.eof)

    # ----- tokens -------------------------------------------------------------------------

    def at_end(self) -> bool:
        text, pos = self.text, self.pos
        while pos < len(text) and text[pos] in _WHITESPACE:
            pos += 1
        self.pos = pos
        return pos >= len(text)

    def _next(self) -> _Token | None:
        if self.at_end():
            return None
        text, start = self.text, self.pos
        if text[start] in _PUNCTUATION:
            self.pos = start + 1
            return _Token(_PUNCT, text[start], start, False)
        if text[start] == '"':
            value, end = self._string(start)
            self.pos = end
            return _Token(_STRING, value, start, False)
        end = start
        n = len(text)
        while end < n and text[end] not in _WHITESPACE and text[end] not in _DELIMITERS:
            end += 1
        self.pos = end
        if end == n:
            return _Token(_BARE, text[start:end], n - 1, True)
        return _Token(_BARE, text[start:end], end, False)

    def _string(self, start: int) -> tuple[str, int]:
        text = self.text
        parts: list[str] = []
        i = start + 1
        while True:
            found = _STRING_SPECIAL.search(text, i)
            if found is None:
                raise self._error_eof("Unfinished string")
            j = found.start()
            parts.append(text[i:j])
            if text[j] == '"':
                return "".join(parts), j + 1
            if j + 1 >= len(text):
                raise self._error_eof("Unfinished string")
            escape = text[j + 1]
            if escape in _ESCAPES:
                parts.append(_ESCAPES[escape])
                i = j + 2
            elif escape == "u":
                code, i = self._unicode_escape(j + 2)
                parts.append(code)
            else:
                raise self._error_at("Invalid escape", j + 1, False)

    def _unicode_escape(self, at: int) -> tuple[str, int]:
        text = self.text
        if not _HEX4.fullmatch(text, at, at + 4):
            raise self._error_at("Invalid \\uXXXX escape", at - 1, False)
        code = int(text[at : at + 4], 16)
        end = at + 4
        if 0xD800 <= code <= 0xDBFF:
            low = None
            if text.startswith("\\u", end) and _HEX4.fullmatch(text, end + 2, end + 6):
                low = int(text[end + 2 : end + 6], 16)
            if low is not None and 0xDC00 <= low <= 0xDFFF:
                code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                end += 6
            else:
                code = 0xFFFD
        elif 0xDC00 <= code <= 0xDFFF:
            code = 0xFFFD
        return chr(code), end

    # ----- values -------------------------------------------------------------------------

    def _scalar(self, token: _Token) -> object:
        word = token.value
        if word == "null":
            return None
        if word == "true":
            return True
        if word == "false":
            return False
        number = parse_number(word)
        if number is not None:
            return number
        if word[0] in "tfn" and not word.lower().startswith("nan"):
            raise self._error("Invalid literal", token)
        raise self._error("Invalid numeric literal", token)

    def _member_key(self, token: _Token | None) -> tuple[str, _Token | None]:
        """Read ``"key" :`` and return the key with the first token of its value."""
        if token is None or token.kind != _STRING:
            got = "end of input" if token is None else str(token.value[0])
            raise self._error(f'Invalid string literal; expected ", but got {got}', token)
        colon = self._next()
        if colon is None:
            raise self._error_eof("Objects must consist of key:value pairs")
        if colon.kind != _PUNCT or colon.value != ":":
            raise self._error("Objects must consist of key:value pairs", colon)
        return token.value, self._next()

    def read_one(self) -> object:
        """Read one complete value starting at the current position."""
        stack: list[list] = []  # frames: [opening char, container, pending key]
        token = self._next()
        while True:
            # Expecting the first token of a value.
            if token is None:
                raise self._error_eof("Unfinished JSON term")
            if token.kind == _PUNCT and token.value in "[{":
                if len(stack) >= MAX_DEPTH:
                    raise JqError(DEPTH_MESSAGE)
                opener = token.value
                container: list | dict = [] if opener == "[" else {}
                frame = [opener, container, None]
                stack.append(frame)
                token = self._next()
                if token is None:
                    raise self._error_eof("Unfinished JSON term")
                closer = "]" if opener == "[" else "}"
                if token.kind == _PUNCT and token.value == closer:
                    stack.pop()
                    value: object = container
                else:
                    if opener == "{":
                        frame[2], token = self._member_key(token)
                    continue
            elif token.kind == _STRING:
                value = token.value
            elif token.kind == _BARE:
                value = self._scalar(token)
            else:
                raise self._error(f"Unexpected '{token.value}'", token)

            # A value is complete: attach it to its parent, closing containers as needed.
            while True:
                if not stack:
                    return value
                frame = stack[-1]
                token = self._next()
                if token is None:
                    raise self._error_eof("Unfinished JSON term")
                if frame[0] == "[":
                    frame[1].append(value)
                    if token.kind == _PUNCT and token.value == ",":
                        token = self._next()
                        break
                    if token.kind == _PUNCT and token.value == "]":
                        stack.pop()
                        value = frame[1]
                        continue
                    raise self._error("Expected separator between values", token)
                frame[1][frame[2]] = value
                if token.kind == _PUNCT and token.value == ",":
                    frame[2], token = self._member_key(self._next())
                    break
                if token.kind == _PUNCT and token.value == "}":
                    stack.pop()
                    value = frame[1]
                    continue
                raise self._error("Expected separator between values", token)


def parse_stream(text: str) -> Iterator[object]:
    """Lazily yield each whitespace-separated JSON value in ``text``."""
    reader = _Reader(text)
    while not reader.at_end():
        yield reader.read_one()


def parse_value(text: str) -> object:
    """Parse exactly one JSON value from ``text``; otherwise raise JqError."""
    reader = _Reader(text)
    try:
        if reader.at_end():
            raise reader._error_eof("Expected JSON value")
        value = reader.read_one()
        if not reader.at_end():
            raise reader._error_at("Unexpected extra JSON values", reader.pos, False)
    except JqError as error:
        raise JqError(f"{error.value} (while parsing '{text}')") from None
    return value


def dumps(value: object, literals: bool = True) -> str:
    """Compact JSON text. With ``literals`` an unmodified Number literal is written as-is."""
    out: list[str] = []
    # Work items: (True, text) is literal output; (False, value, depth) is a value to write.
    stack: list[tuple] = [(False, value, 0)]
    while stack:
        item = stack.pop()
        if item[0]:
            out.append(item[1])
            continue
        _, current, depth = item
        if depth > MAX_DEPTH:
            out.append(SKIPPED_TEXT)
            continue
        kind = type_name(current)
        if kind == "null":
            out.append("null")
        elif kind == "boolean":
            out.append("true" if current else "false")
        elif kind == "number":
            out.append(_number_text(current, literals))
        elif kind == "string":
            out.append(_quote(current))
        else:
            stack.extend(reversed(_container_items(current, kind, depth)))
    return "".join(out)


def _number_text(value: object, literals: bool) -> str:
    if literals and isinstance(value, Number) and _LITERAL_JSON_NUMBER.fullmatch(value.literal):
        return value.literal
    return format_number(value)  # type: ignore[arg-type]


def _quote(text: str) -> str:
    return '"' + _WRITE_ESCAPE.sub(_escape_char, text) + '"'


def _escape_char(match: re.Match[str]) -> str:
    char = match.group(0)
    return _WRITE_ESCAPES.get(char) or f"\\u{ord(char):04x}"


def _container_items(value: object, kind: str, depth: int) -> list[tuple]:
    """Items, in output order, that make up one array or object at ``depth``."""
    items: list[tuple] = []
    if kind == "array":
        items.append((True, "["))
        for index, element in enumerate(value):  # type: ignore[arg-type]
            if index:
                items.append((True, ","))
            items.append((False, element, depth + 1))
        items.append((True, "]"))
    else:
        items.append((True, "{"))
        for index, (key, element) in enumerate(value.items()):  # type: ignore[union-attr]
            if index:
                items.append((True, ","))
            items.append((True, _quote(key) + ":"))
            items.append((False, element, depth + 1))
        items.append((True, "}"))
    return items
