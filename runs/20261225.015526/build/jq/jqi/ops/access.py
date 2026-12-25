"""Access operators on jq values: ``Index``, ``Slice``, ``Iterate`` and ``..`` (``recurse/0``).

Each operator is built from compiled operand filters and returns ``(values, paths)`` closures in the
filter contract of ``jqi.compiler``. The operand filters are used only through their ``values`` and
``paths`` attributes, so this module does not import the compiler.

Evaluation order follows the specification: for ``T[K]`` and ``T[A:B]`` the key or bound filters are
the outer loops, evaluated against the outer input, and the target is the inner loop.

``?`` suppresses a ``JqError`` raised by the access itself only. Errors raised while the target or
the key filter is producing values propagate unchanged.

In path mode a path is a jq array of components, or ``None`` when the value was not reached by a
path. Accessing a value whose path is ``None`` is an invalid path expression.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Iterator
from typing import Any

from jqi.builtins.registry import register
from jqi.encoder import dumps
from jqi.errors import JqError, type_name
from jqi.ops.arithmetic import is_number

__all__ = ["Recurse", "index_closures", "iterate_closures", "slice_closures"]

_MISSING = object()

ValuesFn = Callable[[Any, Any], Iterator[Any]]
PathsFn = Callable[[Any, Any, Any], Iterator[tuple[Any, Any]]]


# --- value operations ----------------------------------------------------------------------------


def _same(left: Any, right: Any) -> bool:
    """Structural jq equality: a boolean is never equal to a number, unlike Python's ``==``."""
    if type_name(left) != type_name(right):
        return False
    if isinstance(left, list):
        return len(left) == len(right) and all(_same(a, b) for a, b in zip(left, right))
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(_same(left[k], right[k]) for k in left)
    return left == right


def _key_text(key: Any) -> str:
    return dumps(key, literals=False)


def _element(items: list[Any], key: float) -> Any:
    """Array element at a number: truncated toward zero, negative from the end, else ``null``."""
    if math.isnan(key) or math.isinf(key):
        return None
    position = math.trunc(key)
    if position < 0:
        position += len(items)
    if 0 <= position < len(items):
        return items[position]
    return None


def _subarray_positions(haystack: list[Any], needle: list[Any]) -> list[float]:
    """Start positions where ``needle`` occurs as a contiguous subarray. An empty needle gives ``[]``."""
    if not needle:
        return []
    width = len(needle)
    return [
        float(start)
        for start in range(len(haystack) - width + 1)
        if all(_same(haystack[start + offset], needle[offset]) for offset in range(width))
    ]


def _index(container: Any, key: Any) -> Any:
    """``container[key]`` for one container and one key. Raises ``JqError`` for an invalid pair."""
    if isinstance(container, dict) and isinstance(key, str):
        return container.get(key)
    if isinstance(container, list) and is_number(key):
        return _element(container, key)
    if isinstance(container, list) and isinstance(key, list):
        return _subarray_positions(container, key)
    if container is None and (isinstance(key, str) or is_number(key)):
        return None
    raise JqError(
        f"Cannot index {type_name(container)} with {type_name(key)} ({_key_text(key)})"
    )


def _slice_bound(bound: Any, default: float) -> float:
    """A slice bound as a double. ``None`` (omitted or ``null``) and NaN give ``default``."""
    if bound is None:
        return default
    if not is_number(bound):
        raise JqError("Start and end indices of an array slice must be numbers")
    if math.isnan(bound):
        return default
    return float(bound)


def _slice(container: Any, start: Any, end: Any) -> Any:
    """``container[start:end]`` for one container and one pair of bounds."""
    if container is None:
        return None
    if not isinstance(container, (list, str)):
        raise JqError(f"Cannot index {type_name(container)} with object")
    length = float(len(container))
    low = _slice_bound(start, 0.0)
    high = _slice_bound(end, length)
    # A negative bound counts from the end; then both clamp to the valid range.
    if low < 0:
        low += length
    if high < 0:
        high += length
    low = min(max(low, 0.0), length)
    high = min(high, length)
    if high < low:
        high = low
    return container[math.floor(low) : math.ceil(high)]


def _entries(container: Any) -> list[tuple[Any, Any]]:
    """The ``(key, value)`` pairs that ``.[]`` yields. Array keys are numbers, object keys strings."""
    if isinstance(container, list):
        return [(float(position), item) for position, item in enumerate(container)]
    if isinstance(container, dict):
        return list(container.items())
    raise JqError(f"Cannot iterate over {type_name(container)} ({_key_text(container)})")


