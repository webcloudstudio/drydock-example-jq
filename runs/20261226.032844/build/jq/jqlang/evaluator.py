"""Compiles a jq program into generator filters.

Evaluation contract. Every filter compiles to a callable ``filter(value, env)`` that returns an
ordered Python generator of outputs:

- zero, one or many outputs are all normal; no layer collapses a stream to a single value;
- outputs are produced lazily, so a consumer may stop early;
- ``env`` holds lexical bindings. It is extended by :func:`extend_env`, never mutated, so
  backtracking sees the values that were current when each output was produced;
- values are immutable by convention; an operation that changes a value returns a new one.

:func:`compile_program` parses the whole grammar (see :mod:`jqlang.parser`). Evaluated forms:

- the literal forms: ``.``, ``null``, ``true``, ``false``, number literals, a negated number
  literal, ``{}``, ``[]`` and string literals with escapes and ``\\(...)`` interpolation;
- field and index access (``.foo``, ``."foo"``, ``.[k]``), slices (``.[a:b]``), iteration
  (``.[]``), the ``?`` suffix on those, pipe ``|`` and comma ``,``;
- array construction ``[query]`` and object construction ``{key: value, ...}`` with cartesian
  products over multi-output keys and values, and recursive descent ``..``;
- arithmetic: ``+ - * / %`` and unary minus, by :mod:`jqlang.arithmetic`, with the right operand
  as the outer loop;
- assignment ``=``, ``|=``, ``+=``, ``-=``, ``*=``, ``/=``, ``%=`` and ``//=``, by
  :mod:`jqlang.assignment`, over left sides evaluated in path-tracking mode;
- comparisons ``== != < <= > >=`` by :mod:`jqlang.ordering`, and ``and``, ``or``, ``not``;
- variables ``$name`` and ``$__loc__``, and ``EXPR as PATTERN | BODY`` with array and object
  patterns, under lexical scope;
- ``if``/``elif``/``else``/``end`` with a missing ``else`` as identity, ``empty``, ``select(f)``,
  and the alternative operator ``a // b``;
- ``try``/``catch`` and the ``?`` suffix, ``error`` and ``error(msg)``; a handler boundary covers
  only the production of the body's outputs, so downstream errors pass through;
- ``reduce`` and ``foreach`` over generator sources, and ``EXPR as P1 ?// P2 | BODY``, both with
  destructuring patterns and ``?//``;
- ``label $name | BODY`` and ``break $name``, where each label entry is a new activation;
- ``def`` with lexically resolved functions, filter and ``$`` parameters, closures and recursion,
  and a jq-source prelude (:mod:`jqlang.prelude`) visible to every program;
- Python built-ins from :mod:`jqlang.inspection` and :mod:`jqlang.conversions`, which a jq
  definition of the same name and arity takes precedence over.

Any other node raises :class:`CompileError` at compile time, so the command line exits 3 before it
reads standard input. An undefined variable or function is a compile error as well.

Function bindings live in the same environment as variables. A function is keyed ``"name/arity"``
and a variable ``"name"``; the slash keeps the two namespaces apart. A ``$name`` parameter binds
both ``"name"`` and ``"name/0"``.
"""

from __future__ import annotations

import functools
import math
import os
from collections.abc import Callable, Iterable, Iterator, Mapping
from types import MappingProxyType
from typing import Any

from jqlang import arithmetic, assignment, conversions, formats, inspection, io_builtins, loops
from jqlang import ordering, paths
from jqlang import dates, regex, restructuring
from jqlang import math_builtins, sorting, string_builtins
from jqlang import syntax as s
from jqlang.errors import BreakSignal, CompileError, JqError
from jqlang.parser import parse
from jqlang.prelude import PRELUDE
from jqlang.values import Number, describe, dumps, type_name

Env = Mapping[str, Any]
Filter = Callable[[Any, Env], Iterator[Any]]
Matcher = Callable[[Any, Env], Iterator[Env]]
#: Names of the variables visible at a point in the program, known at compile time.
Scope = frozenset[str]

EMPTY_ENV: Env = MappingProxyType({})
#: Variables every program may name: ``$ENV`` and ``$JQ_BUILD_CONFIGURATION``, which is empty.
GLOBAL_SCOPE: Scope = frozenset({"ENV", "JQ_BUILD_CONFIGURATION"})

#: Built-ins written in Python, keyed ``name/arity``. Each is ``function(input, *arguments)``. A
#: jq definition of the same name and arity in scope takes precedence over these.
_NATIVE_BUILTINS: dict[str, Callable[..., Any]] = {
    **inspection.BUILTINS,
    **conversions.BUILTINS,
    **sorting.BUILTINS,
    **string_builtins.BUILTINS,
    **io_builtins.BUILTINS,
    **loops.NATIVE_BUILTINS,
    **paths.BUILTINS,
    **restructuring.BUILTINS,
    **dates.BUILTINS,
    **regex.BUILTINS,
    **math_builtins.BUILTINS,
}

#: Built-ins that need their argument filters rather than values, such as loops and input reads.
#: Each builder takes the compiled argument filters and returns the call's filter.
_FILTER_BUILTINS: dict[str, Callable[[tuple[Filter, ...]], Filter]] = {
    **loops.BUILTINS,
    **io_builtins.FILTERS,
}

#: Comparison operators by their jq spelling. Each takes ``(left, right)``.
_COMPARISONS: dict[str, Callable[[Any, Any], bool]] = {
    "==": ordering.equal,
    "!=": lambda left, right: not ordering.equal(left, right),
    "<": lambda left, right: ordering.compare(left, right) < 0,
    "<=": lambda left, right: ordering.compare(left, right) <= 0,
    ">": lambda left, right: ordering.compare(left, right) > 0,
    ">=": lambda left, right: ordering.compare(left, right) >= 0,
}


def extend_env(env: Env, name: str, value: Any) -> Env:
    """Return a new environment with ``name`` bound to ``value``; ``env`` is not changed."""
    bound = dict(env)
    bound[name] = value
    return MappingProxyType(bound)


def _truthy(value: Any) -> bool:
    """jq truthiness: only ``false`` and ``null`` are false."""
    return value is not None and value is not False


def _text(value: Any) -> str:
    """``tostring``: a string is unchanged, any other value becomes its compact JSON text."""
    return value if isinstance(value, str) else dumps(value, doubles=True)


def _identity(value: Any, env: Env) -> Iterator[Any]:
    yield value


class Program:
    """A compiled program. ``run`` evaluates it against one input value."""

    def __init__(self, root: Filter) -> None:
        self._root = root

    def run(self, value: Any, inputs: io_builtins.InputSource | None = None) -> Iterator[Any]:
        """Return an ordered iterator over the outputs for ``value``.

        ``inputs`` is the stdin stream that ``input`` and ``inputs`` read from. Outputs before a
        run-time failure are yielded first; the failure is then raised as
        :class:`jqlang.errors.JqError` from the iterator.
        """
        return self._root(value, _global_env(inputs))


def _global_env(inputs: io_builtins.InputSource | None) -> Env:
    """The environment every run starts with: ``$ENV``, ``$JQ_BUILD_CONFIGURATION`` and, when
    given, the input stream."""
    bound: dict[str, Any] = {"ENV": dict(os.environ), "JQ_BUILD_CONFIGURATION": ""}
    if inputs is not None:
        bound[io_builtins.INPUT_KEY] = inputs
    return MappingProxyType(bound)


def compile_program(source: str) -> Program:
    """Compile ``source``, or raise :class:`CompileError` if it is not valid or not yet supported.

    A program with no main expression, such as an empty program or one holding only definitions,
    is a compile error. Every name is resolved here, including names in branches that never run.
    """
    tree = parse(source)
    if tree.imports:
        raise CompileError("module imports are not supported yet")
    return Program(_compile(_graft(_prelude(), tree.body), GLOBAL_SCOPE))


@functools.lru_cache(maxsize=None)
def _prelude() -> s.Node:
    """The prelude as a chain of definitions ending in identity, parsed once."""
    return parse(PRELUDE + " .").body


