"""Assignment operators (PATH-003): ``=``, ``|=``, ``op=`` and ``//=``.

The left side is a path expression, run in path-tracking mode against the original input. Each
builder here takes the compiled left side as a path filter ``(value, path, env) -> pairs`` and the
right side or update as a value filter, and returns a filter ``(value, env) -> outputs``.

- ``lhs = rhs``: for each output of ``rhs`` (evaluated on the original input), one result with every
  path of ``lhs`` set to that output.
- ``lhs |= f``: paths are visited in order. Each takes the first output of ``f`` at the current value
  at that path; ``f`` is not pulled further. Paths for which ``f`` yields nothing are deleted together
  at the end, as ``_modify`` in ``sources/builtin.jq`` does.
- ``lhs op= rhs``: once per output ``$v`` of ``rhs`` (on the original input), ``lhs |= . op $v``.
- ``lhs //= rhs``: once per output ``$v`` of ``rhs``, ``lhs |= . // $v``.

Values are never changed: :mod:`jqlang.paths` returns copies, so no other reference observes an
assignment.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Any

from jqlang import arithmetic, paths
from jqlang.errors import JqError

#: A path filter as compiled by the evaluator: ``(value, path, env) -> (output, path)`` pairs.
PathFilter = Callable[[Any, tuple | None, Any], Iterator[tuple[Any, tuple | None]]]
#: A value filter as compiled by the evaluator: ``(value, env) -> outputs``.
ValueFilter = Callable[[Any, Any], Iterator[Any]]
#: A filter returned by a builder: ``(value, env) -> outputs``.
Filter = Callable[[Any, Any], Iterator[Any]]
#: The update applied to the value at one path: current value to its first output, or nothing.
Update = Callable[[Any], Iterator[Any]]

#: Marks an update that produced no output. A ``None`` output is a real value, so it cannot.
_NO_OUTPUT = object()


def _truthy(value: Any) -> bool:
    """jq truthiness: only ``false`` and ``null`` are false."""
    return value is not None and value is not False


def _target_paths(lhs: PathFilter, value: Any, env: Any) -> Iterator[list[Any]]:
    """Each path of ``lhs`` on the original ``value``, in order, as a list. A non-path output raises."""
    for produced, produced_path in lhs(value, (), env):
        if produced_path is None:
            raise JqError(f"Invalid path expression with result {paths.truncated(produced)}")
        yield list(produced_path)


def _modify(value: Any, lhs: PathFilter, env: Any, update: Update) -> Any:
    """Apply ``update`` at every path of ``lhs``, then delete the paths it gave no output for."""
    state = value
    deletions: list[list[Any]] = []
    for path in _target_paths(lhs, value, env):
        current = paths.getpath(state, path)
        first = next(update(current), _NO_OUTPUT)
        if first is _NO_OUTPUT:
            deletions.append(path)
        else:
            state = paths.setpath(state, path, first)
    return paths.delpaths(state, deletions)


def assign(lhs: PathFilter, rhs: ValueFilter) -> Filter:
    """``lhs = rhs``: one result per output of ``rhs``, each with every ``lhs`` path set to it."""

    def assignment(value: Any, env: Any) -> Iterator[Any]:
        for new in rhs(value, env):
            state = value
            for path in _target_paths(lhs, value, env):
                state = paths.setpath(state, path, new)
            yield state

    return assignment


def update(lhs: PathFilter, body: ValueFilter) -> Filter:
    """``lhs |= body``: the first output of ``body`` at each path, with empty-output paths deleted."""

    def update_assignment(value: Any, env: Any) -> Iterator[Any]:
        yield _modify(value, lhs, env, lambda current: body(current, env))

    return update_assignment


def compound(lhs: PathFilter, rhs: ValueFilter, operator: str) -> Filter:
    """``lhs op= rhs`` for an arithmetic operator ``op``: once per output ``$v`` of ``rhs``,
    ``lhs |= . op $v``."""
    combine = arithmetic.BINARY[operator]

    def compound_assignment(value: Any, env: Any) -> Iterator[Any]:
        for operand in rhs(value, env):
            yield _modify(
                value, lhs, env, lambda current: iter((combine(current, operand),))
            )

    return compound_assignment


def alternative_assignment(lhs: PathFilter, rhs: ValueFilter) -> Filter:
    """``lhs //= rhs``: once per output ``$v`` of ``rhs``, ``lhs |= . // $v``."""

    def alternative(value: Any, env: Any) -> Iterator[Any]:
        for operand in rhs(value, env):
            yield _modify(
                value,
                lhs,
                env,
                lambda current: iter((current if _truthy(current) else operand,)),
            )

    return alternative
