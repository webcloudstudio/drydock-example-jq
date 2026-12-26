"""Path arithmetic, ``getpath`` and ``setpath`` (PATH-001).

A path is a tuple of keys: a string for an object field, a number for an array index, or an object
``{"start": s, "end": e}`` for a slice. The evaluator's path-tracking mode (see
:mod:`jqlang.evaluator`) builds these tuples; this module holds the operations on them and on
values, which take no evaluator state.

Every function here is iterative. A path of :data:`MAX_PATH_LENGTH` elements is accepted and one
longer raises ``Path too deep``, so nesting depth never reaches Python's recursion limit.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from typing import Any

from jqlang.errors import JqError
from jqlang.values import describe, type_name

#: Longest path that :func:`getpath` and :func:`setpath` accept.
MAX_PATH_LENGTH = 10000

#: Largest array index that :func:`setpath` will allocate for.
MAX_ARRAY_INDEX = 536870911

_TOO_DEEP = "Path too deep"


def truncated(value: Any) -> str:
    """The compact JSON of ``value`` shortened the way jq shortens values in its error messages."""
    text = describe(value)
    return text[len(type_name(value)) + 2 : -1]


def check_path(path: Any) -> list[Any]:
    """Return ``path`` as a list, or raise if it is not an array or is too long."""
    if not isinstance(path, list):
        raise JqError("Path must be specified as an array")
    if len(path) > MAX_PATH_LENGTH:
        raise JqError(_TOO_DEEP)
    return path


def lookup_step(base: Any, key: Any) -> Any:
    """``base[key]`` for one path element, with jq's indexing rules and error messages."""
    if isinstance(key, str):
        if isinstance(base, dict):
            return base.get(key)
        if base is None:
            return None
    elif isinstance(key, dict) and "start" in key and "end" in key:
        if base is None:
            return None
        if isinstance(base, (list, str)):
            begin, finish = _slice_bounds(len(base), key["start"], key["end"])
            return base[begin:finish]
    elif type_name(key) == "number":
        if isinstance(base, list):
            return _element(base, key)
        if base is None:
            return None
    raise JqError(f"Cannot index {type_name(base)} with {describe(key)}")


def getpath(value: Any, path: Any) -> Any:
    """The value at ``path``, or null where the path is absent. Non-array paths and over-long paths
    raise."""
    keys = check_path(path)
    current = value
    for key in keys:
        if current is None:
            return None
        current = lookup_step(current, key)
    return current


def setpath(value: Any, path: Any, new: Any) -> Any:
    """Return a copy of ``value`` with ``new`` stored at ``path``. ``value`` is never changed."""
    keys = check_path(path)
    containers: list[Any] = []
    current = value
    for index, key in enumerate(keys):
        containers.append(current)
        if index + 1 < len(keys):
            current = lookup_step(current, key)
    result = new
    for container, key in zip(reversed(containers), reversed(keys)):
        result = _store(container, key, result)
    return result


def _is_slice(key: Any) -> bool:
    return isinstance(key, dict) and "start" in key and "end" in key


def _store(container: Any, key: Any, child: Any) -> Any:
    """Return ``container`` with ``child`` stored at ``key``. The container is copied, not changed."""
    if isinstance(key, str):
        if container is None:
            return {key: child}
        if isinstance(container, dict):
            updated = dict(container)
            updated[key] = child
            return updated
    elif _is_slice(key):
        return _store_slice(container, key, child)
    elif type_name(key) == "number":
        if container is None or isinstance(container, list):
            return _store_element(list(container or []), key, child)
    elif isinstance(key, list) and isinstance(container, list):
        raise JqError("Cannot update field at array index of array")
    raise JqError(f"Cannot index {type_name(container)} with {describe(key)}")


def _store_element(items: list[Any], index: Any, child: Any) -> list[Any]:
    """Store ``child`` at a numeric index of ``items``, padding with null as needed."""
    number = float(index)
    if math.isnan(number):
        raise JqError("Cannot set array element at NaN index")
    if number < 0:
        if number + len(items) < 0:
            raise JqError("Out of bounds negative array index")
        number += len(items)
    if number > MAX_ARRAY_INDEX:
        raise JqError("Array index too large")
    position = math.trunc(number)
    if position >= len(items):
        items.extend([None] * (position - len(items) + 1))
    items[position] = child
    return items


