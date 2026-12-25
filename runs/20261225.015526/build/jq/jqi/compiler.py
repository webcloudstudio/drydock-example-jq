"""Static resolution and compilation of the syntax tree into generator closures.

``compile_program(source)`` parses and compiles once and returns a reusable ``program(value)``.
Each call returns a lazy iterator of the outputs for that input.

A compiled filter is a ``Filter`` holding two closures, following ``ARCHITECTURE.md``:

- ``values(value, env)`` yields each output in order. Backtracking is resuming the generator.
- ``paths(value, path, env)`` yields ``(output, path)`` pairs. ``path`` is ``None`` when the output
  was not reached by a path.

The environment is an immutable mapping. This story binds no names, so every variable is unbound.
Any node type that no story has implemented yet is a ``CompileError``.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from types import MappingProxyType
from typing import Any

from jqi.builtins import lookup
from jqi.errors import CompileError
from jqi.ops.access import index_closures, iterate_closures, slice_closures
from jqi.ops.arithmetic import BINARY_OPERATORS, negate
from jqi.ops.objects import object_values
from jqi.parser import (
    Array,
    BinOp,
    Call,
    Comma,
    Identity,
    Index,
    Iterate,
    Literal,
    Module,
    Negate,
    Node,
    Object,
    ObjectEntry,
    Pipe,
    Slice,
    Var,
    parse,
)

__all__ = ["Filter", "compile_program"]

Env = Mapping[str, Any]
EMPTY_ENV: Env = MappingProxyType({})

ValuesFn = Callable[[Any, Env], Iterator[Any]]
PathsFn = Callable[[Any, Any, Env], Iterator[tuple[Any, Any]]]


class Filter:
    """A compiled filter: its ``values`` and ``paths`` closures."""

    __slots__ = ("paths", "values")

    def __init__(self, values: ValuesFn, paths: PathsFn) -> None:
        self.values = values
        self.paths = paths


def compile_program(source: str) -> Callable[[Any], Iterator[Any]]:
    """Parse and compile ``source``. Return ``program(value)``, which yields the outputs in order.

    A lexical, syntactic or static failure raises ``CompileError`` here, before any input is read.
    """
    root = _compile(parse(source))
    values = root.values

    def program(value: Any) -> Iterator[Any]:
        return values(value, EMPTY_ENV)

    return program


def _default_paths(values: ValuesFn) -> PathsFn:
    """Path mode for a filter that is not a path expression: every output has no path."""

    def paths(value: Any, path: Any, env: Env) -> Iterator[tuple[Any, Any]]:
        for output in values(value, env):
            yield output, None

    return paths


def _compile(node: Node) -> Filter:
    if isinstance(node, Module):
        if node.imports:
            raise CompileError("module imports are not supported yet")
        return _compile(node.body)
    if isinstance(node, Identity):
        return _identity()
    if isinstance(node, Literal):
        return _literal(node.value)
    if isinstance(node, Pipe):
        return _pipe(_compile(node.left), _compile(node.right))
    if isinstance(node, Comma):
        return _comma(_compile(node.left), _compile(node.right))
    if isinstance(node, Array):
        return _array(None if node.body is None else _compile(node.body))
    if isinstance(node, Negate):
        return _negate(_compile(node.operand))
    if isinstance(node, BinOp) and node.op in BINARY_OPERATORS:
        return _binary(BINARY_OPERATORS[node.op], _compile(node.left), _compile(node.right))
    if isinstance(node, Object):
        return _object(tuple(_object_entry(entry) for entry in node.entries))
    if isinstance(node, Call):
        return _call(node.name, tuple(_compile(arg) for arg in node.args))
    if isinstance(node, Index):
        target = _compile(node.target)
        return Filter(*index_closures(target, _compile(node.key), node.optional))
    if isinstance(node, Slice):
        target = _compile(node.target)
        start = None if node.start is None else _compile(node.start)
        end = None if node.end is None else _compile(node.end)
        return Filter(*slice_closures(target, start, end, node.optional))
    if isinstance(node, Iterate):
        return Filter(*iterate_closures(_compile(node.target), node.optional))
    if isinstance(node, Var):
        raise CompileError(f"${node.name} is not defined")
    raise CompileError(f"{type(node).__name__} is not implemented yet")


def _identity() -> Filter:
    def values(value: Any, env: Env) -> Iterator[Any]:
        yield value

    def paths(value: Any, path: Any, env: Env) -> Iterator[tuple[Any, Any]]:
        yield value, path

    return Filter(values, paths)


def _literal(literal: Any) -> Filter:
    def values(value: Any, env: Env) -> Iterator[Any]:
        yield literal

    return Filter(values, _default_paths(values))


def _pipe(left: Filter, right: Filter) -> Filter:
    def values(value: Any, env: Env) -> Iterator[Any]:
        for middle in left.values(value, env):
            yield from right.values(middle, env)

    def paths(value: Any, path: Any, env: Env) -> Iterator[tuple[Any, Any]]:
        for middle, middle_path in left.paths(value, path, env):
            yield from right.paths(middle, middle_path, env)

    return Filter(values, paths)


def _comma(left: Filter, right: Filter) -> Filter:
    def values(value: Any, env: Env) -> Iterator[Any]:
        yield from left.values(value, env)
        yield from right.values(value, env)

    def paths(value: Any, path: Any, env: Env) -> Iterator[tuple[Any, Any]]:
        yield from left.paths(value, path, env)
        yield from right.paths(value, path, env)

    return Filter(values, paths)


def _array(body: Filter | None) -> Filter:
    def values(value: Any, env: Env) -> Iterator[Any]:
        if body is None:
            yield []
        else:
            yield list(body.values(value, env))

    return Filter(values, _default_paths(values))


def _negate(operand: Filter) -> Filter:
    def values(value: Any, env: Env) -> Iterator[Any]:
        for number in operand.values(value, env):
            yield negate(number)

    return Filter(values, _default_paths(values))


def _binary(apply: Callable[[Any, Any], Any], left: Filter, right: Filter) -> Filter:
    """``L op R``: both operands see the same input. The right generator is the outer loop, so for
    each output ``b`` of ``R`` the left generator runs again and yields ``apply(a, b)`` for each
    output ``a`` of ``L``."""

    def values(value: Any, env: Env) -> Iterator[Any]:
        for operand_right in right.values(value, env):
            for operand_left in left.values(value, env):
                yield apply(operand_left, operand_right)

    return Filter(values, _default_paths(values))


def _object(entries: tuple[tuple[Filter, Filter], ...]) -> Filter:
    values = object_values(entries)
    return Filter(values, _default_paths(values))


def _object_entry(entry: ObjectEntry) -> tuple[Filter, Filter]:
    """Compile one ``(key, value)`` pair. A shorthand entry with no value indexes the input by its key.

    The shorthand value is ``.[key]`` on the object's input, so the key filter runs once per input.
    """
    key = _compile(entry.key)
    if entry.value is None:
        return key, Filter(*index_closures(_identity(), key, False))
    return key, _compile(entry.value)


def _call(name: str, args: tuple[Filter, ...]) -> Filter:
    impl = lookup(name, len(args))
    if impl is None:
        raise CompileError(f"{name}/{len(args)} is not defined")

    def values(value: Any, env: Env) -> Iterator[Any]:
        return impl.values(args, value, env)

    if hasattr(impl, "paths"):
        def paths(value: Any, path: Any, env: Env) -> Iterator[tuple[Any, Any]]:
            return impl.paths(args, value, path, env)
    else:
        paths = _default_paths(values)

    return Filter(values, paths)
