"""JSON value model: parsing, serialising and type descriptions.

A jq value is ``None``, ``bool``, a number, ``str``, ``list`` or ``dict`` (insertion ordered).
A number is any non-boolean ``int`` or ``float``. :class:`Number` is a ``float`` that also keeps
the literal text it was read from, so an unchanged input number prints as it was written.

Parsing and serialising use explicit stacks, so nesting depth never depends on the Python
recursion limit. Nesting deeper than :data:`MAX_DEPTH` is a parse error.
"""

from __future__ import annotations

import decimal
import json
import math
import re
from collections.abc import Iterator
from typing import Any

#: Deepest permitted nesting of arrays and objects.
MAX_DEPTH = 10000

#: Largest integer magnitude that is written exactly as an integer rather than via float digits.
_EXACT_INT_LIMIT = 2**53

#: Byte budget of a ``describe`` dump, including any ellipsis and closing delimiter.
DESCRIBE_LIMIT = 29

#: Text written in place of a value nested deeper than a serialiser's ``print_depth``.
SKIPPED_TEXT = "<skipped: too deep>"

_ELLIPSIS = "..."

_WS = re.compile(r"[ \t\r\n]*")
_STRING = re.compile(r'"(?:[^"\\\x00-\x1f]+|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"')
_WORD = re.compile(r"[^\s\[\]{},:\"]+")
# Lenient number grammar: integer and fraction digits may each be absent, but not both.
_NUMBER = re.compile(r"(-?)(\d*)(\.\d*)?([eE][+-]?\d+)?")
_SURROGATE = re.compile("[\ud800-\udfff]")

_LITERALS = {"true": True, "false": False, "null": None}

#: Non-finite numbers that jq accepts on input, including their negated forms.
_SPECIAL_NUMBERS = {
    "nan": math.nan,
    "NaN": math.nan,
    "-nan": math.nan,
    "-NaN": math.nan,
    "Infinity": math.inf,
    "-Infinity": -math.inf,
}


class JsonSyntaxError(ValueError):
    """Malformed JSON text. ``reason`` is jq's wording of the fault; ``offset`` is where its token
    starts, as an index into the text. ``located`` is false for a fault jq reports without a
    line and column, such as a missing value or extra values after the first."""

    def __init__(self, reason: str, offset: int, located: bool = True) -> None:
        super().__init__(reason)
        self.reason = reason
        self.offset = offset
        self.located = located


class Number(float):
    """A number that remembers the literal text it was read from.

    ``literal`` is the text printed for this value. Text that is not valid JSON, such as ``.5``,
    ``1.`` or ``007``, is normalised to valid JSON with the same digits: ``0.5``, ``1.0``, ``7``.
    """

    literal: str

    def __new__(cls, text: str) -> Number:
        match = _NUMBER.fullmatch(text)
        if match is None:
            raise ValueError(f"invalid number literal: {text!r}")
        sign, int_digits, frac, exponent = match.groups()
        frac_digits = frac[1:] if frac is not None else None
        if not int_digits and not frac_digits:
            raise ValueError(f"invalid number literal: {text!r}")
        int_digits = int_digits.lstrip("0") or "0"
        if frac is None:
            literal = f"{sign}{int_digits}{exponent or ''}"
        else:
            literal = f"{sign}{int_digits}.{frac_digits or '0'}{exponent or ''}"
        obj = super().__new__(cls, literal)
        obj.literal = literal
        # Outside the double range the value is no longer the literal, so print the canonical
        # decimal form instead, as decimal.Decimal writes it (for example 9E+999999999).
        nonzero_digits = any(digit != "0" for digit in int_digits + (frac_digits or ""))
        if math.isinf(obj) or (obj == 0.0 and nonzero_digits):
            obj.literal = str(decimal.Decimal(text))
        return obj


# --------------------------------------------------------------------------------------------
# Parsing
# --------------------------------------------------------------------------------------------


def parse_json_stream(text: str) -> Iterator[Any]:
    """Yield each whitespace-separated JSON value in ``text`` in order.

    Raises ``ValueError`` at the first malformed value, after the values before it have been
    yielded.
    """
    for value, _end in parse_json_values(text):
        yield value


def parse_json_values(text: str) -> Iterator[tuple[Any, int]]:
    """Yield ``(value, end)`` for each whitespace-separated JSON value in ``text``.

    ``end`` is the offset just after the value and the whitespace that follows it, which is the
    point the input reader has consumed when it hands the value over. Raises ``ValueError`` at the
    first malformed value, after the values before it have been yielded.
    """
    pos = 0
    while True:
        pos = _WS.match(text, pos).end()  # type: ignore[union-attr]
        if pos >= len(text):
            return
        value, pos = _parse_value(text, pos)
        pos = _WS.match(text, pos).end()  # type: ignore[union-attr]
        yield value, pos


