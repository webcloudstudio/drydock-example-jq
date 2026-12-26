"""Sorting, grouping, uniqueness, extrema and binary search (BLT-003).

Every ordering uses :func:`jqlang.ordering.compare`, the one total order of jq values, including its
depth limit. The ``_by`` forms receive their keys from the prelude as ``map([f])``, so each key is an
array of every output of ``f``, and this module only orders by those keys.

Each function takes the input value first. A non-array input raises a catchable :class:`JqError`.
"""

from __future__ import annotations

from collections.abc import Callable
from functools import cmp_to_key
from typing import Any

from jqlang import ordering
from jqlang.errors import JqError
from jqlang.values import describe


def _require_array(value: Any, verb: str) -> list[Any]:
    if not isinstance(value, list):
        raise JqError(f"{describe(value)} cannot be {verb}, as it is not an array")
    return value


def _order(keys: list[Any]) -> list[int]:
    """Positions of ``keys`` in ascending order. Python's sort is stable, so ties keep input order."""
    return sorted(range(len(keys)), key=cmp_to_key(lambda i, j: ordering.compare(keys[i], keys[j])))


def _groups(items: list[Any], keys: list[Any]) -> list[list[Any]]:
    """Elements grouped by equal key, groups in key order, elements in input order."""
    groups: list[list[Any]] = []
    group_key: Any = None
    for position in _order(keys):
        if groups and ordering.compare(keys[position], group_key) == 0:
            groups[-1].append(items[position])
        else:
            groups.append([items[position]])
            group_key = keys[position]
    return groups


def _extreme(items: list[Any], keys: list[Any], want_max: bool) -> Any:
    """The element with the least or greatest key. The first of equal minima is taken, the last of
    equal maxima. An empty array gives null."""
    if not items:
        return None
    best = 0
    for index in range(1, len(items)):
        order = ordering.compare(keys[index], keys[best])
        if (order >= 0) if want_max else (order < 0):
            best = index
    return items[best]


# --------------------------------------------------------------------------------------------
# Builtins
# --------------------------------------------------------------------------------------------


def sort(value: Any) -> list[Any]:
    """The array in jq order, stable for equal elements."""
    items = _require_array(value, "sorted")
    return sorted(items, key=cmp_to_key(ordering.compare))


def sort_by_impl(value: Any, keys: Any) -> list[Any]:
    """``sort_by(f)`` once ``keys`` is ``map([f])``."""
    items = _require_array(value, "sorted")
    return [items[position] for position in _order(keys)]


def group_by_impl(value: Any, keys: Any) -> list[list[Any]]:
    """``group_by(f)`` once ``keys`` is ``map([f])``."""
    return _groups(_require_array(value, "grouped"), keys)


def unique(value: Any) -> list[Any]:
    """The first element of each group of equal elements, in ascending order."""
    items = _require_array(value, "sorted")
    return [group[0] for group in _groups(items, items)]


def unique_by_impl(value: Any, keys: Any) -> list[Any]:
    """The first element of each group of equal keys, in ascending key order."""
    return [group[0] for group in _groups(_require_array(value, "sorted"), keys)]


def min_(value: Any) -> Any:
    items = _require_array(value, "sorted")
    return _extreme(items, items, want_max=False)


def max_(value: Any) -> Any:
    items = _require_array(value, "sorted")
    return _extreme(items, items, want_max=True)


def min_by_impl(value: Any, keys: Any) -> Any:
    return _extreme(_require_array(value, "sorted"), keys, want_max=False)


def max_by_impl(value: Any, keys: Any) -> Any:
    return _extreme(_require_array(value, "sorted"), keys, want_max=True)


def bsearch(value: Any, target: Any) -> int:
    """An index of ``target`` in the sorted array, or ``-1 - insertion_point`` when it is absent."""
    if not isinstance(value, list):
        raise JqError(f"{describe(value)} cannot be searched from")
    low, high = 0, len(value)
    while low < high:
        middle = (low + high) // 2
        order = ordering.compare(value[middle], target)
        if order == 0:
            return middle
        if order < 0:
            low = middle + 1
        else:
            high = middle
    return -1 - low


#: The ordering builtins keyed by ``name/arity``. Each is ``function(input, *arguments)``.
BUILTINS: dict[str, Callable[..., Any]] = {
    "sort/0": sort,
    "unique/0": unique,
    "min/0": min_,
    "max/0": max_,
    "bsearch/1": bsearch,
    "_sort_by_impl/1": sort_by_impl,
    "_group_by_impl/1": group_by_impl,
    "_unique_by_impl/1": unique_by_impl,
    "_min_by_impl/1": min_by_impl,
    "_max_by_impl/1": max_by_impl,
}
