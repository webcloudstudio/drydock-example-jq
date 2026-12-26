"""Looping generators: ``range``, ``while``, ``until``, ``repeat`` and ``recurse`` (FLOW-005).

Each builtin keeps the meaning of its definition in ``sources/builtin.jq``, but none of them recurses
through Python generators. Tree-shaped loops (``while``, ``until``, ``recurse``) are walked by
:func:`_walk`, which keeps an explicit stack of live node generators, so a chain of any length
costs list entries rather than Python stack frames. ``range`` and ``repeat`` are flat loops.

Every builder takes the compiled argument filters and returns a filter ``(value, env) -> iterator``.
:data:`BUILTINS` is the registry the evaluator consults, keyed ``name/arity``.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterator, Mapping
from typing import Any

from jqlang.errors import JqError
from jqlang.values import type_name

Env = Mapping[str, Any]
Filter = Callable[[Any, Env], Iterator[Any]]
#: Builds a filter from the compiled argument filters of one call.
Builder = Callable[[tuple[Filter, ...]], Filter]

#: Events a node generator yields: an output to emit, or a child node to explore before going on.
_EMIT = 0
_CHILD = 1
_DONE = object()

_RANGE_ERROR = "Range bounds must be numeric"


def _truthy(value: Any) -> bool:
    return value is not None and value is not False


def _number(value: Any) -> Any:
    if type_name(value) != "number":
        raise JqError(_RANGE_ERROR)
    return value


def _walk(node: Callable[[Any, Env], Iterator[tuple[int, Any]]], value: Any, env: Env) -> Iterator[Any]:
    """Depth-first, left-to-right walk of a tree of nodes, without Python recursion.

    ``node(value, env)`` yields ``(_EMIT, output)`` or ``(_CHILD, child)`` in order. Each child is
    fully explored before the parent's generator is resumed, so outputs come out in the order the
    recursive jq definitions produce them.
    """
    stack = [node(value, env)]
    while stack:
        event = next(stack[-1], _DONE)
        if event is _DONE:
            stack.pop()
            continue
        kind, payload = event
        if kind == _EMIT:
            yield payload
        else:
            stack.append(node(payload, env))


def _looping(node: Callable[[Any, Env], Iterator[tuple[int, Any]]]) -> Filter:
    def loop(value: Any, env: Env) -> Iterator[Any]:
        return _walk(node, value, env)

    return loop


# --------------------------------------------------------------------------------------------
# range
# --------------------------------------------------------------------------------------------


def _range_items(start: Any, stop: Any, step: Any) -> Iterator[Any]:
    """Count from ``start`` by ``step`` while below ``stop`` (positive step) or above it (negative
    step). A zero step, or a NaN bound, yields nothing."""
    current = start
    if step > 0:
        while current < stop:
            yield current
            current = current + step
    elif step < 0:
        while current > stop:
            yield current
            current = current + step


def _range_one(bound: Filter) -> Filter:
    """``range($x)``, which is ``range(0; $x)``."""

    def range_(value: Any, env: Env) -> Iterator[Any]:
        for stop in bound(value, env):
            yield from _range_items(0, _number(stop), 1)

    return range_


def _range_two(low: Filter, high: Filter) -> Filter:
    """``range($from; $upto)``. ``$from`` is the outer loop."""

    def range_(value: Any, env: Env) -> Iterator[Any]:
        for start in low(value, env):
            for stop in high(value, env):
                yield from _range_items(_number(start), _number(stop), 1)

    return range_


def _range_three(init: Filter, upto: Filter, by: Filter) -> Filter:
    """``range($init; $upto; $by)``. The arguments nest with ``$init`` outermost."""

    def range_(value: Any, env: Env) -> Iterator[Any]:
        for start in init(value, env):
            for stop in upto(value, env):
                for step in by(value, env):
                    yield from _range_items(_number(start), _number(stop), _number(step))

    return range_


# --------------------------------------------------------------------------------------------
# while, until, repeat, recurse
# --------------------------------------------------------------------------------------------


def _while_node(cond: Filter, update: Filter) -> Callable[[Any, Env], Iterator[tuple[int, Any]]]:
    """``if cond then ., (update | _while) else empty end``, one node per value."""

    def node(value: Any, env: Env) -> Iterator[tuple[int, Any]]:
        for truth in cond(value, env):
            if _truthy(truth):
                yield _EMIT, value
                for nxt in update(value, env):
                    yield _CHILD, nxt

    return node


def _until_node(cond: Filter, update: Filter) -> Callable[[Any, Env], Iterator[tuple[int, Any]]]:
    """``if cond then . else (update | _until) end``, one node per value."""

    def node(value: Any, env: Env) -> Iterator[tuple[int, Any]]:
        for truth in cond(value, env):
            if _truthy(truth):
                yield _EMIT, value
            else:
                for nxt in update(value, env):
                    yield _CHILD, nxt

    return node


def _recurse_node(step: Filter) -> Callable[[Any, Env], Iterator[tuple[int, Any]]]:
    """``def r: ., (f | r)``."""

    def node(value: Any, env: Env) -> Iterator[tuple[int, Any]]:
        yield _EMIT, value
        for nxt in step(value, env):
            yield _CHILD, nxt

    return node


def _recurse_filtered_node(
    step: Filter, cond: Filter
) -> Callable[[Any, Env], Iterator[tuple[int, Any]]]:
    """``def r: ., (f | select(cond) | r)``: a child is explored once per truthy output of ``cond``."""

    def node(value: Any, env: Env) -> Iterator[tuple[int, Any]]:
        yield _EMIT, value
        for nxt in step(value, env):
            for truth in cond(nxt, env):
                if _truthy(truth):
                    yield _CHILD, nxt

    return node


def _children_node(value: Any, env: Env) -> Iterator[tuple[int, Any]]:
    """``recurse(.[]?)``: the value, then each element or each object value, in order."""
    yield _EMIT, value
    if isinstance(value, list):
        for item in value:
            yield _CHILD, item
    elif isinstance(value, dict):
        for item in value.values():
            yield _CHILD, item


def _repeat(exp: Filter) -> Filter:
    """``repeat(exp)``: every output of ``exp`` on the same input, then again, forever. Each pass is a
    flat loop, so the stream never nests generators."""

    def repeat_(value: Any, env: Env) -> Iterator[Any]:
        while True:
            yield from exp(value, env)

    return repeat_


# --------------------------------------------------------------------------------------------
# Registry
# --------------------------------------------------------------------------------------------


def _builder(node_for: Callable[..., Callable[[Any, Env], Iterator[tuple[int, Any]]]]) -> Builder:
    def build(args: tuple[Filter, ...]) -> Filter:
        return _looping(node_for(*args))

    return build


def _nan(_value: Any) -> float:
    """``nan``: the not-a-number number. It orders before every number and equals nothing."""
    return math.nan


#: Native builtins keyed ``name/arity`` that this module defines. Each is ``function(input, ...)``.
#: ``nan`` is here because the NaN slice programs of the loop corpus need it.
NATIVE_BUILTINS: dict[str, Callable[..., Any]] = {"nan/0": _nan}

#: The loop builtins keyed by ``name/arity``. Each takes the compiled argument filters.
BUILTINS: dict[str, Builder] = {
    "range/1": lambda args: _range_one(args[0]),
    "range/2": lambda args: _range_two(args[0], args[1]),
    "range/3": lambda args: _range_three(args[0], args[1], args[2]),
    "while/2": _builder(_while_node),
    "until/2": _builder(_until_node),
    "repeat/1": lambda args: _repeat(args[0]),
    "recurse/0": lambda args: _looping(_children_node),
    "recurse/1": _builder(_recurse_node),
    "recurse/2": _builder(_recurse_filtered_node),
}
