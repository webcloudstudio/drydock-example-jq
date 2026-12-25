"""Object construction: the ``Object`` node, ``{k: v, ...}``.

``object_values(entries)`` returns the ``values(value, env)`` closure of the filter contract in
``jqi.compiler``. Each entry is a ``(key, value)`` pair of compiled filters, both evaluated against
the input of the object expression. For a shorthand entry such as ``{a}`` or ``{$x}`` the compiler
supplies the value filter itself.

Outputs are the cartesian product of all key and value outputs:

- the leftmost entry varies slowest, because entries are nested loops from left to right;
- within an entry the key varies slower than the value, because the key is the outer loop.

A later duplicate key overwrites the value of its first appearance and keeps that position, which is
how Python's ``dict`` already behaves. A key that is not a string raises ``JqError``. The check runs
once the value for that key has been produced, matching the order of jq's insert step.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Sequence
from typing import Any

from jqi.errors import JqError

__all__ = ["object_values"]

ValuesFn = Callable[[Any, Any], Iterator[Any]]


def object_values(entries: Sequence[tuple[Any, Any]]) -> ValuesFn:
    """Build the ``values`` closure for an object with the given ``(key, value)`` filter pairs."""
    pairs = tuple(entries)

    def values(data: Any, env: Any) -> Iterator[Any]:
        yield from _build(pairs, 0, data, env, ())

    return values


def _build(
    pairs: tuple[tuple[Any, Any], ...],
    index: int,
    data: Any,
    env: Any,
    chosen: tuple[tuple[Any, Any], ...],
) -> Iterator[dict[str, Any]]:
    """Yield one object for each combination of outputs of ``pairs[index:]``.

    ``chosen`` holds the ``(key, value)`` pairs already fixed by the entries to the left. Every
    yielded object is a fresh ``dict``, so a consumer never sees a later combination mutate it.
    """
    if index == len(pairs):
        yield dict(chosen)
        return
    key_filter, value_filter = pairs[index]
    for key in key_filter.values(data, env):
        # The value filter is run afresh for each key, so each key gets the full set of values.
        for item in value_filter.values(data, env):
            if not isinstance(key, str):
                raise JqError("Object keys must be strings")
            yield from _build(pairs, index + 1, data, env, (*chosen, (key, item)))