def _graft(defs: s.Node, body: s.Node) -> s.Node:
    """Replace the identity at the end of the definition chain ``defs`` with ``body``."""
    if isinstance(defs, s.Def):
        return s.Def(defs.name, defs.params, defs.body, _graft(defs.rest, body))
    return body


def _compile(node: s.Node, scope: Scope) -> Filter:
    if isinstance(node, s.Identity):
        return _identity
    if isinstance(node, s.Literal):
        return _constant(node.value)
    if isinstance(node, s.Str):
        return _string(node, scope)
    if isinstance(node, s.Format):
        return _format(node)
    if isinstance(node, s.Variable):
        return _variable(node, scope)
    if isinstance(node, s.Location):
        return _location(node.line)
    if isinstance(node, s.Object) and not node.entries:
        return _empty_object
    if isinstance(node, s.Array) and node.body is None:
        return _empty_array
    if isinstance(node, s.Array):
        return _array(_compile(node.body, scope))
    if isinstance(node, s.Object):
        for entry in node.entries:
            _require_string_key(entry.key)
        return _object(
            tuple((_compile(e.key, scope), _compile(e.value, scope)) for e in node.entries)
        )
    if isinstance(node, s.Recurse):
        return _recurse
    if isinstance(node, s.Negate):
        if isinstance(node.operand, s.Literal) and isinstance(node.operand.value, Number):
            return _constant(-float(node.operand.value))
        return _negate(_compile(node.operand, scope))
    if isinstance(node, s.Binary):
        left = _compile(node.left, scope)
        right = _compile(node.right, scope)
        if node.op in arithmetic.BINARY:
            return _binary(arithmetic.BINARY[node.op], left, right)
        if node.op in _COMPARISONS:
            return _binary(_COMPARISONS[node.op], left, right)
        if node.op in ("and", "or"):
            return _logical(node.op == "and", left, right)
        if node.op == "//":
            return _alternative(left, right)
    if isinstance(node, s.If):
        return _if(
            _compile(node.cond, scope),
            _compile(node.then, scope),
            _compile(node.otherwise, scope) if node.otherwise is not None else None,
        )
    if isinstance(node, s.Call):
        return _call_node(node, scope)
    if isinstance(node, s.Try):
        return _try_node(node, scope)
    if isinstance(node, (s.Index, s.Slice, s.Iterate)):
        return _access(node, scope, optional=False)
    if isinstance(node, s.Def):
        return _def(node, scope)
    if isinstance(node, s.Reduce):
        return _reduce(node, scope)
    if isinstance(node, s.Foreach):
        return _foreach(node, scope)
    if isinstance(node, s.Bind):
        return _bind(node, scope)
    if isinstance(node, s.Pipe):
        return _pipe(_compile(node.left, scope), _compile(node.right, scope))
    if isinstance(node, s.Comma):
        return _comma(_compile(node.left, scope), _compile(node.right, scope))
    if isinstance(node, s.Label):
        return _label(node, scope)
    if isinstance(node, s.Break):
        return _break(node, scope)
    if isinstance(node, s.Assign):
        return _assign_node(node, scope)
    raise CompileError(f"{_describe(node)} is not implemented yet")


def _assign_node(node: s.Assign, scope: Scope) -> Filter:
    """An assignment. The left side is compiled in path-tracking mode; the right side, or the
    update, in value mode. See :mod:`jqlang.assignment` for the semantics of each operator."""
    lhs = _compile_path(node.left, scope)
    if node.op == "|=":
        return assignment.update(lhs, _compile(node.right, scope))
    rhs = _compile(node.right, scope)
    if node.op == "=":
        return assignment.assign(lhs, rhs)
    if node.op == "//=":
        return assignment.alternative_assignment(lhs, rhs)
    # ``+=``, ``-=``, ``*=``, ``/=`` and ``%=``: the operator is the spelling without ``=``.
    return assignment.compound(lhs, rhs, node.op[:-1])


_NOT_CONSTANT = object()


def _constant_value(node: s.Node) -> Any:
    """The value of a key expression that is constant at compile time, or :data:`_NOT_CONSTANT`.

    Constants are number, boolean and null literals, ``[]``, ``{}``, string literals without
    interpolation, negated numbers, and binary operations on constants that fold without error.
    """
    if isinstance(node, s.Literal):
        return node.value
    if isinstance(node, s.Array) and node.body is None:
        return []
    if isinstance(node, s.Object) and not node.entries:
        return {}
    if isinstance(node, s.Str) and all(isinstance(part, str) for part in node.parts):
        return "".join(node.parts)
    if isinstance(node, s.Negate) and isinstance(node.operand, s.Literal):
        if isinstance(node.operand.value, Number):
            return -float(node.operand.value)
        return _NOT_CONSTANT
    if isinstance(node, s.Binary) and node.op in arithmetic.BINARY:
        left = _constant_value(node.left)
        right = _constant_value(node.right)
        if left is _NOT_CONSTANT or right is _NOT_CONSTANT:
            return _NOT_CONSTANT
        try:
            return arithmetic.BINARY[node.op](left, right)
        except JqError:
            return _NOT_CONSTANT
    return _NOT_CONSTANT


def _require_string_key(key: s.Node) -> None:
    """A constant object key that is not a string is a compile error. A key that is only known at
    run time is checked when the object is built."""
    value = _constant_value(key)
    if value is not _NOT_CONSTANT and not isinstance(value, str):
        raise CompileError(f"Cannot use {describe(value)} as object key")


def _binary(
    combine: Callable[[Any, Any], Any], left: Filter, right: Filter
) -> Filter:
    """``left OP right``. ``right`` is the outer loop and ``left`` the inner loop, as in jq, so
    ``(1,2) + (10,20)`` yields 11, 12, 21, 22. Both operands see the same input."""

    def binary(value: Any, env: Env) -> Iterator[Any]:
        for right_value in right(value, env):
            for left_value in left(value, env):
                yield combine(left_value, right_value)

    return binary


def _logical(is_and: bool, left: Filter, right: Filter) -> Filter:
    """``and`` and ``or`` with short-circuit evaluation. The left operand is the outer loop.

    ``and``: a left output that is false or null yields false without running ``right``.
    ``or``: a left output that is truthy yields true without running ``right``.
    Otherwise every output of ``right`` yields its truth value.
    """

    def logical(value: Any, env: Env) -> Iterator[Any]:
        for left_value in left(value, env):
            truth = _truthy(left_value)
            if is_and and not truth:
                yield False
            elif not is_and and truth:
                yield True
            else:
                for right_value in right(value, env):
                    yield _truthy(right_value)

    return logical


def _not(value: Any, env: Env) -> Iterator[Any]:
    """``not``: the boolean negation of the input's truthiness."""
    yield not _truthy(value)


def _if(cond: Filter, then: Filter, otherwise: Filter | None) -> Filter:
    """``if cond then then else otherwise end``. ``cond`` runs once per output; each branch and
    each condition receives the original input. A missing ``else`` is identity. ``elif`` arrives
    as a nested ``if`` in the else position, so it needs no separate case."""

    def if_(value: Any, env: Env) -> Iterator[Any]:
        for truth in cond(value, env):
            if _truthy(truth):
                yield from then(value, env)
            elif otherwise is None:
                yield value
            else:
                yield from otherwise(value, env)

    return if_


def _empty(_value: Any, env: Env) -> Iterator[Any]:
    """``empty``: no outputs."""
    return
    yield  # pragma: no cover - makes this a generator


def _select(condition: Filter) -> Filter:
    """``select(f)``: the input once for each truthy output of ``f``, behaving as
    ``if f then . else empty end``."""

    def select(value: Any, env: Env) -> Iterator[Any]:
        for truth in condition(value, env):
            if _truthy(truth):
                yield value

    return select