def _children(container: Any) -> list[tuple[Any, Any]]:
    """The children that ``..`` descends into: none for a scalar."""
    if isinstance(container, (list, dict)):
        return _entries(container)
    return []


def _require_path(container: Any, path: Any) -> None:
    if path is None:
        raise JqError(f"Invalid path expression with result {_key_text(container)}")


def _attempt(optional: bool, operation: Callable[..., Any], *args: Any) -> Any:
    """Run one access. Under ``?`` a ``JqError`` from the access gives ``_MISSING``."""
    try:
        return operation(*args)
    except JqError:
        if optional:
            return _MISSING
        raise


def _choices(filter_: Any, value: Any, env: Any) -> Iterable[Any]:
    """Outputs of an optional bound filter. An omitted bound is the single choice ``None``."""
    if filter_ is None:
        return (None,)
    return filter_.values(value, env)


# --- closures ------------------------------------------------------------------------------------


def index_closures(target: Any, key: Any, optional: bool) -> tuple[ValuesFn, PathsFn]:
    """``target[key]``, with ``key`` evaluated against the outer input."""

    def values(value: Any, env: Any) -> Iterator[Any]:
        for wanted in key.values(value, env):
            for container in target.values(value, env):
                result = _attempt(optional, _index, container, wanted)
                if result is not _MISSING:
                    yield result

    def paths(value: Any, path: Any, env: Any) -> Iterator[tuple[Any, Any]]:
        for wanted in key.values(value, env):
            for container, container_path in target.paths(value, path, env):
                outcome = _attempt(
                    optional, _index_path, container, container_path, wanted
                )
                if outcome is not _MISSING:
                    yield outcome

    return values, paths


def _index_path(container: Any, container_path: Any, wanted: Any) -> tuple[Any, Any]:
    _require_path(container, container_path)
    return _index(container, wanted), [*container_path, wanted]


def slice_closures(
    target: Any, start: Any, end: Any, optional: bool
) -> tuple[ValuesFn, PathsFn]:
    """``target[start:end]``. Either bound filter may be ``None`` when the bound is omitted."""

    def values(value: Any, env: Any) -> Iterator[Any]:
        for low in _choices(start, value, env):
            for high in _choices(end, value, env):
                for container in target.values(value, env):
                    result = _attempt(optional, _slice, container, low, high)
                    if result is not _MISSING:
                        yield result

    def paths(value: Any, path: Any, env: Any) -> Iterator[tuple[Any, Any]]:
        for low in _choices(start, value, env):
            for high in _choices(end, value, env):
                for container, container_path in target.paths(value, path, env):
                    outcome = _attempt(
                        optional, _slice_path, container, container_path, low, high
                    )
                    if outcome is not _MISSING:
                        yield outcome

    return values, paths


def _slice_path(
    container: Any, container_path: Any, low: Any, high: Any
) -> tuple[Any, Any]:
    _require_path(container, container_path)
    component = {"start": low, "end": high}
    return _slice(container, low, high), [*container_path, component]


def iterate_closures(target: Any, optional: bool) -> tuple[ValuesFn, PathsFn]:
    """``target[]``: each array element or object value, in order."""

    def values(value: Any, env: Any) -> Iterator[Any]:
        for container in target.values(value, env):
            entries = _attempt(optional, _entries, container)
            if entries is not _MISSING:
                for _, item in entries:
                    yield item

    def paths(value: Any, path: Any, env: Any) -> Iterator[tuple[Any, Any]]:
        for container, container_path in target.paths(value, path, env):
            entries = _attempt(optional, _entries_path, container, container_path)
            if entries is not _MISSING:
                yield from entries

    return values, paths


def _entries_path(container: Any, container_path: Any) -> list[tuple[Any, Any]]:
    _require_path(container, container_path)
    return [(item, [*container_path, key]) for key, item in _entries(container)]


# --- recursive descent ---------------------------------------------------------------------------


class Recurse:
    """``..`` (``recurse/0``): the input, then every descendant, in pre-order."""

    def values(self, args: tuple[Any, ...], value: Any, env: Any) -> Iterator[Any]:
        # An explicit stack keeps deep documents out of Python recursion.
        stack = [value]
        while stack:
            current = stack.pop()
            yield current
            stack.extend(item for _, item in reversed(_children(current)))

    def paths(self, args: tuple[Any, ...], value: Any, path: Any, env: Any) -> Iterator[Any]:
        stack = [(value, path)]
        while stack:
            current, current_path = stack.pop()
            yield current, current_path
            children = [
                (item, None if current_path is None else [*current_path, key])
                for key, item in _children(current)
            ]
            stack.extend(reversed(children))


register("recurse", 0, Recurse())