def _store_slice(container: Any, key: dict[str, Any], child: Any) -> Any:
    """Replace the slice ``key`` of an array with the elements of the array ``child``."""
    if isinstance(container, str):
        raise JqError("Cannot update string slices")
    if container is not None and not isinstance(container, list):
        raise JqError(f"Cannot index {type_name(container)} with object")
    if not isinstance(child, list):
        raise JqError("A slice of an array can only be assigned another array")
    items = list(container or [])
    begin, finish = _slice_bounds(len(items), key["start"], key["end"])
    finish = max(finish, begin)
    return items[:begin] + child + items[finish:]


def _slice_bounds(size: int, start: Any, end: Any) -> tuple[int, int]:
    """Integer ``[begin, finish)`` bounds of a slice of a sequence of ``size`` items."""
    for bound in (start, end):
        if bound is not None and type_name(bound) != "number":
            raise JqError("Start and end indices of an array slice must be numbers")
    begin = _resolve(start, 0.0, size)
    finish = _resolve(end, float(size), size)
    return math.floor(begin), math.ceil(finish)


def _resolve(bound: Any, default: float, size: int) -> float:
    if bound is None or math.isnan(float(bound)):
        number = default
    else:
        number = float(bound)
        if number < 0:
            number += size
    return min(max(number, 0.0), float(size))


def _element(items: Sequence[Any], index: Any) -> Any:
    """``items[index]``: a fraction truncates toward zero, a negative index counts from the end, and
    an out-of-range or non-finite index yields null."""
    number = float(index)
    if math.isnan(number) or math.isinf(number):
        return None
    position = math.trunc(number)
    if position < 0:
        position += len(items)
    if 0 <= position < len(items):
        return items[position]
    return None


def delpaths(value: Any, paths: Any) -> Any:
    """Return a copy of ``value`` with every path in ``paths`` deleted together.

    All paths resolve against the original ``value``, so one deletion never shifts another. The
    empty path deletes everything. ``value`` is never changed.

    The walk is iterative: each container on a path becomes one node in a list, planned breadth
    first, then assembled from the deepest node upward. No Python recursion depth is used.
    """
    if not isinstance(paths, list):
        raise JqError("Paths must be specified as an array")
    for path in paths:
        if not isinstance(path, list):
            raise JqError("Path must be specified as an array")
        if len(path) > MAX_PATH_LENGTH:
            raise JqError(_TOO_DEEP)
    if not paths:
        return value
    if any(len(path) == 0 for path in paths):
        return None

    # Node i holds (container, sub-paths) and, once expanded, its assembler and child node ids.
    pending: list[tuple[Any, list[list[Any]]]] = [(value, paths)]
    expanded: list[tuple[Callable[[list[Any]], Any], list[int]]] = []
    index = 0
    while index < len(pending):
        container, subpaths = pending[index]
        children, assemble = _expand(container, subpaths)
        child_ids = []
        for child in children:
            child_ids.append(len(pending))
            pending.append(child)
        expanded.append((assemble, child_ids))
        index += 1

    values: list[Any] = [None] * len(pending)
    for position in range(len(pending) - 1, -1, -1):
        assemble, child_ids = expanded[position]
        values[position] = assemble([values[child] for child in child_ids])
    return values[0]


def _expand(
    container: Any, paths: list[list[Any]]
) -> tuple[list[tuple[Any, list[list[Any]]]], Callable[[list[Any]], Any]]:
    """Plan the deletion of ``paths`` (none empty) inside one container.

    Returns the child containers still to visit, each with the paths that continue into it, and
    an assembler that takes the children's results in the same order.
    """
    if container is None:
        return [], lambda _children: None
    if isinstance(container, dict):
        return _expand_object(container, paths)
    if isinstance(container, list):
        return _expand_array(container, paths)
    raise JqError(f"Cannot delete field at index of {type_name(container)}")


def _expand_object(
    container: dict[str, Any], paths: list[list[Any]]
) -> tuple[list[tuple[Any, list[list[Any]]]], Callable[[list[Any]], Any]]:
    removed: set[str] = set()
    groups: dict[str, list[list[Any]]] = {}
    for path in paths:
        key = path[0]
        if not isinstance(key, str):
            raise JqError(f"Cannot delete field at {describe(key)} index of object")
        if len(path) == 1:
            removed.add(key)
        else:
            groups.setdefault(key, []).append(path[1:])

    keys: list[str] = []
    children: list[tuple[Any, list[list[Any]]]] = []
    for key, subpaths in groups.items():
        if key in removed or container.get(key) is None:
            continue
        keys.append(key)
        children.append((container[key], subpaths))

    def assemble(values: list[Any]) -> dict[str, Any]:
        result = {key: item for key, item in container.items() if key not in removed}
        for key, child in zip(keys, values):
            result[key] = child
        return result

    return children, assemble


