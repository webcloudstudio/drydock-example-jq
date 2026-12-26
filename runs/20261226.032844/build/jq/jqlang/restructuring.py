"""Array restructuring: ``flatten`` (BLT-004).

``flatten`` and ``flatten($depth)`` are native, because the definition in ``sources/builtin.jq``
recurses once per nesting level and would overflow Python's stack on deep input. The native form
walks the nesting with an explicit stack. ``transpose``, ``reverse`` and ``combinations`` are jq
definitions in :mod:`jqlang.prelude`.

Each builtin takes the input first and its arguments after it, and raises :class:`JqError` for a
run-time failure.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Any

from jqlang.errors import JqError
from jqlang.values import describe

#: Sentinel for an exhausted iterator.
_NONE = object()


def _items(value: Any) -> Iterator[Any]:
    """The elements that ``.[]`` yields: an array's items or an object's values."""
    if isinstance(value, list):
        return iter(value)
    if isinstance(value, dict):
        return iter(value.values())
    raise JqError(f"Cannot iterate over {describe(value)}")


def _flatten_levels(value: Any, depth: float) -> list[Any]:
    """Replace nested arrays by their elements, down to ``depth`` levels. A depth of ``-1`` never
    runs out, which is how ``flatten/0`` is unlimited.

    The walk keeps one iterator per open array on an explicit stack, so nesting depth costs list
    entries rather than Python frames.
    """
    result: list[Any] = []
    stack: list[tuple[Iterator[Any], float]] = [(_items(value), depth)]
    while stack:
        items, remaining = stack[-1]
        item = next(items, _NONE)
        if item is _NONE:
            stack.pop()
        elif isinstance(item, list) and remaining != 0:
            stack.append((iter(item), remaining - 1))
        else:
            result.append(item)
    return result


def flatten(value: Any) -> list[Any]:
    """``flatten``: no depth limit."""
    return _flatten_levels(value, -1)


def flatten_to(value: Any, depth: Any) -> list[Any]:
    """``flatten($depth)``. ``depth`` must be a number."""
    if isinstance(depth, bool) or not isinstance(depth, (int, float)):
        raise JqError(f"{describe(depth)} is not a number")
    if depth < 0:
        raise JqError("flatten depth must not be negative")
    return _flatten_levels(value, depth)


#: Restructuring builtins keyed ``name/arity``. Each is ``function(input, *arguments)``.
BUILTINS: dict[str, Callable[..., Any]] = {
    "flatten/0": flatten,
    "flatten/1": flatten_to,
}
