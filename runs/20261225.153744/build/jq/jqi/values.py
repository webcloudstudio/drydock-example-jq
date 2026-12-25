"""jq value model: type names, structural equality, number formatting, and JqError.

Representation of jq values:

    null -> None, boolean -> bool, number -> float or Number, string -> str,
    array -> list, object -> dict (string keys, insertion order).

Filters treat values as immutable; nothing in this package mutates a value it receives.
"""

from __future__ import annotations

import decimal
import math

__all__ = [
    "Number",
    "JqError",
    "type_name",
    "equal",
    "format_number",
    "truncated_dump",
    "describe",
]

# A truncated dump may occupy at most this many UTF-8 bytes.
DESCRIPTION_BYTES = 29

_MAX_FINITE_TEXT = "1.7976931348623157e+308"


class Number(float):
    """A double that remembers the literal text it was read from.

    Arithmetic on a Number returns a plain float, which drops the literal.
    """

    def __new__(cls, text: str) -> "Number":
        value = super().__new__(cls, text)
        value.literal = text
        return value


class JqError(Exception):
    """A jq runtime error carrying any jq value in ``.value``."""

    def __init__(self, value: object) -> None:
        super().__init__(value)
        self.value = value


def type_name(value: object) -> str:
    """Return jq's name for the type of ``value``."""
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


def equal(left: object, right: object) -> bool:
    """Structural jq equality. Object key order is ignored; booleans never equal numbers."""
    stack: list[tuple[object, object]] = [(left, right)]
    while stack:
        a, b = stack.pop()
        kind = type_name(a)
        if kind != type_name(b):
            return False
        if kind == "array":
            if len(a) != len(b):
                return False
            stack.extend(zip(a, b))
        elif kind == "object":
            if len(a) != len(b) or a.keys() != b.keys():
                return False
            stack.extend((a[key], b[key]) for key in a)
        elif kind == "number":
            if float(a) != float(b):
                return False
        elif a != b:
            return False
    return True


def format_number(value: float) -> str:
    """Text of a double as jq writes it. NaN is ``null``; infinities are the signed maximum double."""
    x = float(value)
    if math.isnan(x):
        return "null"
    if math.isinf(x):
        return "-" + _MAX_FINITE_TEXT if x < 0 else _MAX_FINITE_TEXT
    if x == 0:
        return "-0" if math.copysign(1.0, x) < 0 else "0"

    sign = "-" if x < 0 else ""
    # Shortest round-trip digits of the double, as a decimal value D * 10**exponent.
    as_tuple = decimal.Decimal(repr(abs(x))).as_tuple()
    digits = "".join(map(str, as_tuple.digits))
    exponent = int(as_tuple.exponent)
    stripped = digits.rstrip("0")
    exponent += len(digits) - len(stripped)
    digits = stripped

    n = len(digits)
    p = n + exponent  # decimal point position: value = 0.<digits> * 10**p
    if p <= -4 or p > n + 15:
        mantissa = digits[0] + ("." + digits[1:] if n > 1 else "")
        e = p - 1
        exp_text = f"{'-' if e < 0 else '+'}{abs(e):02d}"
        return f"{sign}{mantissa}e{exp_text}"
    if p <= 0:
        return f"{sign}0.{'0' * -p}{digits}"
    if p >= n:
        return f"{sign}{digits}{'0' * (p - n)}"
    return f"{sign}{digits[:p]}.{digits[p:]}"


def truncated_dump(value: object) -> str:
    """Compact dump cut to at most 29 UTF-8 bytes for use inside error messages."""
    from jqi import jsonio  # local import: jsonio depends on this module

    text = jsonio.dumps(value, literals=False)
    if len(text.encode("utf-8")) <= DESCRIPTION_BYTES:
        return text
    kind = type_name(value)
    suffix = {"string": '..."', "array": "...]", "object": "...}"}.get(kind, "...")
    budget = DESCRIPTION_BYTES - len(suffix.encode("utf-8"))
    kept: list[str] = []
    used = 0
    for char in text:
        size = len(char.encode("utf-8"))
        if used + size > budget:
            break
        kept.append(char)
        used += size
    return "".join(kept) + suffix


def describe(value: object) -> str:
    """``type_name`` of the value, a space, then the truncated dump in parentheses."""
    return f"{type_name(value)} ({truncated_dump(value)})"