def _alternative(left: Filter, right: Filter) -> Filter:
    """``left // right``. Yields each truthy output of ``left`` as it is produced. Only when
    ``left`` yields no truthy value does it yield every output of ``right``, falsy ones included.
    Errors from either side propagate; nothing is suppressed."""

    def alternative(value: Any, env: Env) -> Iterator[Any]:
        found = False
        for produced in left(value, env):
            if _truthy(produced):
                found = True
                yield produced
        if not found:
            yield from right(value, env)

    return alternative


def _negate(operand: Filter) -> Filter:
    """Unary minus applied to each output of ``operand``."""

    def negate(value: Any, env: Env) -> Iterator[Any]:
        for produced in operand(value, env):
            yield arithmetic.negate(produced)

    return negate


def _try_node(node: s.Try, scope: Scope) -> Filter:
    """``try body catch handler`` or ``body?``.

    A ``?`` on an access keeps the access rules: only the access operation's own error is
    suppressed, and errors raised while computing its target or key still propagate. Any other
    body uses :func:`_try`, with ``empty`` as the handler when there is no ``catch``.
    """
    if node.handler is None and _is_access(node.body):
        return _access(node.body, scope, optional=True)
    handler = _compile(node.handler, scope) if node.handler is not None else None
    return _try(_compile(node.body, scope), handler)


def _is_access(node: s.Node) -> bool:
    """True for an access operation, or a ``?`` applied to one, that ``_access`` can compile."""
    if isinstance(node, (s.Index, s.Slice, s.Iterate)):
        return True
    return isinstance(node, s.Try) and node.handler is None and _is_access(node.body)


def _access(node: s.Node, scope: Scope, optional: bool) -> Filter:
    """Compile an access node. ``optional`` is set by a ``?`` suffix on that operation."""
    if isinstance(node, s.Try):
        return _access(node.body, scope, optional=True)
    if isinstance(node, s.Index):
        return _index(_compile(node.target, scope), _compile(node.key, scope), optional)
    if isinstance(node, s.Slice):
        start = _compile(node.start, scope) if node.start is not None else _constant(None)
        end = _compile(node.end, scope) if node.end is not None else _constant(None)
        return _slice(_compile(node.target, scope), start, end, optional)
    if isinstance(node, s.Iterate):
        return _iterate(_compile(node.target, scope), optional)
    raise CompileError(f"{_describe(node)} is not implemented yet")


def _constant(value: Any) -> Filter:
    def literal(_input: Any, env: Env) -> Iterator[Any]:
        yield value

    return literal


def _empty_object(_input: Any, env: Env) -> Iterator[Any]:
    yield {}


def _empty_array(_input: Any, env: Env) -> Iterator[Any]:
    yield []


def _array(body: Filter) -> Filter:
    """``[body]``: one array holding every output of ``body`` in order.

    The array is built before it is yielded, so an error raised inside ``body`` propagates and no
    array is produced.
    """

    def array(value: Any, env: Env) -> Iterator[Any]:
        yield list(body(value, env))

    return array


def _object(entries: tuple[tuple[Filter, Filter], ...]) -> Filter:
    """``{k1: v1, k2: v2, ...}`` as the cartesian product of every key and value stream.

    The first entry varies slowest. Within an entry the key varies slower than the value. Each
    emitted object is a new dict, so no earlier output is changed by a later one. A later duplicate
    key replaces the earlier value. A key that is not a string raises :class:`JqError`.
    """

    def build(index: int, value: Any, env: Env, partial: dict[str, Any]) -> Iterator[Any]:
        if index == len(entries):
            yield dict(partial)
            return
        key_filter, value_filter = entries[index]
        for key in key_filter(value, env):
            if not isinstance(key, str):
                raise JqError(f"Cannot use {describe(key)} as object key")
            for item in value_filter(value, env):
                yield from build(index + 1, value, env, {**partial, key: item})

    def obj(value: Any, env: Env) -> Iterator[Any]:
        return build(0, value, env, {})

    return obj


def _recurse(value: Any, env: Env) -> Iterator[Any]:
    """``..``: the input, then every descendant, in pre-order, using an explicit stack."""
    stack: list[Any] = [value]
    while stack:
        current = stack.pop()
        yield current
        if isinstance(current, list):
            stack.extend(reversed(current))
        elif isinstance(current, dict):
            stack.extend(reversed(list(current.values())))


def _pipe(left: Filter, right: Filter) -> Filter:
    """``left | right``: ``right`` runs once for each output of ``left``, in order."""

    def pipe(value: Any, env: Env) -> Iterator[Any]:
        for produced in left(value, env):
            yield from right(produced, env)

    return pipe


def _comma(left: Filter, right: Filter) -> Filter:
    """``left, right``: every output of ``left``, then every output of ``right``, on one input."""

    def comma(value: Any, env: Env) -> Iterator[Any]:
        yield from left(value, env)
        yield from right(value, env)

    return comma


def _index(target: Filter, key: Filter, optional: bool) -> Filter:
    """``target[key]``. ``key`` is the outer loop and ``target`` the inner one, as in jq.

    Both are evaluated against the input of the whole expression. An error raised by the index
    operation itself is suppressed when ``optional``; errors from ``target`` or ``key`` are not.
    """

    def index(value: Any, env: Env) -> Iterator[Any]:
        for wanted in key(value, env):
            for base in target(value, env):
                try:
                    found = _lookup(base, wanted)
                except JqError:
                    if optional:
                        continue
                    raise
                yield found

    return index


def _slice(target: Filter, start: Filter, end: Filter, optional: bool) -> Filter:
    """``target[start:end]``. The bounds form the key object ``{"start", "end"}``, so ``start``
    is the outer loop and ``end`` the inner one. ``target`` is innermost, as in
    ``sources/parser.y``.
    """

    def slice_(value: Any, env: Env) -> Iterator[Any]:
        for low in start(value, env):
            for high in end(value, env):
                for base in target(value, env):
                    try:
                        found = _slice_of(base, low, high)
                    except JqError:
                        if optional:
                            continue
                        raise
                    yield found

    return slice_


def _slice_of(base: Any, low: Any, high: Any) -> Any:
    """Return ``base[low:high]`` with jq's rules for arrays, strings and null."""
    if base is None:
        return None
    kind = type_name(base)
    if kind not in ("array", "string"):
        raise JqError(f"Cannot index {kind} with object")
    for bound in (low, high):
        if bound is not None and type_name(bound) != "number":
            raise JqError("Start and end indices of an array slice must be numbers")
    size = len(base)
    begin = _resolve_bound(low, 0.0, size)
    finish = _resolve_bound(high, float(size), size)
    return base[math.floor(begin): math.ceil(finish)]


def _resolve_bound(bound: Any, default: float, size: int) -> float:
    """One slice bound clamped to ``0..size``. A missing, null or NaN bound is ``default``; a
    negative bound counts from the end. Rounding is left to the caller."""
    if bound is None or math.isnan(float(bound)):
        number = default
    else:
        number = float(bound)
        if number < 0:
            number += size
    return min(max(number, 0.0), float(size))


def _iterate(target: Filter, optional: bool) -> Filter:
    """``target[]``: each array element in order, or each object value in insertion order."""

    def iterate(value: Any, env: Env) -> Iterator[Any]:
        for base in target(value, env):
            if isinstance(base, list):
                yield from base
            elif isinstance(base, dict):
                yield from base.values()
            elif not optional:
                raise JqError(f"Cannot iterate over {describe(base)}")

    return iterate


def _lookup(base: Any, key: Any) -> Any:
    """Return ``base[key]`` with jq's rules, or raise :class:`JqError` when it is invalid."""
    if isinstance(key, str):
        if isinstance(base, dict):
            return base.get(key)
        if base is None:
            return None
    elif type_name(key) == "number":
        if isinstance(base, list):
            return _element(base, key)
        if base is None:
            return None
    elif isinstance(key, list) and isinstance(base, list):
        return _subarray_positions(base, key)
    elif _is_slice_key(key) and (base is None or isinstance(base, (list, str))):
        return _slice_of(base, key["start"], key["end"])
    raise JqError(f"Cannot index {type_name(base)} with {describe(key)}")


