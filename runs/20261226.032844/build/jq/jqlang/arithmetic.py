"""Arithmetic, negation and the type-dependent binary operators (GEN-003).

Numbers are IEEE754 doubles. Every failure is a :class:`JqError` whose value is a string in jq's
message form, built with :func:`jqlang.values.describe`, so it is catchable by ``try``.

Operators take two already-evaluated values and return a new value; no operand is mutated.
Booleans are never numbers, even though Python treats ``bool`` as an ``int``.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

from jqlang.errors import JqError
from jqlang.ordering import equal
from jqlang.values import describe, type_name

#: Deepest recursive object merge permitted. The merge depth counted from the top-level merge.
MAX_MERGE_DEPTH = 10000

#: A string repetition whose result reaches this many UTF-8 bytes raises instead of allocating.
REPEAT_LIMIT = 2147483647

_INT64_MIN = -(2**63)
_INT64_MAX = 2**63 - 1


def _is_number(value: Any) -> bool:
    return type_name(value) == "number"


# --------------------------------------------------------------------------------------------
# Structural equality
# --------------------------------------------------------------------------------------------


# The one equality shared with comparison, sorting and search. See :mod:`jqlang.ordering`.
values_equal = equal


# --------------------------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------------------------


def _mismatch(verb: str, left: Any, right: Any) -> JqError:
    return JqError(f"{describe(left)} and {describe(right)} cannot be {verb}")


# --------------------------------------------------------------------------------------------
# Operators
# --------------------------------------------------------------------------------------------


def add(left: Any, right: Any) -> Any:
    """``+``: null is the identity; numbers sum; strings and arrays concatenate; objects merge
    shallowly with the right value winning."""
    if left is None:
        return right
    if right is None:
        return left
    if _is_number(left) and _is_number(right):
        return float(left) + float(right)
    if type_name(left) == type_name(right):
        if isinstance(left, str):
            return left + right
        if isinstance(left, list):
            return left + right
        if isinstance(left, dict):
            return {**left, **right}
    raise _mismatch("added", left, right)


def subtract(left: Any, right: Any) -> Any:
    """``-``: numeric difference, or the left array without any element equal to an element of
    the right array."""
    if _is_number(left) and _is_number(right):
        return float(left) - float(right)
    if isinstance(left, list) and isinstance(right, list):
        return [item for item in left if not any(values_equal(item, other) for other in right)]
    raise _mismatch("subtracted", left, right)


def multiply(left: Any, right: Any) -> Any:
    """``*``: numeric product; string repetition in either order; recursive object merge."""
    if _is_number(left) and _is_number(right):
        return float(left) * float(right)
    if isinstance(left, str) and _is_number(right):
        return _repeat(left, right)
    if _is_number(left) and isinstance(right, str):
        return _repeat(right, left)
    if isinstance(left, dict) and isinstance(right, dict):
        return _merge(left, right)
    raise _mismatch("multiplied", left, right)


def _repeat(text: str, count: Any) -> Any:
    """Repeat ``text`` ``count`` times. A negative or NaN count yields null. Otherwise the count
    truncates toward zero, and an empty string never loops."""
    number = float(count)
    if math.isnan(number) or number < 0:
        return None
    if text == "":
        return ""
    size = len(text.encode("utf-8"))
    # Compare before computing or allocating. An infinite count fails this test too.
    if size * number >= REPEAT_LIMIT:
        raise JqError("Repeat string result too long")
    times = math.trunc(number)
    if times == 0:
        return ""
    return text * times


def _merge(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    """Recursive object merge. Where both values for a key are objects they merge in turn;
    otherwise the right value wins. Iterative; a merge nested beyond MAX_MERGE_DEPTH raises."""
    root: dict[str, Any] = {}
    # Each pending merge is (target, left, right, depth). The top-level merge has depth 0.
    pending: list[tuple[dict[str, Any], dict[str, Any], dict[str, Any], int]] = [
        (root, left, right, 0)
    ]
    while pending:
        target, base, overlay, depth = pending.pop()
        if depth > MAX_MERGE_DEPTH:
            raise JqError("Object merge too deep")
        target.update(base)
        for key, overlay_value in overlay.items():
            base_value = base.get(key)
            if isinstance(base_value, dict) and isinstance(overlay_value, dict):
                child: dict[str, Any] = {}
                target[key] = child
                pending.append((child, base_value, overlay_value, depth + 1))
            else:
                target[key] = overlay_value
    return root


def divide(left: Any, right: Any) -> Any:
    """``/``: numeric quotient, or the left string split by the right string."""
    if _is_number(left) and _is_number(right):
        divisor = float(right)
        if divisor == 0:
            raise JqError(
                f"{describe(left)} and {describe(right)} cannot be divided "
                "because the divisor is zero"
            )
        return float(left) / divisor
    if isinstance(left, str) and isinstance(right, str):
        return _split(left, right)
    raise _mismatch("divided", left, right)


def _split(text: str, separator: str) -> list[str]:
    if text == "":
        return []
    if separator == "":
        return list(text)
    return text.split(separator)


def remainder(left: Any, right: Any) -> Any:
    """``%``: integer remainder of both operands truncated to signed 64-bit integers.

    NaN in either operand gives NaN. The result takes the sign of the dividend.
    """
    if not (_is_number(left) and _is_number(right)):
        raise _mismatch("divided (remainder)", left, right)
    a, b = float(left), float(right)
    if math.isnan(a) or math.isnan(b):
        return math.nan
    dividend = _to_int64(a)
    divisor = _to_int64(b)
    if divisor == 0:
        raise JqError(
            f"{describe(left)} and {describe(right)} cannot be divided (remainder) "
            "because the divisor is zero"
        )
    if divisor == -1:
        return 0.0
    magnitude = abs(dividend) % abs(divisor)
    if dividend < 0 and magnitude:
        magnitude = -magnitude
    return float(magnitude)


def _to_int64(number: float) -> int:
    """Truncate toward zero, saturating at the signed 64-bit limits (infinities included)."""
    if number >= _INT64_MAX:
        return _INT64_MAX
    if number <= _INT64_MIN:
        return _INT64_MIN
    return math.trunc(number)


def negate(value: Any) -> Any:
    """Unary minus, defined for numbers only."""
    if not _is_number(value):
        raise JqError(f"{describe(value)} cannot be negated")
    return -float(value)


#: Binary operators by their jq spelling. Each takes ``(left, right)``.
BINARY: dict[str, Callable[[Any, Any], Any]] = {
    "+": add,
    "-": subtract,
    "*": multiply,
    "/": divide,
    "%": remainder,
}
