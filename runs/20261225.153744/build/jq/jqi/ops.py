"""Operator semantics and the jq value order (jqi.ops).

Public interface:

- ``binary(op, left, right)``: the value of ``left op right`` for ``+ - * / % == != < > <= >=``.
  Raises ``JqError`` with jq's message when the operand types or the divisor do not allow it.
- ``compare(left, right)``: negative, zero or positive by the one total order of jq:
  null, false, true, numbers, strings (by codepoint), arrays (lexicographic), objects.
  Objects compare their sorted key arrays first, then their values in sorted key order.
- ``equal(left, right)``: structural equality; the single equality of the interpreter. It is the
  structural equality of ``jqi.values`` and is re-exported here so that ordering and equality are
  reached through one module.
- ``negate(value)`` and ``truthy(value)``: unary minus and the jq truth test.

Operators never mutate their operands, and none of them yields a path; callers decide path mode.
Comparison and equality are iterative, so depth is bounded by memory rather than the call stack.
"""

from __future__ import annotations

import math

from jqi.values import JqError, describe, equal, type_name

__all__ = ["binary", "compare", "equal", "negate", "truthy"]

_INT64_MAX = 2**63 - 1
_INT64_MIN = -(2**63)
_REPEAT_LIMIT = 2147483647  # bytes; a repetition reaching this size is an error

# Work items for the iterative comparison. A pair is compared; a sign is returned when nonzero;
# an object's value pairs are expanded only once its key arrays have compared equal.
_PAIR, _SIGN, _OBJECT_VALUES = 0, 1, 2

_RANK_FALSE, _RANK_TRUE = 1, 2
_RANK = {"number": 3, "string": 4, "array": 5, "object": 6}  # null is 0; booleans are handled apart


def truthy(value: object) -> bool:
    """jq truth: only ``null`` and ``false`` are false."""
    return not (value is None or value is False)


def binary(op: str, left: object, right: object) -> object:
    """The value of ``left op right``; raises JqError when the operation is not defined."""
    if op == "==":
        return equal(left, right)
    if op == "!=":
        return not equal(left, right)
    if op == "<":
        return compare(left, right) < 0
    if op == ">":
        return compare(left, right) > 0
    if op == "<=":
        return compare(left, right) <= 0
    if op == ">=":
        return compare(left, right) >= 0
    if op == "+":
        return _add(left, right)
    if op == "-":
        return _subtract(left, right)
    if op == "*":
        return _multiply(left, right)
    if op == "/":
        return _divide(left, right)
    if op == "%":
        return _remainder(left, right)
    raise AssertionError(f"unknown operator {op!r}")  # pragma: no cover - the parser emits these


def negate(value: object) -> float:
    """Unary minus. Only numbers can be negated."""
    if type_name(value) != "number":
        raise JqError(f"{describe(value)} cannot be negated")
    return -float(value)


def _operands_error(left: object, right: object, verb: str) -> JqError:
    return JqError(f"{describe(left)} and {describe(right)} {verb}")


# ----- arithmetic ------------------------------------------------------------------------------


def _add(left: object, right: object) -> object:
    if left is None:
        return right
    if right is None:
        return left
    kinds = (type_name(left), type_name(right))
    if kinds == ("number", "number"):
        return float(left) + float(right)
    if kinds == ("string", "string") or kinds == ("array", "array"):
        return left + right
    if kinds == ("object", "object"):
        return {**left, **right}  # shallow merge: the right side wins
    raise _operands_error(left, right, "cannot be added")


def _subtract(left: object, right: object) -> object:
    kinds = (type_name(left), type_name(right))
    if kinds == ("number", "number"):
        return float(left) - float(right)
    if kinds == ("array", "array"):
        return [item for item in left if not any(equal(item, removed) for removed in right)]
    raise _operands_error(left, right, "cannot be subtracted")


def _multiply(left: object, right: object) -> object:
    kinds = (type_name(left), type_name(right))
    if kinds == ("number", "number"):
        return float(left) * float(right)
    if kinds == ("string", "number"):
        return _repeat(left, float(right))
    if kinds == ("number", "string"):
        return _repeat(right, float(left))
    if kinds == ("object", "object"):
        return _deep_merge(left, right)
    raise _operands_error(left, right, "cannot be multiplied")