def parse_json_text(text: str) -> Any:
    """Return the single JSON value that ``text`` holds. Leading and trailing whitespace is
    allowed; any further value or text raises :class:`JsonSyntaxError`."""
    pos = _WS.match(text, 0).end()  # type: ignore[union-attr]
    if pos >= len(text):
        raise JsonSyntaxError("Expected JSON value", pos, located=False)
    value, pos = _parse_value(text, pos)
    pos = _WS.match(text, pos).end()  # type: ignore[union-attr]
    if pos < len(text):
        raise JsonSyntaxError("Unexpected extra JSON values", pos, located=False)
    return value


def _at(text: str, pos: int) -> str:
    return text[pos] if pos < len(text) else ""


def _read_string(text: str, pos: int) -> tuple[str, int]:
    match = _STRING.match(text, pos)
    if match is None:
        raise JsonSyntaxError("Invalid string literal", pos)
    return json.loads(match.group()), match.end()


def _read_key(text: str, pos: int) -> tuple[str, int]:
    """Read ``"key" :`` and return the key with the offset of the value that follows."""
    pos = _WS.match(text, pos).end()  # type: ignore[union-attr]
    head = _at(text, pos)
    if not head:
        raise JsonSyntaxError("Unfinished JSON term", pos)
    if head != '"':
        raise JsonSyntaxError(f"Invalid string literal; expected \", but got {head}", pos)
    key, pos = _read_string(text, pos)
    pos = _WS.match(text, pos).end()  # type: ignore[union-attr]
    if _at(text, pos) != ":":
        raise JsonSyntaxError("Objects must consist of key:value pairs", pos)
    pos = _WS.match(text, pos + 1).end()  # type: ignore[union-attr]
    return key, pos


def _read_scalar(text: str, pos: int) -> tuple[Any, int]:
    match = _WORD.match(text, pos)
    if match is None:
        raise JsonSyntaxError(f"Expected value before '{text[pos]}'", pos)
    word = match.group()
    if word in _LITERALS:
        return _LITERALS[word], match.end()
    if word in _SPECIAL_NUMBERS:
        return _SPECIAL_NUMBERS[word], match.end()
    try:
        return Number(word), match.end()
    except ValueError:
        # jq names a token that starts like a keyword as an invalid literal, any other as numeric.
        reason = "Invalid literal" if word[0] in "tfn" else "Invalid numeric literal"
        raise JsonSyntaxError(reason, pos) from None


def _parse_value(text: str, pos: int) -> tuple[Any, int]:
    """Parse one complete value starting at ``pos``, without recursion."""
    # Each frame is [container, pending_key]; pending_key is used only by objects.
    stack: list[list[Any]] = []
    while True:
        # Expect the start of a value.
        pos = _WS.match(text, pos).end()  # type: ignore[union-attr]
        head = _at(text, pos)
        if not head:
            raise JsonSyntaxError("Unfinished JSON term", pos)
        if head in "[{":
            if len(stack) >= MAX_DEPTH:
                raise JsonSyntaxError("Exceeds depth limit for parsing", pos)
            pos = _WS.match(text, pos + 1).end()  # type: ignore[union-attr]
            closer = "]" if head == "[" else "}"
            if _at(text, pos) == closer:
                value: Any = [] if head == "[" else {}
                pos += 1
            elif head == "[":
                stack.append([[], None])
                continue
            else:
                key, pos = _read_key(text, pos)
                stack.append([{}, key])
                continue
        elif head == '"':
            value, pos = _read_string(text, pos)
        else:
            value, pos = _read_scalar(text, pos)

        # Deliver the completed value to its parent, closing containers as they finish.
        while True:
            if not stack:
                return value, pos
            frame = stack[-1]
            pos = _WS.match(text, pos).end()  # type: ignore[union-attr]
            container = frame[0]
            separator = _at(text, pos)
            if isinstance(container, list):
                container.append(value)
                if separator == ",":
                    pos += 1
                    break
                if separator == "]":
                    pos += 1
                    stack.pop()
                    value = container
                    continue
                raise JsonSyntaxError("Expected separator between values", pos)
            container[frame[1]] = value
            if separator == ",":
                key, pos = _read_key(text, pos + 1)
                frame[1] = key
                break
            if separator == "}":
                pos += 1
                stack.pop()
                value = container
                continue
            raise JsonSyntaxError("Expected separator between values", pos)


# --------------------------------------------------------------------------------------------
# Type names and descriptions
# --------------------------------------------------------------------------------------------