def _is_slice_key(key: Any) -> bool:
    """A ``{"start", "end"}`` object, which indexes an array or string as a slice does."""
    return isinstance(key, dict) and "start" in key and "end" in key


def _subarray_positions(items: list[Any], needle: list[Any]) -> list[int]:
    """Every start position where ``needle`` occurs as a contiguous run in ``items``. An empty
    needle has no positions."""
    if not needle:
        return []
    width = len(needle)
    return [
        start
        for start in range(len(items) - width + 1)
        if ordering.equal(items[start : start + width], needle)
    ]


def _element(items: list[Any], index: Any) -> Any:
    """Return ``items[index]``. A fraction truncates toward zero, a negative index counts from the
    end, and a NaN or out-of-range index yields null."""
    number = float(index)
    if math.isnan(number) or math.isinf(number):
        return None
    position = math.trunc(number)
    if position < 0:
        position += len(items)
    if 0 <= position < len(items):
        return items[position]
    return None


# --------------------------------------------------------------------------------------------
# Strings
# --------------------------------------------------------------------------------------------


def _string(node: s.Str, scope: Scope) -> Filter:
    """A string literal. Literal text is copied unchanged. Each interpolation is a full query whose
    every output is passed through the string's format, which is ``tostring`` when there is none."""
    interpolated = any(not isinstance(part, str) for part in node.parts)
    parts: list[Any] = [
        part if isinstance(part, str) else _compile(part, scope) for part in node.parts
    ]
    if not interpolated:
        return _constant("".join(parts))
    apply = formats.format_value(node.format or "text")

    def string(value: Any, env: Env) -> Iterator[Any]:
        return _interpolate(parts, len(parts) - 1, "", value, env, apply)

    return string


def _interpolate(
    parts: list[Any],
    index: int,
    suffix: str,
    value: Any,
    env: Env,
    apply: Callable[[Any], str],
) -> Iterator[str]:
    """Yield ``parts[0..index]`` followed by ``suffix``. The rightmost part is the outer loop, so
    ``"\\(1,2)-\\(3,4)"`` yields ``1-3``, ``2-3``, ``1-4``, ``2-4``. An interpolation with no
    output makes the whole string yield nothing. ``apply`` formats each interpolated output."""
    if index < 0:
        yield suffix
        return
    part = parts[index]
    if isinstance(part, str):
        yield from _interpolate(parts, index - 1, part + suffix, value, env, apply)
        return
    for produced in part(value, env):
        yield from _interpolate(parts, index - 1, apply(produced) + suffix, value, env, apply)


def _format(node: s.Format) -> Filter:
    """A bare format filter ``@name``, applied to the input. An unknown name raises at run time."""
    apply = formats.format_value(node.name)

    def format_(value: Any, env: Env) -> Iterator[Any]:
        yield apply(value)

    return format_


# --------------------------------------------------------------------------------------------
# Variables, bindings and destructuring
# --------------------------------------------------------------------------------------------


def _variable(node: s.Variable, scope: Scope) -> Filter:
    if node.name not in scope:
        raise CompileError(f"${node.name} is not defined")
    name = node.name

    def variable(_value: Any, env: Env) -> Iterator[Any]:
        yield env[name]

    return variable


def _location(line: int) -> Filter:
    """``$__loc__``: the file is always ``<top-level>``; the line is where the variable occurs."""

    def location(_value: Any, env: Env) -> Iterator[Any]:
        yield {"file": "<top-level>", "line": line}

    return location


def _bind(node: s.Bind, scope: Scope) -> Filter:
    """``source as PATTERN | body``: ``body`` runs once for each output of ``source`` and each way
    the pattern matches it, always against the original input.

    With ``?//`` alternatives, each output of ``source`` is bound by :func:`_each_binding`. An
    alternative whose match or body raises hands over to the next one, and the last one's errors
    propagate. Errors from ``source`` itself are not intercepted."""
    source = _compile(node.source, scope)
    alternatives, names, inner = _compile_alternatives(node.patterns, scope)
    body = _compile(node.body, inner)

    def bind(value: Any, env: Env) -> Iterator[Any]:
        for produced in source(value, env):
            yield from _each_binding(
                alternatives,
                names,
                produced,
                env,
                lambda bound: body(value, bound),
            )

    return bind


def _compile_pattern(pattern: s.Pattern, scope: Scope) -> tuple[Matcher, Scope]:
    """Compile a destructuring pattern. Return its matcher and the scope its variables add."""
    if isinstance(pattern, s.PVariable):
        name = pattern.name

        def bind_variable(value: Any, env: Env) -> Iterator[Env]:
            yield extend_env(env, name, value)

        return bind_variable, scope | {name}

    if isinstance(pattern, s.PArray):
        items: list[Matcher] = []
        inner = scope
        for item in pattern.items:
            matcher, inner = _compile_pattern(item, inner)
            items.append(matcher)

        def match_array(value: Any, env: Env) -> Iterator[Env]:
            return _match_items(items, 0, value, env)

        return match_array, inner

    if isinstance(pattern, s.PObject):
        entries: list[tuple[Filter, str | None, Matcher | None]] = []
        inner = scope
        for entry in pattern.entries:
            _require_string_key(entry.key)
            # The key sees the variables bound before this entry, not its own variable.
            key = _compile(entry.key, inner)
            name = entry.variable
            if name is not None:
                inner = inner | {name}
            sub: Matcher | None = None
            if entry.pattern is not None:
                sub, inner = _compile_pattern(entry.pattern, inner)
            entries.append((key, name, sub))

        def match_object(value: Any, env: Env) -> Iterator[Env]:
            return _match_entries(entries, 0, value, env)

        return match_object, inner

    raise CompileError(f"{type(pattern).__name__} pattern is not implemented yet")


def _match_items(items: list[Matcher], index: int, container: Any, env: Env) -> Iterator[Env]:
    """Match ``items[index:]`` against the elements of ``container``, in order. A missing element
    is null. A container of the wrong type raises, as indexing it would."""
    if index == len(items):
        yield env
        return
    element = _lookup(container, float(index))
    for bound in items[index](element, env):
        yield from _match_items(items, index + 1, container, bound)


def _match_entries(
    entries: list[tuple[Filter, str | None, Matcher | None]],
    index: int,
    container: Any,
    env: Env,
) -> Iterator[Env]:
    """Match ``entries[index:]`` against the fields of ``container``. Each key is evaluated against
    the container being destructured, and a multi-output key backtracks over each key in turn."""
    if index == len(entries):
        yield env
        return
    key_filter, name, sub = entries[index]
    for key in key_filter(container, env):
        element = _lookup(container, key)
        bound = extend_env(env, name, element) if name is not None else env
        if sub is None:
            yield from _match_entries(entries, index + 1, container, bound)
        else:
            for sub_env in sub(element, bound):
                yield from _match_entries(entries, index + 1, container, sub_env)


# --------------------------------------------------------------------------------------------
# Errors: try, catch, error
# --------------------------------------------------------------------------------------------


def _try(body: Filter, handler: Filter | None) -> Filter:
    """``try body catch handler``. The handler boundary covers only the production of ``body``'s
    outputs. Each output is yielded outside the guarded ``next`` call, so an error raised by the
    consumer, downstream of a yielded value, is never caught here. The guard is re-established on
    every resumption. When ``body`` raises, it is abandoned and ``handler`` runs on the error value.
    Errors raised by the handler propagate outward. Only :class:`JqError` is caught."""

    def try_(value: Any, env: Env) -> Iterator[Any]:
        outputs = body(value, env)
        while True:
            caught: JqError | None = None
            try:
                produced = next(outputs)
            except StopIteration:
                return
            except JqError as exc:
                caught = exc
            if caught is not None:
                if handler is not None:
                    yield from handler(caught.value, env)
                return
            yield produced

    return try_


def _raise_input(value: Any, env: Env) -> Iterator[Any]:
    """``error``: raise the input as the error value."""
    raise JqError(value)
    return
    yield  # pragma: no cover - makes this a generator


