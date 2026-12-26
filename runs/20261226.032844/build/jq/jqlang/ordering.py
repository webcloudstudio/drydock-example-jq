"""Equality and total ordering of jq values (GEN-004).

This module holds the one comparison and the one equality that the rest of the interpreter reuses:
``==``, ``<`` and the other operators here, and later sorting, grouping and search.

Order of kinds: ``null`` < ``false`` < ``true`` < numbers < strings < arrays < objects. Within a
kind, numbers compare by value, strings by codepoint, arrays element by element with a proper
prefix smaller, and objects first by their sorted key arrays and then by values in sorted key
order. A NaN orders before every number and is equal to nothing, including itself.

Both functions are iterative, with an explicit stack, so nesting never depends on the Python
recursion limit. The top-level value is at depth 0. A container nested more than
:data:`jqlang.values.MAX_DEPTH` levels below it raises a catchable :class:`JqError`
(``Equality check too deep`` or ``Comparison too deep``).
"""

from __future__ import annotations

import math
from typing import Any

from jqlang.errors import JqError
from jqlang.values import MAX_DEPTH, type_name

_NULL, _FALSE, _TRUE, _NUMBER, _STRING, _ARRAY, _OBJECT = range(7)

_EQUALITY_TOO_DEEP = "Equality check too deep"
_COMPARISON_TOO_DEEP = "Comparison too deep"


def _rank(value: Any) -> int:
    """Position of ``value``'s kind in the total order. Booleans are told apart by value."""
    if value is None:
        return _NULL
    if value is False:
        return _FALSE
    if value is True:
        return _TRUE
    kind = type_name(value)
    if kind == "number":
        return _NUMBER
    if kind == "string":
        return _STRING
    if kind == "array":
        return _ARRAY
    return _OBJECT


def _compare_numbers(left: Any, right: Any) -> int:
    """Numeric order with NaN first. NaN against NaN gives -1, as jq does."""
    a, b = float(left), float(right)
    if math.isnan(a):
        return -1
    if math.isnan(b):
        return 1
    if a < b:
        return -1
    if a > b:
        return 1
    return 0


def _sign(a: Any, b: Any) -> int:
    return -1 if a < b else (1 if a > b else 0)


def compare(left: Any, right: Any) -> int:
    """Return -1, 0 or 1 as ``left`` orders before, equal to, or after ``right``.

    Raises :class:`JqError` ``Comparison too deep`` when a container is nested more than
    :data:`MAX_DEPTH` levels below the top-level value. Pending work is a stack of
    ``(left, right, depth)`` pairs. A plain ``int`` on the stack is a deferred result, which is
    taken as soon as it is non-zero.
    """
    pending: list[Any] = [(left, right, 0)]
    while pending:
        item = pending.pop()
        if type(item) is int:
            if item:
                return item
            continue
        if len(item) == 4:
            # The values of two objects whose sorted key arrays compared equal, in key order.
            first, second, depth, keys = item
            for key in reversed(keys):
                pending.append((first[key], second[key], depth + 1))
            continue
        first, second, depth = item
        rank_first, rank_second = _rank(first), _rank(second)
        if rank_first != rank_second:
            return -1 if rank_first < rank_second else 1
        if rank_first == _NUMBER:
            result = _compare_numbers(first, second)
            if result:
                return result
        elif rank_first == _STRING:
            result = _sign(first, second)
            if result:
                return result
        elif rank_first == _ARRAY:
            if depth > MAX_DEPTH:
                raise JqError(_COMPARISON_TOO_DEEP)
            # Popped in order: the common elements, then the length decides a prefix.
            pending.append(_sign(len(first), len(second)))
            shared = min(len(first), len(second))
            for index in range(shared - 1, -1, -1):
                pending.append((first[index], second[index], depth + 1))
        elif rank_first == _OBJECT:
            if depth > MAX_DEPTH:
                raise JqError(_COMPARISON_TOO_DEEP)
            keys_first = sorted(first)
            keys_second = sorted(second)
            # The key arrays are compared first. Only when they are equal do both objects hold
            # the same keys, so the values are expanded later, from a four-field item.
            pending.append((first, second, depth, keys_first))
            pending.append((keys_first, keys_second, depth))
        # null, false and true are each equal to the same kind.
    return 0


def equal(left: Any, right: Any) -> bool:
    """Structural equality with jq's types: a boolean never equals a number, object key order is
    irrelevant, and NaN equals nothing.

    Raises :class:`JqError` ``Equality check too deep`` past :data:`MAX_DEPTH`.
    """
    pending: list[tuple[Any, Any, int]] = [(left, right, 0)]
    while pending:
        first, second, depth = pending.pop()
        kind = _rank(first)
        if kind != _rank(second):
            return False
        if kind == _ARRAY:
            if depth > MAX_DEPTH:
                raise JqError(_EQUALITY_TOO_DEEP)
            if len(first) != len(second):
                return False
            pending.extend((a, b, depth + 1) for a, b in zip(first, second))
        elif kind == _OBJECT:
            if depth > MAX_DEPTH:
                raise JqError(_EQUALITY_TOO_DEEP)
            if first.keys() != second.keys():
                return False
            pending.extend((first[key], second[key], depth + 1) for key in first)
        elif kind == _NUMBER:
            if float(first) != float(second):
                return False
        elif kind == _STRING:
            if first != second:
                return False
        # null, false and true: same kind means equal.
    return True