def _expand_array(
    container: list[Any], paths: list[list[Any]]
) -> tuple[list[tuple[Any, list[list[Any]]]], Callable[[list[Any]], Any]]:
    size = len(container)
    deletes: list[tuple[int, int]] = []
    point_groups: dict[int, list[list[Any]]] = {}
    range_groups: dict[tuple[int, int], list[list[Any]]] = {}
    for path in paths:
        key, rest = path[0], path[1:]
        if _is_slice(key):
            begin, finish = _slice_bounds(size, key["start"], key["end"])
            if begin >= finish:
                continue
            if rest:
                range_groups.setdefault((begin, finish), []).append(rest)
            else:
                deletes.append((begin, finish))
        elif type_name(key) == "number":
            position = _deletion_position(key, size)
            if position is None:
                continue
            if rest:
                point_groups.setdefault(position, []).append(rest)
            else:
                deletes.append((position, position + 1))
        else:
            raise JqError("Cannot delete field at object index of array")

    deleted = [False] * size
    for begin, finish in deletes:
        deleted[begin:finish] = [True] * (finish - begin)

    # A descendant piece replaces its positions in the output. Two pieces may not share a position.
    taken = [False] * size
    pieces: list[tuple[int, int, int, bool]] = []  # (begin, finish, child index, is slice)
    children: list[tuple[Any, list[list[Any]]]] = []
    for (begin, finish), subpaths in sorted(range_groups.items()):
        flags = deleted[begin:finish]
        if all(flags):
            continue
        if any(flags) or any(taken[begin:finish]):
            raise JqError("Cannot delete through overlapping slice paths")
        taken[begin:finish] = [True] * (finish - begin)
        pieces.append((begin, finish, len(children), True))
        children.append((container[begin:finish], subpaths))
    for position, subpaths in sorted(point_groups.items()):
        if deleted[position] or container[position] is None:
            continue
        if taken[position]:
            raise JqError("Cannot delete through overlapping slice paths")
        taken[position] = True
        pieces.append((position, position + 1, len(children), False))
        children.append((container[position], subpaths))
    pieces.sort()

    def assemble(values: list[Any]) -> list[Any]:
        result: list[Any] = []
        cursor = 0
        for begin, finish, child, is_slice in pieces:
            result.extend(item for offset, item in enumerate(container[cursor:begin], cursor)
                          if not deleted[offset])
            if is_slice:
                result.extend(values[child])
            else:
                result.append(values[child])
            cursor = finish
        result.extend(item for offset, item in enumerate(container[cursor:], cursor)
                      if not deleted[offset])
        return result

    return children, assemble


def _deletion_position(key: Any, size: int) -> int | None:
    """The array position a numeric deletion key selects, or ``None`` when nothing is selected.

    A fraction truncates toward zero and a negative index counts from the original length. NaN,
    infinite and out-of-range indices select nothing.
    """
    number = float(key)
    if math.isnan(number) or math.isinf(number):
        return None
    position = math.trunc(number)
    if position < 0:
        position += size
    return position if 0 <= position < size else None


def _delpaths_native(value: Any, paths: Any) -> Any:
    return delpaths(value, paths)


def _getpath_native(value: Any, path: Any) -> Any:
    return getpath(value, path)


def _setpath_native(value: Any, path: Any, new: Any) -> Any:
    return setpath(value, path, new)


#: Path builtins keyed ``name/arity``. Each is ``function(input, *arguments)``.
BUILTINS: dict[str, Callable[..., Any]] = {
    "getpath/1": _getpath_native,
    "setpath/2": _setpath_native,
    "delpaths/1": _delpaths_native,
}

__all__ = [
    "BUILTINS",
    "MAX_ARRAY_INDEX",
    "MAX_PATH_LENGTH",
    "check_path",
    "delpaths",
    "getpath",
    "lookup_step",
    "setpath",
    "truncated",
]