def _raise_message(message: Filter) -> Filter:
    """``error(msg)``: raise each output of ``msg``, which is the same as ``msg | error``. The first
    output raises, so a ``msg`` with no output raises nothing."""

    def raise_message(value: Any, env: Env) -> Iterator[Any]:
        for produced in message(value, env):
            raise JqError(produced)
        return
        yield  # pragma: no cover - makes this a generator

    return raise_message


# --------------------------------------------------------------------------------------------
# Functions and closures
# --------------------------------------------------------------------------------------------


class _Lazy:
    """A compiled piece built on first use. Every node it covers has already been compiled in
    value mode, so building it cannot raise a new :class:`CompileError`."""

    __slots__ = ("_thunk", "_value")

    def __init__(self, thunk: Callable[[], Any]) -> None:
        self._thunk = thunk
        self._value: Any = None

    def get(self) -> Any:
        if self._value is None:
            self._value = self._thunk()
        return self._value


class _Function:
    """A user-defined function. ``env`` is the environment it closes over, which includes the
    function itself so that it can recurse. It is set once, straight after the definition is
    bound. ``path_body`` is the body compiled in path-tracking mode, built on first use."""

    __slots__ = ("params", "body", "path_body", "env")

    def __init__(self, params: tuple[s.Param, ...], body: Filter, path_body: _Lazy) -> None:
        self.params = params
        self.body = body
        self.path_body = path_body
        self.env: Env = EMPTY_ENV


class _Arg:
    """A call argument. The value filter is compiled at once; the path-mode filter on first use."""

    __slots__ = ("value", "_node", "_scope", "_path")

    def __init__(self, node: s.Node, scope: Scope) -> None:
        self.value: Filter = _compile(node, scope)
        self._node = node
        self._scope = scope
        self._path: PathFilter | None = None

    def path(self) -> PathFilter:
        if self._path is None:
            self._path = _compile_path(self._node, self._scope)
        return self._path


class _ArgClosure:
    """A filter argument: the argument expression with the caller's environment."""

    __slots__ = ("arg", "env")

    def __init__(self, arg: _Arg, env: Env) -> None:
        self.arg = arg
        self.env = env


def _def_parts(node: s.Def, scope: Scope) -> tuple[str, Scope, tuple[s.Param, ...], Filter, _Lazy]:
    """Compile what a definition needs in both modes: its key, the scope of ``rest``, its
    parameters, the value body, and a lazily built path-mode body."""
    key = f"{node.name}/{len(node.params)}"
    defined = scope | {key}
    body_scope = defined
    for param in node.params:
        body_scope = body_scope | {f"{param.name}/0"}
        if param.binding:
            body_scope = body_scope | {param.name}
    body = _compile(node.body, body_scope)
    path_body = _Lazy(lambda: _compile_path(node.body, body_scope))
    return key, defined, tuple(node.params), body, path_body


def _def(node: s.Def, scope: Scope) -> Filter:
    """``def name(params): body; rest``. ``rest`` sees the definition; ``body`` sees it, its own
    parameters and every earlier definition, but no later one."""
    key, defined, params, body, path_body = _def_parts(node, scope)
    rest = _compile(node.rest, defined)

    def define(value: Any, env: Env) -> Iterator[Any]:
        function = _Function(params, body, path_body)
        function.env = extend_env(env, key, function)
        return rest(value, function.env)

    return define


def _call_node(node: s.Call, scope: Scope) -> Filter:
    """A call. A name defined in scope, user or prelude, takes precedence over a built-in."""
    arity = len(node.args)
    key = f"{node.name}/{arity}"
    if key in scope:
        return _user_call(key, tuple(_Arg(arg, scope) for arg in node.args))
    if key == "path/1":
        return _path_builtin(_compile_path(node.args[0], scope))
    if node.name == "not" and arity == 0:
        return _not
    if node.name == "empty" and arity == 0:
        return _empty
    if node.name == "select" and arity == 1:
        return _select(_compile(node.args[0], scope))
    if node.name == "error" and arity == 0:
        return _raise_input
    if node.name == "error" and arity == 1:
        return _raise_message(_compile(node.args[0], scope))
    if key == "builtins/0":
        return _builtins
    if key in _FILTER_BUILTINS:
        return _FILTER_BUILTINS[key](tuple(_compile(arg, scope) for arg in node.args))
    if key in _NATIVE_BUILTINS:
        return _native(_NATIVE_BUILTINS[key], tuple(_compile(arg, scope) for arg in node.args))
    raise CompileError(f"{key} is not defined")


#: Public built-ins that the compiler special-cases in ``_call_node`` rather than registering.
_SPECIAL_BUILTINS: tuple[str, ...] = (
    "builtins/0",
    "empty/0",
    "error/0",
    "error/1",
    "not/0",
    "path/1",
    "select/1",
)


@functools.lru_cache(maxsize=None)
def _builtin_names() -> tuple[str, ...]:
    """Every public built-in as ``name/arity``, sorted, each listed once.

    Drawn from the native registries, the compiler's special cases and the prelude definitions.
    Names starting with ``_`` and ``@`` formats are internal and omitted.
    """
    names: set[str] = set(_SPECIAL_BUILTINS)
    names.update(_NATIVE_BUILTINS)
    names.update(_FILTER_BUILTINS)
    node = _prelude()
    while isinstance(node, s.Def):
        names.add(f"{node.name}/{len(node.params)}")
        node = node.rest
    return tuple(sorted(name for name in names if not name.startswith(("_", "@"))))


def _builtins(_value: Any, _env: Env) -> Iterator[Any]:
    """``builtins``: one array of every public built-in as ``name/arity`` strings."""
    yield list(_builtin_names())


def _native(function: Callable[..., Any], args: tuple[Filter, ...]) -> Filter:
    """Call a Python built-in. Each argument's outputs form a product, with the first argument as
    the outer loop; every argument sees the input of the call."""

    def native(value: Any, env: Env) -> Iterator[Any]:
        return _native_call(function, args, 0, value, env, ())

    return native


def _native_call(
    function: Callable[..., Any],
    args: tuple[Filter, ...],
    index: int,
    value: Any,
    env: Env,
    chosen: tuple[Any, ...],
) -> Iterator[Any]:
    """Yield ``function(value, *chosen, ...)`` for every combination of argument outputs."""
    if index == len(args):
        yield function(value, *chosen)
        return
    for argument in args[index](value, env):
        yield from _native_call(function, args, index + 1, value, env, chosen + (argument,))


# --------------------------------------------------------------------------------------------
# Labels and break
# --------------------------------------------------------------------------------------------


def _label_key(name: str) -> str:
    """The environment key of a label. The asterisk keeps it apart from variables and from the
    ``name/arity`` keys of functions."""
    return f"*label:{name}"


def _label(node: s.Label, scope: Scope) -> Filter:
    """``label $name | body``. Each entry is a new activation, identified by a fresh token that only
    a ``break`` lexically inside this label receives. A break for this activation ends the label
    with no further output, and any break for an outer activation passes through."""
    key = _label_key(node.name)
    body = _compile(node.body, scope | {key})

    def label(value: Any, env: Env) -> Iterator[Any]:
        token = object()
        inner = extend_env(env, key, token)
        try:
            yield from body(value, inner)
        except BreakSignal as signal:
            if signal.label is not token:
                raise

    return label


def _break(node: s.Break, scope: Scope) -> Filter:
    """``break $name``: unwind to the activation of the named label visible where it is written."""
    key = _label_key(node.label)
    if key not in scope:
        raise CompileError(f"$*label-{node.label} is not defined")

    def break_(_value: Any, env: Env) -> Iterator[Any]:
        raise BreakSignal(env[key])
        yield  # pragma: no cover - makes this a generator

    return break_