def type_name(value: Any) -> str:
    """Return the jq type name of ``value``."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    raise TypeError(f"not a jq value: {type(value).__name__}")


def describe(value: Any) -> str:
    """Return ``<type> (<dump>)`` with the dump shortened to :data:`DESCRIBE_LIMIT` bytes. Numbers
    are written from their double value, as error messages always are."""
    dump = dumps(value, doubles=True)
    if _byte_length(dump) > DESCRIBE_LIMIT:
        # A truncated dump always ends in the ellipsis, then the closing delimiter if it has one.
        closer = _closer_of(value)
        budget = DESCRIBE_LIMIT - len(_ELLIPSIS) - len(closer)
        dump = _prefix_within(dump, budget) + _ELLIPSIS + closer
    return f"{type_name(value)} ({dump})"


def _closer_of(value: Any) -> str:
    """The delimiter that closes a truncated dump: a quote for a string, a bracket for an array
    or object, and nothing for a number."""
    if isinstance(value, str):
        return '"'
    if isinstance(value, list):
        return "]"
    if isinstance(value, dict):
        return "}"
    return ""


def _byte_length(text: str) -> int:
    return len(text.encode("utf-8"))


def _prefix_within(text: str, budget: int) -> str:
    """Return the longest whole-character prefix of ``text`` within ``budget`` UTF-8 bytes."""
    used = 0
    end = 0
    for index, char in enumerate(text):
        size = _byte_length(char)
        if used + size > budget:
            break
        used += size
        end = index + 1
    return text[:end]


# --------------------------------------------------------------------------------------------
# Serialising
# --------------------------------------------------------------------------------------------


def dumps(value: Any, *, doubles: bool = False, print_depth: int | None = None) -> str:
    """Return the compact JSON text of ``value``.

    ``doubles`` writes every number from its IEEE754 double value and drops any literal text.
    ``print_depth`` writes a value nested deeper than that, the outermost value being at depth 0,
    as :data:`SKIPPED_TEXT`. The writer is iterative, so depth never depends on the recursion limit.
    """
    parts: list[str] = []
    # Work items are (is_raw, payload, depth): raw text is appended as is, values are expanded.
    todo: list[tuple[bool, Any, int]] = [(False, value, 0)]
    while todo:
        is_raw, item, depth = todo.pop()
        if is_raw:
            parts.append(item)
            continue
        if print_depth is not None and depth > print_depth:
            parts.append(SKIPPED_TEXT)
            continue
        if isinstance(item, list):
            if not item:
                parts.append("[]")
                continue
            parts.append("[")
            todo.append((True, "]", 0))
            for index in range(len(item) - 1, -1, -1):
                todo.append((False, item[index], depth + 1))
                if index > 0:
                    todo.append((True, ",", 0))
        elif isinstance(item, dict):
            if not item:
                parts.append("{}")
                continue
            parts.append("{")
            todo.append((True, "}", 0))
            pairs = list(item.items())
            for index in range(len(pairs) - 1, -1, -1):
                key, child = pairs[index]
                todo.append((False, child, depth + 1))
                todo.append((True, _quote(key) + ":", 0))
                if index > 0:
                    todo.append((True, ",", 0))
        else:
            parts.append(_scalar_text(item, doubles))
    return "".join(parts)


def _quote(text: str) -> str:
    quoted = json.dumps(text, ensure_ascii=False)
    # A lone surrogate cannot be encoded as UTF-8; write it as a JSON escape instead.
    return _SURROGATE.sub(lambda m: f"\\u{ord(m.group()):04x}", quoted)


def _scalar_text(value: Any, doubles: bool = False) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if doubles and isinstance(value, float):
        return _format_float(float(value))
    if isinstance(value, Number):
        return value.literal
    if isinstance(value, int):
        return _format_int(value)
    if isinstance(value, float):
        return _format_float(value)
    if isinstance(value, str):
        return _quote(value)
    raise TypeError(f"not a jq value: {type(value).__name__}")


def _format_int(value: int) -> str:
    if -_EXACT_INT_LIMIT <= value <= _EXACT_INT_LIMIT:
        return str(value)
    try:
        return _format_float(float(value))
    except OverflowError:
        return _format_float(math.inf if value > 0 else -math.inf)


def _format_float(value: float) -> str:
    if math.isnan(value):
        return "null"
    if math.isinf(value):
        return "-1.7976931348623157e+308" if value < 0 else "1.7976931348623157e+308"
    sign = "-" if math.copysign(1.0, value) < 0 else ""
    magnitude = abs(value)
    if magnitude == 0.0:
        return sign + "0"
    digits, point = _shortest_digits(magnitude)
    return sign + _layout(digits, point)


def _shortest_digits(magnitude: float) -> tuple[str, int]:
    """Return ``(digits, point)`` with ``magnitude == 0.<digits> * 10**point``, shortest form."""
    text = repr(magnitude)
    exponent = 0
    if "e" in text:
        text, exp_text = text.split("e")
        exponent = int(exp_text)
    int_part, _, frac_part = text.partition(".")
    digits = int_part + frac_part
    point = len(int_part) + exponent
    stripped = digits.lstrip("0")
    point -= len(digits) - len(stripped)
    digits = stripped.rstrip("0")
    return digits, point


def _layout(digits: str, point: int) -> str:
    count = len(digits)
    if point <= -4 or point > count + 15:
        mantissa = digits[0] + ("." + digits[1:] if count > 1 else "")
        exponent = point - 1
        return f"{mantissa}e{'+' if exponent >= 0 else '-'}{abs(exponent)}"
    if point <= 0:
        return "0." + "0" * (-point) + digits
    if point < count:
        return digits[:point] + "." + digits[point:]
    return digits + "0" * (point - count)
