"""Arithmetic operators on jq values: binary ``+ - * / %`` and unary ``-``.

Each binary operator is a function of two jq values. It applies the per-type rules of the manual
and raises ``JqError`` (carrying a string) for any combination that has no rule. A boolean is never
a number, even though Python counts it as an ``int``.

``negate`` is unary minus and works on numbers only.

``BINARY_OPERATORS`` maps each operator token to its function. The compiler evaluates
``L op R`` with ``R`` as the outer loop and ``L`` as the inner loop.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

from jqi.errors import JqError, describe

__all__ = [
    "BINARY_OPERATORS",
    "add",
    "divide",
    "is_number",
    "modulo",
    "multiply",
    "negate",
    "subtract",
    "values_equal",
]

#: A string repeated so that its UTF-8 length reaches this many bytes is an error.
REPEAT_LIMIT = 2147483647

_TWO_POW_63 = 2.0**63
_INT64_MAX = 2**63 - 1
_INT64_MIN = -(2**63)


def is_number(value: Any) -> bool:
    """True for a jq number. ``bool`` is excluded even though Python counts it as an ``int``."""
    return isinstance(value, float) and not isinstance(value, bool)


def negate(value: Any) -> float:
    """Return the negation of a jq number. Any other type raises ``JqError`` carrying a string."""
    if not is_number(value):
        raise JqError(f"{describe(value)} cannot be negated")
    return -float(value)


def values_equal(left: Any, right: Any) -> bool:
    """Structural jq equality. Unlike Python ``==``, a boolean never equals a number."""
    if left is None or right is None:
        return left is None and right is None
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool) and left == right
    if is_number(left) or is_number(right):
        return is_number(left) and is_number(right) and float(left) == float(right)
    if isinstance(left, str) or isinstance(right, str):
        return isinstance(left, str) and isinstance(right, str) and left == right
    if isinstance(left, list) or isinstance(right, list):
        return (
            isinstance(left, list)
            and isinstance(right, list)
            and len(left) == len(right)
            and all(values_equal(a, b) for a, b in zip(left, right))
        )
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(
            values_equal(left[key], right[key]) for key in left
        )
    return False


def _unsupported(left: Any, right: Any, verb: str) -> JqError:
    return JqError(f"{describe(left)} and {describe(right)} cannot be {verb}")


def add(left: Any, right: Any) -> Any:
    """``left + right``. Null is the identity; numbers add; strings and arrays concatenate; objects
    merge shallowly with the right side winning."""
    if left is None:
        return right
    if right is None:
        return left
    if is_number(left) and is_number(right):
        return float(left) + float(right)
    if isinstance(left, str) and isinstance(right, str):
        return left + right
    if isinstance(left, list) and isinstance(right, list):
        return [*left, *right]
    if isinstance(left, dict) and isinstance(right, dict):
        return {**left, **right}
    raise _unsupported(left, right, "added")


def subtract(left: Any, right: Any) -> Any:
    """``left - right``. Numbers subtract; for arrays, the left array without any element equal to
    an element of the right array, in the left order."""
    if is_number(left) and is_number(right):
        return float(left) - float(right)
    if isinstance(left, list) and isinstance(right, list):
        return [item for item in left if not any(values_equal(item, other) for other in right)]
    raise _unsupported(left, right, "subtracted")


def multiply(left: Any, right: Any) -> Any:
    """``left * right``. Numbers multiply; a string and a number repeat the string in either order;
    objects merge recursively with the right side winning on a non-object clash."""
    if is_number(left) and is_number(right):
        return float(left) * float(right)
    if isinstance(left, str) and is_number(right):
        return _repeat(left, float(right))
    if is_number(left) and isinstance(right, str):
        return _repeat(right, float(left))
    if isinstance(left, dict) and isinstance(right, dict):
        return _deep_merge(left, right)
    raise _unsupported(left, right, "multiplied")


def _repeat(text: str, count: float) -> str | None:
    """Repeat ``text`` ``count`` times. A NaN or negative count gives ``None`` (jq null)."""
    if math.isnan(count) or count < 0:
        return None
    if text == "":
        return ""
    if math.isinf(count):
        raise JqError("Repeat string result too long")
    times = int(count)
    if len(text.encode("utf-8", "surrogatepass")) * times >= REPEAT_LIMIT:
        raise JqError("Repeat string result too long")
    return text * times


def _deep_merge(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    """Recursive object merge: where both values for a key are objects, merge them; else the right
    side wins. Keys keep the left order, then new keys from the right."""
    merged = dict(left)
    for key, value in right.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def divide(left: Any, right: Any) -> Any:
    """``left / right``. Numbers divide, and a zero divisor raises. Strings split: an empty left
    string gives ``[]``, an empty separator gives the codepoints, otherwise every occurrence
    separates and empty fields are kept."""
    if is_number(left) and is_number(right):
        divisor = float(right)
        if divisor == 0:
            raise JqError(
                f"{describe(left)} and {describe(right)} cannot be divided "
                "because the divisor is zero"
            )
        return float(left) / divisor
    if isinstance(left, str) and isinstance(right, str):
        if left == "":
            return []
        if right == "":
            return list(left)
        return left.split(right)
    raise _unsupported(left, right, "divided")


def _to_int64(value: float) -> int:
    """Convert a double to a signed 64-bit integer: truncate toward zero, saturate at the limits.
    The value must not be NaN."""
    if value >= _TWO_POW_63:
        return _INT64_MAX
    if value <= -_TWO_POW_63:
        return _INT64_MIN
    return int(value)


def modulo(left: Any, right: Any) -> Any:
    """``left % right`` on signed 64-bit integers. A NaN operand gives NaN. A divisor of zero (after
    conversion) raises, a divisor of -1 gives 0, and otherwise the result takes the sign of the
    dividend, as in C."""
    if is_number(left) and is_number(right):
        dividend_value, divisor_value = float(left), float(right)
        if math.isnan(dividend_value) or math.isnan(divisor_value):
            return math.nan
        divisor = _to_int64(divisor_value)
        if divisor == 0:
            raise JqError(
                f"{describe(left)} and {describe(right)} cannot be divided (remainder) "
                "because the divisor is zero"
            )
        if divisor == -1:
            return 0.0
        dividend = _to_int64(dividend_value)
        magnitude = abs(dividend) % abs(divisor)
        return float(-magnitude if dividend < 0 else magnitude)
    raise _unsupported(left, right, "divided (remainder)")


BINARY_OPERATORS: dict[str, Callable[[Any, Any], Any]] = {
    "+": add,
    "-": subtract,
    "*": multiply,
    "/": divide,
    "%": modulo,
}