def _user_call(key: str, args: tuple[_Arg, ...]) -> Filter:
    """Call the function bound to ``key`` in the environment. A filter parameter of arity zero is
    a closure, not a function, and runs its argument against the input at the point of use."""

    def call(value: Any, env: Env) -> Iterator[Any]:
        target = env[key]
        if isinstance(target, _ArgClosure):
            return target.arg.value(value, target.env)
        return _bind_arguments(target, value, env, args, 0, target.env)

    return call


def _bind_arguments(
    function: _Function,
    value: Any,
    caller_env: Env,
    args: tuple[_Arg, ...],
    index: int,
    env: Env,
) -> Iterator[Any]:
    """Bind parameters ``index`` onward, then run the body. A filter parameter is a closure over
    the caller. A ``$`` parameter also binds each output of its argument, with the first parameter
    as the outer loop. Each argument runs against the caller's input, which is ``value``."""
    if index == len(args):
        yield from function.body(value, env)
        return
    param = function.params[index]
    bound = extend_env(env, f"{param.name}/0", _ArgClosure(args[index], caller_env))
    if not param.binding:
        yield from _bind_arguments(function, value, caller_env, args, index + 1, bound)
        return
    for produced in args[index].value(value, caller_env):
        inner = extend_env(bound, param.name, produced)
        yield from _bind_arguments(function, value, caller_env, args, index + 1, inner)


# --------------------------------------------------------------------------------------------
# Folds: reduce and foreach
# --------------------------------------------------------------------------------------------


def _reduce(node: s.Reduce, scope: Scope) -> Filter:
    """``reduce SOURCE as PATTERNS (INIT; UPDATE)``. Each output of ``INIT`` starts an independent
    fold. Each source item runs ``UPDATE`` with the state as ``.``, and the state becomes the last
    output, or null when there is none. The state is emitted once the source is exhausted."""
    source = _compile(node.source, scope)
    init = _compile(node.init, scope)
    alternatives, names, inner = _compile_alternatives(node.patterns, scope)
    update = _compile(node.update, inner)

    def reduce_(value: Any, env: Env) -> Iterator[Any]:
        for start in init(value, env):
            box = [start]
            for produced in source(value, env):
                for _ in _each_binding(
                    alternatives,
                    names,
                    produced,
                    env,
                    lambda bound: _reduce_step(update, box, bound),
                ):
                    pass
            yield box[0]

    return reduce_


def _reduce_step(update: Filter, box: list[Any], bound: Env) -> Iterable[Any]:
    """Fold one bound item into the state held in ``box``. Produces nothing."""
    last = None
    for produced in update(box[0], bound):
        last = produced
    box[0] = last
    return ()


def _foreach(node: s.Foreach, scope: Scope) -> Filter:
    """``foreach SOURCE as PATTERNS (INIT; UPDATE; EXTRACT)``. Each output of ``INIT`` starts an
    independent fold. Every ``UPDATE`` output becomes the state and yields each ``EXTRACT`` output,
    with the item variables still bound. An omitted ``EXTRACT`` is identity."""
    source = _compile(node.source, scope)
    init = _compile(node.init, scope)
    alternatives, names, inner = _compile_alternatives(node.patterns, scope)
    update = _compile(node.update, inner)
    extract = _compile(node.extract, inner) if node.extract is not None else None

    def foreach_(value: Any, env: Env) -> Iterator[Any]:
        for start in init(value, env):
            box = [start]
            for produced in source(value, env):
                yield from _each_binding(
                    alternatives,
                    names,
                    produced,
                    env,
                    lambda bound: _foreach_step(update, extract, box, bound),
                )

    return foreach_


def _foreach_step(
    update: Filter, extract: Filter | None, box: list[Any], bound: Env
) -> Iterator[Any]:
    """Run ``UPDATE`` on the state before this item, and emit ``EXTRACT`` for each output."""
    start = box[0]
    for produced in update(start, bound):
        box[0] = produced
        if extract is None:
            yield produced
        else:
            yield from extract(produced, bound)


# --------------------------------------------------------------------------------------------
# Destructuring alternatives shared by the folds
# --------------------------------------------------------------------------------------------


def _compile_alternatives(
    patterns: tuple[s.Pattern, ...], scope: Scope
) -> tuple[tuple[Matcher, ...], tuple[str, ...], Scope]:
    """Compile each ``?//`` alternative. Return the matchers, every variable any alternative binds,
    and the scope of the body."""
    names: set[str] = set()
    for pattern in patterns:
        names |= _pattern_names(pattern)
    matchers = tuple(_compile_pattern(pattern, scope)[0] for pattern in patterns)
    return matchers, tuple(sorted(names)), scope | names


def _pattern_names(pattern: s.Pattern) -> set[str]:
    """Every variable a destructuring pattern binds."""
    if isinstance(pattern, s.PVariable):
        return {pattern.name}
    names: set[str] = set()
    if isinstance(pattern, s.PArray):
        for item in pattern.items:
            names |= _pattern_names(item)
        return names
    for entry in pattern.entries:
        if entry.variable is not None:
            names.add(entry.variable)
        if entry.pattern is not None:
            names |= _pattern_names(entry.pattern)
    return names


def _each_binding(
    alternatives: tuple[Matcher, ...],
    names: tuple[str, ...],
    produced: Any,
    env: Env,
    run: Callable[[Env], Iterable[Any]],
) -> Iterator[Any]:
    """Run ``run`` on every binding of ``produced``. With one pattern, the pattern is used as it
    is. With several, the first alternative is tried. If it raises, the next alternative is tried
    with every variable of every alternative bound, unbound ones as null. The last alternative's
    errors propagate."""
    if len(alternatives) == 1:
        for bound in alternatives[0](produced, env):
            yield from run(bound)
        return
    base = env
    for name in names:
        base = extend_env(base, name, None)
    yield from _try_alternatives(alternatives, 0, produced, base, run)


def _try_alternatives(
    alternatives: tuple[Matcher, ...],
    index: int,
    produced: Any,
    base: Env,
    run: Callable[[Env], Iterable[Any]],
) -> Iterator[Any]:
    """Attempt alternative ``index``. Its outputs are yielded as they are produced. A raised
    :class:`JqError` moves on to the next alternative, and the guard is re-established on every
    resumption, as in :func:`_try`."""
    matcher = alternatives[index]
    if index == len(alternatives) - 1:
        for bound in matcher(produced, base):
            yield from run(bound)
        return
    outputs = _matched_outputs(matcher, produced, base, run)
    while True:
        failed = False
        try:
            output = next(outputs)
        except StopIteration:
            return
        except JqError:
            failed = True
        if failed:
            yield from _try_alternatives(alternatives, index + 1, produced, base, run)
            return
        yield output


def _matched_outputs(
    matcher: Matcher, produced: Any, base: Env, run: Callable[[Env], Iterable[Any]]
) -> Iterator[Any]:
    for bound in matcher(produced, base):
        yield from run(bound)


def _describe(node: s.Node) -> str:
    return f"{type(node).__name__} expression"


# --------------------------------------------------------------------------------------------
# Path-tracking mode
# --------------------------------------------------------------------------------------------
#
# A path expression runs in a second mode in which every value travels with its path, as the pair
# ``(value, path)``. ``path`` is a tuple of keys from the root of the input, or ``None`` when the
# value is not derived from the input by a path. The mode mirrors the value mode node for node.
# Nodes that are not path operations fall back to the value filter: each of its outputs keeps the
# input's path only when it is the identical value found at that path. Variables bound by a fold
# over a path-tracked source remember the path of their item, so ``limit`` and similar builtins
# work as path expressions.

PathPair = tuple[Any, tuple | None]
PathFilter = Callable[[Any, tuple | None, Env], Iterator[PathPair]]

#: Environment prefix under which a variable bound by a path-tracked fold keeps ``(item, path)``.
_PATH_PREFIX = "*path:"
_END = object()