def _repeat(text: str, count: float) -> object:
    """``text * count``: repeats ``trunc(count)`` times; a negative or NaN count gives null."""
    if math.isnan(count) or count < 0:
        return None
    if text == "":  # the size limit never applies to the empty string
        return ""
    if math.isinf(count):
        raise JqError("Repeat string result too long")
    times = math.trunc(count)
    if len(text.encode("utf-8")) * times >= _REPEAT_LIMIT:  # checked before anything is allocated
        raise JqError("Repeat string result too long")
    return text * times


def _deep_merge(left: dict, right: dict) -> dict:
    """Recursive object merge: where both values are objects they merge, otherwise right wins."""
    result = dict(left)
    for key, incoming in right.items():
        current = result.get(key)
        if key in result and isinstance(current, dict) and isinstance(incoming, dict):
            result[key] = _deep_merge(current, incoming)
        else:
            result[key] = incoming
    return result


def _divide(left: object, right: object) -> object:
    kinds = (type_name(left), type_name(right))
    if kinds == ("number", "number"):
        if float(right) == 0.0:
            raise _operands_error(left, right, "cannot be divided because the divisor is zero")
        return float(left) / float(right)
    if kinds == ("string", "string"):
        return _split(left, right)
    raise _operands_error(left, right, "cannot be divided")


def _split(text: str, separator: str) -> list:
    if text == "":
        return []
    if separator == "":
        return list(text)
    return text.split(separator)


def _int64(value: float) -> int:
    """Truncate toward zero and saturate to the signed 64-bit range (infinities included)."""
    if value >= 2**63:
        return _INT64_MAX
    if value <= -(2**63):
        return _INT64_MIN
    return int(value)


def _remainder(left: object, right: object) -> object:
    kinds = (type_name(left), type_name(right))
    if kinds != ("number", "number"):
        raise _operands_error(left, right, "cannot be divided")
    x, y = float(left), float(right)
    if math.isnan(x) or math.isnan(y):
        return math.nan
    dividend, divisor = _int64(x), _int64(y)
    if divisor == 0:
        raise _operands_error(left, right, "cannot be divided (remainder) because the divisor is zero")
    magnitude = abs(dividend) % abs(divisor)
    return float(-magnitude if dividend < 0 else magnitude)  # the sign follows the dividend


# ----- the total order and equality ------------------------------------------------------------


def _rank(value: object) -> int:
    if value is None:
        return 0
    if value is False:
        return _RANK_FALSE
    if value is True:
        return _RANK_TRUE
    return _RANK[type_name(value)]


def _sign(difference: int) -> int:
    return (difference > 0) - (difference < 0)


def _compare_numbers(left: object, right: object) -> int:
    """NaN sorts below every number. Like jq, NaN against NaN also yields negative."""
    x, y = float(left), float(right)
    if math.isnan(x):
        return -1
    if math.isnan(y):
        return 1
    if x == y:
        return 0
    return -1 if x < y else 1


def compare(left: object, right: object) -> int:
    """Negative, zero or positive as ``left`` sorts before, with or after ``right``."""
    stack: list[tuple] = [(_PAIR, left, right)]
    while stack:
        kind, a, b = stack.pop()
        if kind == _SIGN:
            if a:
                return a
            continue
        if kind == _OBJECT_VALUES:
            for key in reversed(sorted(a)):
                stack.append((_PAIR, a[key], b[key]))
            continue

        rank_a, rank_b = _rank(a), _rank(b)
        if rank_a != rank_b:
            return -1 if rank_a < rank_b else 1
        if rank_a == 3:
            order = _compare_numbers(a, b)
            if order:
                return order
        elif rank_a == 4:
            if a != b:
                return -1 if a < b else 1
        elif rank_a == 5:
            stack.append((_SIGN, _sign(len(a) - len(b)), None))
            for index in reversed(range(min(len(a), len(b)))):
                stack.append((_PAIR, a[index], b[index]))
        elif rank_a == 6:
            keys_a, keys_b = sorted(a), sorted(b)
            stack.append((_OBJECT_VALUES, a, b))
            stack.append((_SIGN, _sign(len(keys_a) - len(keys_b)), None))
            for index in reversed(range(min(len(keys_a), len(keys_b)))):
                stack.append((_PAIR, keys_a[index], keys_b[index]))
        # ranks 0, 1 and 2 are single values: equal once their ranks match
    return 0
