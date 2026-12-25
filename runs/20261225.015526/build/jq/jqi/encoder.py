"""Compact JSON encoding of jq values.

``dumps`` writes one value as compact JSON text: no whitespace between tokens, object members in
insertion order. Numbers follow jq's rules (see ``format_double``). The encoder works on an explicit
stack, not Python recursion, so deep nesting cannot exhaust the interpreter's call stack.
"""

from __future__ import annotations

import math
import re
import sys
from decimal import Decimal
from typing import Any

from jqi.values import JNum

__all__ = ["DEEP_MARKER", "MAX_DEPTH", "dumps", "format_double"]

#: A value nested deeper than this is written as ``DEEP_MARKER`` instead of its contents.
MAX_DEPTH = 10000

#: Written in place of a value deeper than ``MAX_DEPTH``. It is not quoted.
DEEP_MARKER = "<skipped: too deep>"

#: A spelling that is valid JSON, which is the only kind a preserved literal may take.
_JSON_NUMBER = re.compile(r"-?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?")

_MAX_DOUBLE = sys.float_info.max

_ESCAPES: dict[int, str] = {
    ord('"'): '\\"',
    ord("\\"): "\\\\",
    ord("\b"): "\\b",
    ord("\f"): "\\f",
    ord("\n"): "\\n",
    ord("\r"): "\\r",
    ord("\t"): "\\t",
}
for _code in list(range(0x20)) + [0x7F]:
    _ESCAPES.setdefault(_code, f"\\u{_code:04x}")


def format_double(value: float) -> str:
    """Format a computed double the way jq prints it.

    NaN is ``null``. Infinity is the largest finite double with its sign. Negative zero is ``-0``.
    Otherwise the shortest round-trip digits are used: plain decimal form, or exponent form such
    as ``1e+17`` or ``1e-05`` when the decimal exponent is at most -4 or exceeds the digit count
    by more than 15.
    """
    if math.isnan(value):
        return "null"
    if math.isinf(value):
        value = math.copysign(_MAX_DOUBLE, value)
    if value == 0.0:
        return "-0" if math.copysign(1.0, value) < 0 else "0"

    sign = "-" if value < 0 else ""
    decimal = Decimal(repr(abs(value)))
    sign_bit, digit_tuple, exponent = decimal.as_tuple()
    digits = list(digit_tuple)
    while len(digits) > 1 and digits[-1] == 0:
        digits.pop()
        exponent += 1
    count = len(digits)
    digit_text = "".join(str(d) for d in digits)
    # value = 0.d1...dn * 10**point
    point = exponent + count

    if point <= -4 or point > count + 15:
        mantissa = digit_text[0]
        if count > 1:
            mantissa += "." + digit_text[1:]
        shift = point - 1
        exp_sign = "-" if shift < 0 else "+"
        return f"{sign}{mantissa}e{exp_sign}{abs(shift):02d}"
    if point <= 0:
        return f"{sign}0.{'0' * -point}{digit_text}"
    if point >= count:
        return f"{sign}{digit_text}{'0' * (point - count)}"
    return f"{sign}{digit_text[:point]}.{digit_text[point:]}"


def _encode_string(text: str) -> str:
    return '"' + text.translate(_ESCAPES) + '"'


def _encode_scalar(value: Any, literals: bool) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, str):
        return _encode_string(value)
    if isinstance(value, JNum):
        if literals and value.literal is not None and _JSON_NUMBER.fullmatch(value.literal):
            return value.literal
        return format_double(float(value))
    if isinstance(value, float):
        return format_double(value)
    if isinstance(value, int):
        try:
            return format_double(float(value))
        except OverflowError:
            return format_double(-math.inf if value < 0 else math.inf)
    raise TypeError(f"not a jq value: {type(value).__name__}")


def dumps(value: Any, *, literals: bool = True) -> str:
    """Return the compact JSON text of one jq value.

    ``literals=True`` is the standard-output form: a number that kept a valid JSON literal is
    written in that spelling. ``literals=False`` is the form used by ``tojson``, ``tostring`` and
    error text: every number is written from its double.
    """
    out: list[str] = []
    # Work items are either text to emit verbatim, or a (value, depth) pair still to encode.
    stack: list[str | tuple[Any, int]] = [(value, 0)]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            out.append(item)
            continue
        current, depth = item
        if depth > MAX_DEPTH:
            out.append(DEEP_MARKER)
        elif isinstance(current, list):
            out.append("[")
            stack.append("]")
            last = len(current) - 1
            for index in range(last, -1, -1):
                stack.append((current[index], depth + 1))
                if index > 0:
                    stack.append(",")
        elif isinstance(current, dict):
            out.append("{")
            stack.append("}")
            keys = list(current)
            for key in keys:
                if not isinstance(key, str):
                    raise TypeError(f"object key is not a string: {type(key).__name__}")
            last = len(keys) - 1
            for index in range(last, -1, -1):
                key = keys[index]
                stack.append((current[key], depth + 1))
                stack.append(":")
                stack.append(_encode_string(key))
                if index > 0:
                    stack.append(",")
        else:
            out.append(_encode_scalar(current, literals))
    return "".join(out)