def _compile_path(node: s.Node, scope: Scope) -> PathFilter:
    """Compile ``node`` in path-tracking mode. Only a node that the value compile accepts reaches
    here, so the path compile raises no new :class:`CompileError`."""
    if isinstance(node, s.Identity):
        return _p_identity
    if isinstance(node, s.Recurse):
        return _p_recurse
    if isinstance(node, (s.Index, s.Slice, s.Iterate)):
        return _access_p(node, scope, optional=False)
    if isinstance(node, s.Try):
        if node.handler is None and _is_access(node.body):
            return _access_p(node.body, scope, optional=True)
        handler = _compile_path(node.handler, scope) if node.handler is not None else None
        return _try_p(_compile_path(node.body, scope), handler)
    if isinstance(node, s.Pipe):
        return _pipe_p(_compile_path(node.left, scope), _compile_path(node.right, scope))
    if isinstance(node, s.Comma):
        return _comma_p(_compile_path(node.left, scope), _compile_path(node.right, scope))
    if isinstance(node, s.If):
        return _if_p(
            _compile(node.cond, scope),
            _compile_path(node.then, scope),
            _compile_path(node.otherwise, scope) if node.otherwise is not None else None,
        )
    if isinstance(node, s.Binary) and node.op == "//":
        return _alternative_p(_compile_path(node.left, scope), _compile_path(node.right, scope))
    if isinstance(node, s.Call):
        return _call_p(node, scope)
    if isinstance(node, s.Def):
        return _def_p(node, scope)
    if isinstance(node, s.Bind):
        return _bind_p(node, scope)
    if isinstance(node, s.Reduce):
        return _reduce_p(node, scope)
    if isinstance(node, s.Foreach):
        return _foreach_p(node, scope)
    if isinstance(node, s.Label):
        return _label_p(node, scope)
    if isinstance(node, s.Variable):
        return _variable_p(node, scope)
    return _fallback_p(_compile(node, scope))


def _same(produced: Any, value: Any) -> bool:
    """True when ``produced`` is the identical value ``value``. Numbers are never identical here,
    because equal numbers need not be the same object; null and booleans are identical by kind."""
    if isinstance(produced, (int, float)) and not isinstance(produced, bool):
        return False
    return produced is value


