"""JSON input: lazy, iterative decoding of a stream of JSON values (JSON-001).

``read_values`` decodes one value per request, so values before a malformed part are delivered
before the error. Nesting is tracked on an explicit stack, never by recursion. Numbers are
``JNum`` values that keep their source spelling.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterator
from typing import Any

from jqi.values import JNum

__all__ = ["MAX_NESTING", "JsonError", "decode_json_string", "read_values"]

#: At most this many arrays and objects may be nested. A deeper text is an error.
MAX_NESTING = 10000

_BOM = "\ufeff"
_LITERALS: dict[str, Any] = {"null": None, "true": True, "false": False}
_SPECIAL_NUMBERS: dict[str, float] = {
    "nan": math.nan,
    "NaN": math.nan,
    "-nan": -math.nan,
    "-NaN": -math.nan,
    "Infinity": math.inf,
    "-Infinity": -math.inf,
}
_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
# A bare token runs until whitespace, a structural character or a double quote.
_BARE = re.compile(r'[^ \t\r\n\[\]{}:,"]+')
_RAW_RUN = re.compile(r'[^"\\\x00-\x1f]+')
_HEX4 = re.compile(r"[0-9a-fA-F]{4}")
_SIMPLE_ESCAPES: dict[str, str] = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}


class JsonError(ValueError):
    """A malformed JSON text. ``str(error)`` is the message, in the corpus position form."""


class _Reader:
    """Cursor over one text. Each ``value`` call reads one complete JSON value."""

    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0

    # --- errors and cursor -------------------------------------------------------------------

    def fail(self, reason: str, index: int) -> JsonError:
        """Build the error for ``reason`` at ``index``.

        At the end of the text the column is that of the last character and ``at EOF`` follows
        the reason.
        """
        text = self.text
        suffix = ""
        if index >= len(text):
            index = max(len(text) - 1, 0)
            suffix = " at EOF"
        line = text.count("\n", 0, index) + 1
        column = index - (text.rfind("\n", 0, index) + 1) + 1
        return JsonError(
            f"{reason}{suffix} at line {line}, column {column} (while parsing '{text}')"
        )

    def skip_whitespace(self) -> None:
        text = self.text
        pos = self.pos
        while pos < len(text) and text[pos] in " \t\r\n":
            pos += 1
        self.pos = pos

    def peek(self) -> str | None:
        return self.text[self.pos] if self.pos < len(self.text) else None

    # --- strings -----------------------------------------------------------------------------

    def string_at(self, start: int) -> tuple[str, int]:
        """Read the string whose opening quote is at ``start``. Return it and the index after it."""
        text = self.text
        pos = start + 1
        parts: list[str] = []
        while True:
            run = _RAW_RUN.match(text, pos)
            if run is not None:
                parts.append(run.group())
                pos = run.end()
                continue
            if pos >= len(text):
                raise self.fail("Unfinished string", len(text))
            char = text[pos]
            if char == '"':
                return "".join(parts), pos + 1
            if char == "\\":
                decoded, pos = self._escape(pos)
                parts.append(decoded)
                continue
            raise self.fail("Invalid string: control characters must be escaped", pos)

    def _escape(self, pos: int) -> tuple[str, int]:
        """Decode the escape whose backslash is at ``pos``. Return the text and the index after."""
        text = self.text
        if pos + 1 >= len(text):
            raise self.fail("Unfinished string", len(text))
        char = text[pos + 1]
        if char in _SIMPLE_ESCAPES:
            return _SIMPLE_ESCAPES[char], pos + 2
        if char != "u":
            raise self.fail("Invalid escape", pos + 1)
        hex_digits = text[pos + 2 : pos + 6]
        if not _HEX4.fullmatch(hex_digits):
            raise self.fail("Invalid \\u escape", pos + 2)
        code = int(hex_digits, 16)
        end = pos + 6
        if 0xD800 <= code <= 0xDBFF:
            low = text[end : end + 6]
            if low[:2] == "\\u" and _HEX4.fullmatch(low[2:]):
                low_code = int(low[2:], 16)
                if 0xDC00 <= low_code <= 0xDFFF:
                    combined = 0x10000 + ((code - 0xD800) << 10) + (low_code - 0xDC00)
                    return chr(combined), end + 6
            raise self.fail("Unpaired UTF-16 surrogate", pos)
        if 0xDC00 <= code <= 0xDFFF:
            return "\ufffd", end
        return chr(code), end

    # --- scalars -----------------------------------------------------------------------------

    def scalar(self) -> Any:
        """Read a string or a bare token (null, true, false, or a number) at the cursor."""
        text = self.text
        pos = self.pos
        char = self.peek()
        if char is None:
            raise self.fail("Unfinished JSON term", len(text))
        if char == '"':
            value, self.pos = self.string_at(pos)
            return value
        if char in "[]{}:,":
            raise self.fail("Expected value", pos)

        bare = _BARE.match(text, pos)
        assert bare is not None  # the character is not a delimiter, so the token is non-empty
        token = bare.group()
        end = bare.end()
        self.pos = end
        if token in _LITERALS:
            return _LITERALS[token]
        number = _number(token)
        if number is not None:
            return number
        if token[0] == "'":
            reason = "Invalid string literal; expected \", but got '"
        elif token[0] in "tfn" and not token.startswith("nan"):
            reason = "Invalid literal"
        else:
            reason = "Invalid numeric literal"
        raise self.fail(reason, end)

    # --- containers --------------------------------------------------------------------------

    def object_key(self) -> str:
        """Read ``"key":`` at the cursor and return the key. The cursor is left after the colon."""
        self.skip_whitespace()
        char = self.peek()
        if char is None:
            raise self.fail("Unfinished JSON term", len(self.text))
        if char != '"':
            # A bare token in key position is validated as a token first, so that a malformed
            # one (such as 'a') reports its own reason; a well-formed one is not a string key.
            self.scalar()
            raise self.fail("Object keys must be strings", self.pos)
        key, self.pos = self.string_at(self.pos)
        self.skip_whitespace()
        char = self.peek()
        if char is None:
            raise self.fail("Unfinished JSON term", len(self.text))
        if char != ":":
            raise self.fail("Objects must consist of key:value pairs", self.pos)
        self.pos += 1
        return key

    def value(self) -> Any:
        """Read one complete JSON value starting at the cursor, iteratively."""
        # Each frame is (container, pending_key). The key is only meaningful for an object.
        stack: list[tuple[Any, str | None]] = []
        while True:
            self.skip_whitespace()
            char = self.peek()
            if char == "[" or char == "{":
                if len(stack) + 1 > MAX_NESTING:
                    raise self.fail("Exceeds depth limit for parsing", self.pos)
                self.pos += 1
                is_object = char == "{"
                container: Any = {} if is_object else []
                closer = "}" if is_object else "]"
                self.skip_whitespace()
                if self.peek() == closer:
                    self.pos += 1
                    completed: Any = container
                else:
                    key = self.object_key() if is_object else None
                    stack.append((container, key))
                    continue
            else:
                completed = self.scalar()

            # The value is complete: store it in its parent, then find the separator.
            while True:
                if not stack:
                    return completed
                container, key = stack[-1]
                is_object = isinstance(container, dict)
                if is_object:
                    container[key] = completed
                else:
                    container.append(completed)
                self.skip_whitespace()
                char = self.peek()
                if char is None:
                    raise self.fail("Unfinished JSON term", len(self.text))
                if char == ",":
                    self.pos += 1
                    if is_object:
                        stack[-1] = (container, self.object_key())
                    break
                if char == ("}" if is_object else "]"):
                    self.pos += 1
                    stack.pop()
                    completed = container
                    continue
                reason = "Expected separator or '}' after value" if is_object else (
                    "Expected separator or ']' after value"
                )
                raise self.fail(reason, self.pos)


def _number(token: str) -> JNum | None:
    if _NUMBER.fullmatch(token):
        return JNum(float(token), token)
    if token in _SPECIAL_NUMBERS:
        return JNum(_SPECIAL_NUMBERS[token], token)
    return None


def read_values(text: str) -> Iterator[Any]:
    """Lazily yield each JSON value in ``text``, in order.

    One leading byte order mark is skipped. Values may be separated by whitespace or be adjacent.
    Text that is empty or only whitespace yields nothing. A malformed value raises ``JsonError``
    when it is requested; the values before it have already been yielded.
    """
    reader = _Reader(text)
    if text.startswith(_BOM):
        reader.pos = 1
    while True:
        reader.skip_whitespace()
        if reader.pos >= len(text):
            return
        yield reader.value()


def decode_json_string(literal: str) -> str:
    """Decode one complete JSON string literal, quotes included, to its text.

    This is the escape rule the lexer applies to the escapes inside a jq string literal.
    """
    reader = _Reader(literal)
    if reader.peek() != '"':
        raise reader.fail("Invalid string literal; expected \"", 0)
    value, end = reader.string_at(0)
    if end != len(literal):
        raise reader.fail("Unexpected characters after string", end)
    return value