def _fallback_p(value_filter: Filter) -> PathFilter:
    """A non-path expression. Its outputs keep the input path only if they are the input itself."""

    def fallback(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for produced in value_filter(value, env):
            keeps = path is not None and _same(produced, value)
            yield produced, path if keeps else None

    return fallback


def _p_identity(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
    yield value, path


def _children_p(value: Any, path: tuple | None) -> Iterator[PathPair]:
    """The direct children of a container with their paths, or nothing for a scalar."""
    if isinstance(value, list):
        for index, item in enumerate(value):
            yield item, _extend(path, index)
    elif isinstance(value, dict):
        for key, item in value.items():
            yield item, _extend(path, key)


def _extend(path: tuple | None, key: Any) -> tuple | None:
    return None if path is None else path + (key,)


def _walk_p(
    value: Any,
    path: tuple | None,
    step: Callable[[Any, tuple | None], Iterator[PathPair]],
) -> Iterator[PathPair]:
    """Pre-order walk of ``r = ., (step | r)``, with an explicit stack of live generators. Each
    node is yielded, then its step outputs are walked in order, as ``recurse`` defines them."""
    stack: list[Iterator[PathPair]] = [iter(((value, path),))]
    while stack:
        pair = next(stack[-1], _END)
        if pair is _END:
            stack.pop()
            continue
        yield pair
        stack.append(step(pair[0], pair[1]))


def _p_recurse(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
    """``..``, which is ``recurse(.[]?)``."""
    return _walk_p(value, path, _children_p)


def _filtered_pairs(pairs: Iterator[PathPair], cond: Filter, env: Env) -> Iterator[PathPair]:
    """Each pair whose value passes ``cond``, as ``select(cond)`` does for each output."""
    for produced, produced_path in pairs:
        for truth in cond(produced, env):
            if _truthy(truth):
                yield produced, produced_path


def _recurse_call_p(node: s.Call, scope: Scope) -> PathFilter | None:
    """``recurse/0``, ``recurse/1`` and ``recurse/2`` as path operations, or ``None``."""
    if node.name != "recurse" or len(node.args) > 2:
        return None
    if not node.args:
        return _p_recurse
    step = _compile_path(node.args[0], scope)
    if len(node.args) == 1:

        def recurse_one(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
            return _walk_p(value, path, lambda v, p: step(v, p, env))

        return recurse_one
    cond = _compile(node.args[1], scope)

    def recurse_two(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        return _walk_p(
            value, path, lambda v, p: _filtered_pairs(step(v, p, env), cond, env)
        )

    return recurse_two


def _access_p(node: s.Node, scope: Scope, optional: bool) -> PathFilter:
    """Index, slice and iteration in path mode. The target is a path expression; keys and bounds
    are ordinary queries over the input. ``optional`` is set by a ``?`` on the operation."""
    if isinstance(node, s.Try):
        return _access_p(node.body, scope, optional=True)
    if isinstance(node, s.Index):
        return _index_p(_compile_path(node.target, scope), _compile(node.key, scope), optional)
    if isinstance(node, s.Slice):
        start = _compile(node.start, scope) if node.start is not None else _constant(None)
        end = _compile(node.end, scope) if node.end is not None else _constant(None)
        return _slice_p(_compile_path(node.target, scope), start, end, optional)
    if isinstance(node, s.Iterate):
        return _iterate_p(_compile_path(node.target, scope), optional)
    raise CompileError(f"{_describe(node)} is not implemented yet")


def _step_p(base: Any, base_path: tuple | None, key: Any) -> PathPair:
    """Access ``base[key]`` and extend the path by ``key``. A base that is not derived from the
    input is an invalid path expression."""
    if base_path is None:
        raise JqError(
            "Invalid path expression near attempt to access element "
            f"{paths.truncated(key)} of {paths.truncated(base)}"
        )
    return _lookup(base, key), base_path + (key,)


def _index_p(target: PathFilter, key: Filter, optional: bool) -> PathFilter:
    def index(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for wanted in key(value, env):
            for base, base_path in target(value, path, env):
                try:
                    found = _step_p(base, base_path, wanted)
                except JqError:
                    if optional:
                        continue
                    raise
                yield found

    return index


def _slice_p(target: PathFilter, start: Filter, end: Filter, optional: bool) -> PathFilter:
    def slice_(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for low in start(value, env):
            for high in end(value, env):
                for base, base_path in target(value, path, env):
                    try:
                        found = _step_p(base, base_path, {"start": low, "end": high})
                    except JqError:
                        if optional:
                            continue
                        raise
                    yield found

    return slice_


def _iterate_p(target: PathFilter, optional: bool) -> PathFilter:
    def iterate(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for base, base_path in target(value, path, env):
            try:
                children = _iteration_children(base, base_path)
            except JqError:
                if optional:
                    continue
                raise
            for key, item in children:
                yield item, _extend(base_path, key)

    return iterate


def _iteration_children(base: Any, base_path: tuple | None) -> Iterator[tuple[Any, Any]]:
    """``(key, item)`` for each element of ``base``, or an error for an invalid or non-iterable one."""
    if base_path is None:
        raise JqError(f"Invalid path expression near attempt to iterate through {paths.truncated(base)}")
    if isinstance(base, list):
        return enumerate(base)
    if isinstance(base, dict):
        return iter(base.items())
    raise JqError(f"Cannot iterate over {describe(base)}")


def _pipe_p(left: PathFilter, right: PathFilter) -> PathFilter:
    def pipe(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for produced, produced_path in left(value, path, env):
            yield from right(produced, produced_path, env)

    return pipe


def _comma_p(left: PathFilter, right: PathFilter) -> PathFilter:
    def comma(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        yield from left(value, path, env)
        yield from right(value, path, env)

    return comma


def _if_p(cond: Filter, then: PathFilter, otherwise: PathFilter | None) -> PathFilter:
    def if_(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for truth in cond(value, env):
            if _truthy(truth):
                yield from then(value, path, env)
            elif otherwise is None:
                yield value, path
            else:
                yield from otherwise(value, path, env)

    return if_


def _alternative_p(left: PathFilter, right: PathFilter) -> PathFilter:
    def alternative(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        found = False
        for produced, produced_path in left(value, path, env):
            if _truthy(produced):
                found = True
                yield produced, produced_path
        if not found:
            yield from right(value, path, env)

    return alternative


def _try_p(body: PathFilter, handler: PathFilter | None) -> PathFilter:
    """``try``, with the same boundary as :func:`_try`. A handler runs on the error value, which is
    not derived from the input, so its path starts as ``None``."""

    def try_(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        outputs = body(value, path, env)
        while True:
            try:
                produced = next(outputs)
            except StopIteration:
                return
            except JqError as exc:
                if handler is not None:
                    yield from handler(exc.value, None, env)
                return
            yield produced

    return try_


def _label_p(node: s.Label, scope: Scope) -> PathFilter:
    key = _label_key(node.name)
    body = _compile_path(node.body, scope | {key})

    def label(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        token = object()
        inner = extend_env(env, key, token)
        try:
            yield from body(value, path, inner)
        except BreakSignal as signal:
            if signal.label is not token:
                raise

    return label


def _call_p(node: s.Call, scope: Scope) -> PathFilter:
    """A call in path mode: a user function, the path builtins, or a value builtin as fallback."""
    arity = len(node.args)
    key = f"{node.name}/{arity}"
    if key in scope:
        return _user_call_p(key, tuple(_Arg(arg, scope) for arg in node.args))
    recursion = _recurse_call_p(node, scope)
    if recursion is not None:
        return recursion
    if key == "select/1":
        return _select_p(_compile(node.args[0], scope))
    if key == "getpath/1":
        return _getpath_p(_Arg(node.args[0], scope))
    return _fallback_p(_compile(node, scope))


def _select_p(condition: Filter) -> PathFilter:
    def select(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for truth in condition(value, env):
            if _truthy(truth):
                yield value, path

    return select


def _getpath_p(arg: _Arg) -> PathFilter:
    """``getpath(p)`` extends the current path by ``p``. The value is read as ``getpath`` reads it."""

    def getpath_(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for wanted in arg.value(value, env):
            found = paths.getpath(value, wanted)
            yield found, None if path is None else path + tuple(wanted)

    return getpath_


def _user_call_p(key: str, args: tuple[_Arg, ...]) -> PathFilter:
    def call(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        target = env[key]
        if isinstance(target, _ArgClosure):
            return target.arg.path()(value, path, target.env)
        return _bind_arguments_p(target, value, path, env, args, 0, target.env)

    return call


def _bind_arguments_p(
    function: _Function,
    value: Any,
    path: tuple | None,
    caller_env: Env,
    args: tuple[_Arg, ...],
    index: int,
    env: Env,
) -> Iterator[PathPair]:
    """Path-mode counterpart of :func:`_bind_arguments`: the same binding, then the path body."""
    if index == len(args):
        yield from function.path_body.get()(value, path, env)
        return
    param = function.params[index]
    bound = extend_env(env, f"{param.name}/0", _ArgClosure(args[index], caller_env))
    if not param.binding:
        yield from _bind_arguments_p(function, value, path, caller_env, args, index + 1, bound)
        return
    for produced in args[index].value(value, caller_env):
        inner = extend_env(bound, param.name, produced)
        yield from _bind_arguments_p(function, value, path, caller_env, args, index + 1, inner)


def _def_p(node: s.Def, scope: Scope) -> PathFilter:
    key, defined, params, body, path_body = _def_parts(node, scope)
    rest = _compile_path(node.rest, defined)

    def define(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        function = _Function(params, body, path_body)
        function.env = extend_env(env, key, function)
        return rest(value, path, function.env)

    return define


def _bind_p(node: s.Bind, scope: Scope) -> PathFilter:
    """``source as PATTERNS | body``. The source is an ordinary query; the body is a path
    expression run on the original input."""
    source = _compile(node.source, scope)
    alternatives, names, inner = _compile_alternatives(node.patterns, scope)
    body = _compile_path(node.body, inner)

    def bind(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for produced in source(value, env):
            yield from _each_binding(
                alternatives, names, produced, env, lambda bound: body(value, path, bound)
            )

    return bind


def _tracked_name(patterns: tuple[s.Pattern, ...]) -> str | None:
    """The variable a fold binds with a plain ``$name`` pattern, whose item path it can track."""
    if len(patterns) == 1 and isinstance(patterns[0], s.PVariable):
        return patterns[0].name
    return None


def _with_item_path(
    bound: Env, name: str | None, item: Any, item_path: tuple | None
) -> Env:
    """Record the path of a fold's item under its variable, tagged with the item it belongs to."""
    if name is None:
        return bound
    return extend_env(bound, _PATH_PREFIX + name, (item, item_path))


def _reduce_p(node: s.Reduce, scope: Scope) -> PathFilter:
    source = _compile_path(node.source, scope)
    init = _compile_path(node.init, scope)
    alternatives, names, inner = _compile_alternatives(node.patterns, scope)
    update = _compile_path(node.update, inner)
    tracked = _tracked_name(node.patterns)

    def reduce_(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for start in init(value, path, env):
            box = [start]
            for produced, produced_path in source(value, path, env):
                bind_item = _with_item_path(env, tracked, produced, produced_path)
                for _ in _each_binding(
                    alternatives,
                    names,
                    produced,
                    bind_item,
                    lambda bound: _reduce_step_p(update, box, bound),
                ):
                    pass
            yield box[0]

    return reduce_


def _reduce_step_p(update: PathFilter, box: list[PathPair], bound: Env) -> Iterable[Any]:
    """Fold one item into the path-tracked state in ``box``. Produces nothing."""
    last: PathPair = (None, None)
    for pair in update(box[0][0], box[0][1], bound):
        last = pair
    box[0] = last
    return ()


def _foreach_p(node: s.Foreach, scope: Scope) -> PathFilter:
    source = _compile_path(node.source, scope)
    init = _compile_path(node.init, scope)
    alternatives, names, inner = _compile_alternatives(node.patterns, scope)
    update = _compile_path(node.update, inner)
    extract = _compile_path(node.extract, inner) if node.extract is not None else None
    tracked = _tracked_name(node.patterns)

    def foreach_(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for start in init(value, path, env):
            box = [start]
            for produced, produced_path in source(value, path, env):
                bind_item = _with_item_path(env, tracked, produced, produced_path)
                yield from _each_binding(
                    alternatives,
                    names,
                    produced,
                    bind_item,
                    lambda bound: _foreach_step_p(update, extract, box, bound),
                )

    return foreach_


def _foreach_step_p(
    update: PathFilter, extract: PathFilter | None, box: list[PathPair], bound: Env
) -> Iterator[PathPair]:
    """Run the path-mode update on the state, and emit the extract outputs for each new state."""
    state, state_path = box[0]
    for pair in update(state, state_path, bound):
        box[0] = pair
        if extract is None:
            yield pair
        else:
            yield from extract(pair[0], pair[1], bound)


def _variable_p(node: s.Variable, scope: Scope) -> PathFilter:
    """A variable keeps the path recorded for it by a path-tracked fold, if the recorded item is
    still the value bound. Any other variable has no path."""
    value_filter = _variable(node, scope)
    tracked_key = _PATH_PREFIX + node.name

    def variable(value: Any, path: tuple | None, env: Env) -> Iterator[PathPair]:
        for produced in value_filter(value, env):
            tracked = env.get(tracked_key)
            if tracked is not None and tracked[0] is produced:
                yield produced, tracked[1]
            else:
                yield produced, None

    return variable


def _path_builtin(path_filter: PathFilter) -> Filter:
    """``path(f)``: the path of each output of ``f``, from the input's root."""

    def path_of(value: Any, env: Env) -> Iterator[Any]:
        for produced, produced_path in path_filter(value, (), env):
            if produced_path is None:
                raise JqError(f"Invalid path expression with result {paths.truncated(produced)}")
            yield list(produced_path)

    return path_of
