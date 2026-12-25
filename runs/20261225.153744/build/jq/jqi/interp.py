"""Generator evaluator core (jqi.interp): compile_program, Program, and the two registries.

``compile_program`` parses, runs the static checks against the builtin registry, and compiles the
checked AST into evaluator objects. Every evaluator has two modes:

- ``values(value, env, context)`` yields the outputs for an input, lazily and in order;
- ``paths(value, path, env, context)`` yields ``(path, value)`` pairs, where ``path`` is a tuple of
  components or ``None`` when the output is not a path.

Path components are strings, numbers (the key as evaluated) or slice objects ``{"start", "end"}``.
Internally paths are tuples; ``Program.paths`` converts the outer path to a list at the boundary.

Failures raised by jq programs are ``JqError`` and are the only errors that ``?`` may suppress.
``Break`` and ``Halt`` are control signals; they are not ``JqError`` and pass through it.

This module owns the nodes of its stories (identity, literals, pipe, comma, indexing, slicing,
iteration, recursive descent; and construction: arrays, objects, ``@text``, and the string
concatenation that interpolation lowers to), the operators (arithmetic and comparison through
``jqi.ops``; ``and``, ``or``, unary ``-`` and ``//``), and the builtins ``empty/0``, ``recurse/0`` and
``not/0``. The bindings story adds ``$name`` and ``E as P ?// P2 | body`` with one shared pattern
matcher, which later reduce and foreach nodes can reuse. Later stories add nodes with
``register_node`` and builtins with ``register_builtin``.

The functions story adds ``def``: user functions identified by name and arity, lexically scoped
closures, recursion, filter parameters (re-evaluated at each use) and ``$name`` parameters (a
cartesian product of their outputs). Calls resolve through the environment first, so a user
definition overrides a builtin for later references. The jq-source prelude (``jqi.prelude``) is
parsed and compiled only for the entries a program references. ``select/1`` is native.

The folds story adds ``reduce`` and ``foreach``. Both reuse the bindings matcher, consume their source
lazily one item at a time, and run each fold once per output of INIT. The conversion builtins
(``tojson``, ``fromjson``, ``tostring``, ``tonumber``, ``toboolean``) are native and share the
``jqi.jsonio`` reader, writer and number formatting.

The generator-control story adds ``label``/``break`` (each label evaluation makes a fresh signal; only
its own label catches the Break) and the generator builtins. ``while``, ``until``, ``repeat``,
``recurse/1,2``, ``range/2,3`` and ``last/1`` are native walks with explicit stacks; ``first``,
``limit``, ``skip``, ``nth``, ``isempty`` and ``range/1`` are jq-source prelude entries. The formats
story adds the ``@`` filters and ``format/1``: an unknown name is a catchable run-time error.
"""

from __future__ import annotations

import base64
import math
from dataclasses import dataclass, fields, is_dataclass
from types import MappingProxyType
from typing import Any, Callable, Iterator, Mapping

from jqi import jsonio, nodes, ops
from jqi.checks import check
from jqi.lexer import CompileError
from jqi.parser import parse, parse_library
from jqi.prelude import PRELUDE_SOURCES
from jqi.values import JqError, describe, equal, format_number, truncated_dump, type_name

__all__ = [
    "Program",
    "Context",
    "Bound",
    "Evaluator",
    "Builtin",
    "Break",
    "Halt",
    "CompileError",
    "JqError",
    "compile_program",
    "register_builtin",
    "register_node",
    "error_value",
]

EMPTY_ENV: Mapping[str, Any] = MappingProxyType({})

# ----- runtime context and control signals -------------------------------------------------


class Context:
    """Runtime context: ``inputs`` the remaining-input iterator, ``err`` the diagnostic sink,
    ``env`` the environment mapping."""

    __slots__ = ("inputs", "err", "env")

    def __init__(self, inputs=None, err=None, env=None) -> None:
        self.inputs = iter(()) if inputs is None else inputs
        self.err = err
        self.env = {} if env is None else env


class Break(Exception):
    """Control signal for ``break $label``. Carries the label instance it leaves."""

    def __init__(self, label: object) -> None:
        super().__init__(label)
        self.label = label


class Halt(Exception):
    """Control signal carrying the exit status (``code``) and the raw stderr text (``message``)."""

    def __init__(self, code: int, message: str | None = None) -> None:
        super().__init__(code, message)
        self.code = code
        self.message = message


def error_value(exc: JqError) -> object:
    """The jq value carried by a JqError (the message string for a built-in failure)."""
    return exc.value


def _context(context: Context | None) -> Context:
    return Context() if context is None else context


# ----- registries --------------------------------------------------------------------------


class Evaluator:
    """Base class for compiled nodes. Each node implements both modes."""

    def values(self, value: object, env: Mapping, context: Context) -> Iterator[object]:
        raise NotImplementedError

    def paths(self, value: object, path: tuple | None, env: Mapping, context: Context) -> Iterator[tuple]:
        raise NotImplementedError


class Bound:
    """A filter bound to the caller's lexical environment and runtime context.

    Builtin arguments are ``Bound`` objects: ``arg.values(value)`` and ``arg.paths(value, path)``.
    """

    __slots__ = ("_evaluator", "_env", "_context")

    def __init__(self, evaluator: Evaluator, env: Mapping, context: Context) -> None:
        self._evaluator = evaluator
        self._env = env
        self._context = context

    def values(self, value: object) -> Iterator[object]:
        return self._evaluator.values(value, self._env, self._context)

    def paths(self, value: object, path: tuple | None) -> Iterator[tuple]:
        return self._evaluator.paths(value, path, self._env, self._context)


@dataclass(frozen=True, slots=True)
class Builtin:
    """A native builtin. ``path_fn`` is None when the builtin has no path mode."""

    name: str
    arity: int
    fn: Callable[..., Iterator[object]]
    path_fn: Callable[..., Iterator[tuple]] | None = None


_BUILTINS: dict[tuple[str, int], Builtin] = {}
_COMPILERS: dict[type, Callable[[Any, Callable[[Any], Evaluator]], Evaluator]] = {}


def register_builtin(name: str, arity: int, fn: Callable, path_fn: Callable | None = None) -> None:
    """Register a native builtin under (name, arity).

    ``fn(value, args, context)`` returns an iterator of outputs. ``path_fn(value, path, args,
    context)`` yields ``(path, value)`` pairs. Without ``path_fn`` the outputs are yielded with
    path None in path mode.
    """
    _BUILTINS[(name, arity)] = Builtin(name, arity, fn, path_fn)


def register_node(node_kind: type, compiler: Callable) -> None:
    """Register the evaluator factory for a parser node kind.

    ``compiler(node, compile_child)`` returns an Evaluator; ``compile_child(child)`` compiles a
    child node. Node kinds with no registered compiler are rejected at compile time.
    """
    _COMPILERS[node_kind] = compiler


def _compile(node: object) -> Evaluator:
    compiler = _COMPILERS.get(type(node))
    if compiler is None:
        raise CompileError(f"{type(node).__name__} is not supported yet")
    return compiler(node, _compile)


# ----- value helpers -----------------------------------------------------------------------


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _children(value: object):
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return list(value.values())
    return ()


def _descend(value: object) -> Iterator[object]:
    """Pre-order traversal with an explicit stack, so deep data does not exhaust recursion."""
    stack = [value]
    while stack:
        current = stack.pop()
        yield current
        stack.extend(reversed(_children(current)))


def _descend_paths(value: object, path: tuple | None) -> Iterator[tuple]:
    if path is None:  # recurse is iteration with `?`; a non-path input has no children
        yield (None, value)
        return
    stack = [(path, value)]
    while stack:
        current_path, current = stack.pop()
        yield (current_path, current)
        if isinstance(current, list):
            children = [(current_path + (i,), item) for i, item in enumerate(current)]
        elif isinstance(current, dict):
            children = [(current_path + (key,), item) for key, item in current.items()]
        else:
            continue
        stack.extend(reversed(children))


class _Slice:
    """Internal slice key ``{start, end}``. Bounds are jq values; None when omitted."""

    __slots__ = ("start", "end")

    def __init__(self, start: object, end: object) -> None:
        self.start = start
        self.end = end


def _key_kind(key: object) -> str:
    return "object" if isinstance(key, _Slice) else type_name(key)


def _index_error(target: object, key: object) -> str:
    kind = type_name(target)
    if isinstance(key, str):
        return f'Cannot index {kind} with string ("{key}")'
    if _is_number(key):
        return f"Cannot index {kind} with number ({format_number(key)})"
    return f"Cannot index {kind} with {_key_kind(key)}"


def _element(items: list, key: float) -> object:
    if not math.isfinite(key):
        return None
    position = int(key)  # truncates toward zero
    if position < 0:
        position += len(items)
    if 0 <= position < len(items):
        return items[position]
    return None


def _indices(items: list, needle: list) -> list:
    """Start positions where ``needle`` occurs as a contiguous subarray; [] when it never does."""
    if not needle:
        return []
    span = len(needle)
    return [
        start
        for start in range(len(items) - span + 1)
        if all(equal(items[start + offset], needle[offset]) for offset in range(span))
    ]


def _slice_range(key: _Slice, length: int) -> tuple[int, int]:
    """Half-open range jq uses for a slice: start rounds down, end rounds up, both clamped.

    The start is rounded and clamped first; the end is then clamped to that rounded start before it
    rounds up, so an end that falls before the start leaves an empty slice rather than one element.
    """
    for bound in (key.start, key.end):
        if bound is not None and not _is_number(bound):
            raise JqError("Start and end indices of an array slice must be numbers")
    low = 0.0 if key.start is None or math.isnan(key.start) else float(key.start)
    high = float(length) if key.end is None or math.isnan(key.end) else float(key.end)
    if low < 0:
        low += length
    if high < 0:
        high += length
    begin = math.floor(min(max(low, 0.0), float(length)))
    stop = math.ceil(min(max(high, float(begin)), float(length)))
    return begin, stop


def _index(target: object, key: object) -> object:
    """``target[key]`` in value mode. Raises JqError for a pair the table does not allow."""
    if isinstance(target, dict):
        if isinstance(key, str):
            return target.get(key)
    elif isinstance(target, list):
        if _is_number(key):
            return _element(target, key)
        if isinstance(key, list):
            return _indices(target, key)
        if isinstance(key, _Slice):
            begin, stop = _slice_range(key, len(target))
            return target[begin:stop]
    elif isinstance(target, str):
        if isinstance(key, _Slice):
            begin, stop = _slice_range(key, len(target))
            return target[begin:stop]
    elif target is None:
        if isinstance(key, (str, _Slice)) or _is_number(key):
            return None
    raise JqError(_index_error(target, key))


def _access_error(key: object, target: object) -> JqError:
    return JqError(
        f"Invalid path expression near attempt to access element "
        f"{jsonio.dumps(key)} of {truncated_dump(target)}"
    )


def _iterate_error(target: object) -> JqError:
    return JqError(f"Invalid path expression near attempt to iterate through {truncated_dump(target)}")


# ----- evaluators --------------------------------------------------------------------------


class _IdentityEval(Evaluator):
    def values(self, value, env, context):
        yield value

    def paths(self, value, path, env, context):
        yield (path, value)


class _RecurseEval(Evaluator):
    def values(self, value, env, context):
        yield from _descend(value)

    def paths(self, value, path, env, context):
        yield from _descend_paths(value, path)


class _LiteralEval(Evaluator):
    __slots__ = ("value",)

    def __init__(self, value: object) -> None:
        self.value = value

    def values(self, value, env, context):
        yield self.value

    def paths(self, value, path, env, context):
        yield (None, self.value)  # a computed value is not a path


def _each_then(outputs: Iterator, step: Callable[[object], Iterator]) -> Iterator:
    """``for item in outputs: yield from step(item)``, with the loop written out.

    A ``for`` over a generator that is still suspended while ``step`` recurses makes a runaway
    recursion unwind in quadratic time: the suspended generator is closed while the exception is
    in flight. Advancing ``outputs`` by an explicit ``next`` does not have that cost.
    """
    while True:
        try:
            item = next(outputs)
        except StopIteration:
            return
        yield from step(item)


class _PipeEval(Evaluator):
    def __init__(self, left: Evaluator, right: Evaluator) -> None:
        self.left = left
        self.right = right

    def values(self, value, env, context):
        return _each_then(
            self.left.values(value, env, context),
            lambda middle: self.right.values(middle, env, context),
        )

    def paths(self, value, path, env, context):
        return _each_then(
            self.left.paths(value, path, env, context),
            lambda pair: self.right.paths(pair[1], pair[0], env, context),
        )


class _CommaEval(Evaluator):
    def __init__(self, left: Evaluator, right: Evaluator) -> None:
        self.left = left
        self.right = right

    def values(self, value, env, context):
        yield from self.left.values(value, env, context)
        yield from self.right.values(value, env, context)

    def paths(self, value, path, env, context):
        yield from self.left.paths(value, path, env, context)
        yield from self.right.paths(value, path, env, context)


class _IndexEval(Evaluator):
    """``E[K]``: K is the outer loop and is evaluated against the input; E is the inner loop."""

    def __init__(self, target: Evaluator, key: Evaluator, optional: bool) -> None:
        self.target = target
        self.key = key
        self.optional = optional

    def values(self, value, env, context):
        for key in self.key.values(value, env, context):
            for target in self.target.values(value, env, context):
                try:
                    result = _index(target, key)
                except JqError:
                    if self.optional:
                        continue
                    raise
                yield result

    def paths(self, value, path, env, context):
        for key in self.key.values(value, env, context):
            for target_path, target in self.target.paths(value, path, env, context):
                try:
                    if target_path is None:
                        raise _access_error(key, target)
                    result = _index(target, key)
                except JqError:
                    if self.optional:
                        continue
                    raise
                yield (target_path + (key,), result)


class _SliceEval(Evaluator):
    """``E[S:F]``: S is the outermost loop, then F, then E. S and F see the input."""

    def __init__(self, target: Evaluator, start: Evaluator, end: Evaluator, optional: bool) -> None:
        self.target = target
        self.start = start
        self.end = end
        self.optional = optional

    def values(self, value, env, context):
        for start in self.start.values(value, env, context):
            for end in self.end.values(value, env, context):
                for target in self.target.values(value, env, context):
                    try:
                        result = _index(target, _Slice(start, end))
                    except JqError:
                        if self.optional:
                            continue
                        raise
                    yield result

    def paths(self, value, path, env, context):
        for start in self.start.values(value, env, context):
            for end in self.end.values(value, env, context):
                component = {"start": start, "end": end}
                for target_path, target in self.target.paths(value, path, env, context):
                    try:
                        if target_path is None:
                            raise _access_error(component, target)
                        result = _index(target, _Slice(start, end))
                    except JqError:
                        if self.optional:
                            continue
                        raise
                    yield (target_path + (component,), result)


class _IterateEval(Evaluator):
    def __init__(self, target: Evaluator, optional: bool) -> None:
        self.target = target
        self.optional = optional

    def values(self, value, env, context):
        for target in self.target.values(value, env, context):
            if isinstance(target, list):
                yield from target
            elif isinstance(target, dict):
                yield from target.values()
            elif not self.optional:
                raise JqError(f"Cannot iterate over {describe(target)}")

    def paths(self, value, path, env, context):
        for target_path, target in self.target.paths(value, path, env, context):
            try:
                if target_path is None:
                    raise _iterate_error(target)
                if not isinstance(target, (list, dict)):
                    raise JqError(f"Cannot iterate over {describe(target)}")
            except JqError:
                if self.optional:
                    continue
                raise
            if isinstance(target, list):
                for position, item in enumerate(target):
                    yield (target_path + (position,), item)
            else:
                for key, item in target.items():
                    yield (target_path + (key,), item)


class _Thunk:
    """A filter argument or a filter parameter: an argument expression closed over the caller's
    environment and context. Each use evaluates it again, against the input of that use."""

    __slots__ = ("evaluator", "env", "context")

    def __init__(self, evaluator: Evaluator, env: Mapping, context: Context) -> None:
        self.evaluator = evaluator
        self.env = env
        self.context = context

    def values(self, value: object) -> Iterator[object]:
        return self.evaluator.values(value, self.env, self.context)

    def paths(self, value: object, path: tuple | None) -> Iterator[tuple]:
        return self.evaluator.paths(value, path, self.env, self.context)


class _Closure:
    """A user-defined function. ``env`` is the environment at the ``def``; a call adds the function
    itself (so it can recurse) and its arguments on top of that environment."""

    __slots__ = ("name", "arity", "params", "body", "env")

    def __init__(self, name: str, params: tuple, body: Evaluator, env: Mapping) -> None:
        self.name = name
        self.arity = len(params)
        self.params = params  # tuple of (name, is_value)
        self.body = body
        self.env = env


def _callee_env(closure: _Closure, args: tuple, caller_env: Mapping, context: Context) -> dict:
    env = dict(closure.env)
    env[(closure.name, closure.arity)] = closure
    for (name, _is_value), arg in zip(closure.params, args):
        env[(name, 0)] = _Thunk(arg, caller_env, context)  # usable as a filter, for both kinds
    return env


def _value_args(closure: _Closure, args: tuple) -> list:
    return [(name, arg) for (name, is_value), arg in zip(closure.params, args) if is_value]


def _value_scopes(pairs: list, index: int, value, caller_env, context, env) -> Iterator[Mapping]:
    """One environment per combination of the ``$name`` arguments' outputs. The first argument is
    the outermost loop, so the combinations come in generator order."""
    if index == len(pairs):
        yield env
        return
    name, arg = pairs[index]
    yield from _each_then(
        arg.values(value, caller_env, context),
        lambda item: _value_scopes(pairs, index + 1, value, caller_env, context, {**env, name: item}),
    )


# Invocation. A function without ``$name`` parameters enters its body directly; only ``$name``
# arguments go through the scope loop (``_each_then``, see there for why no ``for`` is used).


def _invoke_values(closure: _Closure, args: tuple, value, caller_env, context) -> Iterator[object]:
    env = _callee_env(closure, args, caller_env, context)
    pairs = _value_args(closure, args)
    if not pairs:
        yield from closure.body.values(value, env, context)
        return
    yield from _each_then(
        _value_scopes(pairs, 0, value, caller_env, context, env),
        lambda scope: closure.body.values(value, scope, context),
    )


def _invoke_paths(closure: _Closure, args: tuple, value, path, caller_env, context) -> Iterator[tuple]:
    env = _callee_env(closure, args, caller_env, context)
    pairs = _value_args(closure, args)
    if not pairs:
        yield from closure.body.paths(value, path, env, context)
        return
    yield from _each_then(
        _value_scopes(pairs, 0, value, caller_env, context, env),
        lambda scope: closure.body.paths(value, path, scope, context),
    )


class _CallEval(Evaluator):
    """``name(args)``. The environment is searched first, so a user definition or a filter
    parameter shadows a builtin of the same name and arity; otherwise the native builtin runs."""

    def __init__(self, name: str, builtin: Builtin | None, args: tuple[Evaluator, ...]) -> None:
        self.key = (name, len(args))
        self.builtin = builtin
        self.args = args

    def _bind(self, env, context) -> tuple[Bound, ...]:
        return tuple(Bound(arg, env, context) for arg in self.args)

    def values(self, value, env, context):
        target = env.get(self.key)
        if target is None:
            yield from self.builtin.fn(value, self._bind(env, context), context)
        elif type(target) is _Thunk:
            yield from target.values(value)
        else:
            yield from _invoke_values(target, self.args, value, env, context)

    def paths(self, value, path, env, context):
        target = env.get(self.key)
        if target is None:
            builtin = self.builtin
            args = self._bind(env, context)
            if builtin.path_fn is None:
                for output in builtin.fn(value, args, context):
                    yield (None, output)
            else:
                yield from builtin.path_fn(value, path, args, context)
        elif type(target) is _Thunk:
            yield from target.paths(value, path)
        else:
            yield from _invoke_paths(target, self.args, value, path, env, context)


class _DefEval(Evaluator):
    """``def name(params): body; rest``: bind the function for ``rest`` and run it."""

    def __init__(self, name: str, params: tuple, body: Evaluator, rest: Evaluator) -> None:
        self.name = name
        self.params = params
        self.body = body
        self.rest = rest

    def _scope(self, env) -> Mapping:
        closure = _Closure(self.name, self.params, self.body, env)
        return {**env, (self.name, closure.arity): closure}

    def values(self, value, env, context):
        yield from self.rest.values(value, self._scope(env), context)

    def paths(self, value, path, env, context):
        yield from self.rest.paths(value, path, self._scope(env), context)


class _ArrayEval(Evaluator):
    """``[Q]``: one array holding every output of Q, in order. ``body`` None is ``[]``."""

    def __init__(self, body: Evaluator | None) -> None:
        self.body = body

    def values(self, value, env, context):
        if self.body is None:
            yield []
        else:
            yield list(self.body.values(value, env, context))  # an error inside Q yields no array

    def paths(self, value, path, env, context):
        for result in self.values(value, env, context):
            yield (None, result)


class _ObjectEval(Evaluator):
    """``{k1: v1, k2: v2, ...}``: one object per combination of key and value outputs.

    Earlier pairs are the outer loops. Within a pair the key is the outer loop and the value the
    inner. A value of None is the ``{name}`` / ``{"s"}`` shorthand, which reads ``.[<key>]`` for the
    key currently in use rather than re-evaluating the key expression.
    """

    def __init__(self, entries: tuple) -> None:
        self.entries = entries

    def values(self, value, env, context):
        yield from self._build(0, (), value, env, context)

    def _build(self, index, pairs, value, env, context):
        if index == len(self.entries):
            yield dict(pairs)  # a later duplicate key replaces the earlier value
            return
        key_eval, value_eval = self.entries[index]
        for key in key_eval.values(value, env, context):
            if not isinstance(key, str):
                raise JqError(f"Cannot use {describe(key)} as object key")
            if value_eval is None:
                outputs = (_index(value, key),)
            else:
                outputs = value_eval.values(value, env, context)
            for item in outputs:
                yield from self._build(index + 1, pairs + ((key, item),), value, env, context)

    def paths(self, value, path, env, context):
        for result in self.values(value, env, context):
            yield (None, result)


# ----- formats: @name and format/1 ---------------------------------------------------------
#
# Each converter maps one jq value to its text, or raises JqError for an input the format cannot
# take. An unknown name is a run-time error, so ``@nope`` compiles and fails only when it runs.


def _text_of(value: object) -> str:
    """``tostring``: a string as itself; any other value as its JSON text (literals not kept)."""
    return value if isinstance(value, str) else jsonio.dumps(value, literals=False)


def _is_nan(value: object) -> bool:
    return isinstance(value, float) and math.isnan(value)


_HTML_ESCAPES = str.maketrans({"<": "&lt;", ">": "&gt;", "&": "&amp;", "'": "&apos;", '"': "&quot;"})
_URI_UNRESERVED = frozenset(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.~")
_HEX_DIGITS = frozenset(b"0123456789abcdefABCDEF")
_BASE64_ALPHABET = frozenset(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")
_CSV_ESCAPE = str.maketrans({'"': '""'})
_TSV_ESCAPES = str.maketrans({"\\": "\\\\", "\t": "\\t", "\n": "\\n", "\r": "\\r"})


def _to_text(value: object) -> str:
    """``@text``: the same conversion as ``tostring``."""
    return _text_of(value)


def _to_json(value: object) -> str:
    """``@json``: the same conversion as ``tojson``."""
    return jsonio.dumps(value, literals=False)


def _to_html(value: object) -> str:
    return _text_of(value).translate(_HTML_ESCAPES)


def _to_uri(value: object) -> str:
    return "".join(
        chr(byte) if byte in _URI_UNRESERVED else "%%%02X" % byte
        for byte in _text_of(value).encode("utf-8")
    )


def _from_uri(value: object) -> str:
    data = _text_of(value).encode("utf-8")
    decoded = bytearray()
    index = 0
    while index < len(data):
        if data[index] != 0x25:  # '%': every other byte, '+' included, is kept as it is
            decoded.append(data[index])
            index += 1
            continue
        escape = data[index + 1:index + 3]
        if len(escape) != 2 or not all(digit in _HEX_DIGITS for digit in escape):
            raise JqError(f"{_text_of(value)} is not a valid uri encoding")
        decoded.append(int(escape, 16))
        index += 3
    try:
        return decoded.decode("utf-8")
    except UnicodeDecodeError:
        raise JqError(f"{_text_of(value)} is not a valid uri encoding") from None


def _csv_field(item: object) -> str:
    if item is None or _is_nan(item):
        return ""
    if isinstance(item, bool):
        return "true" if item else "false"
    if isinstance(item, str):
        return '"' + item.translate(_CSV_ESCAPE) + '"'
    if _is_number(item):
        return jsonio.dumps(item, literals=False)
    raise JqError(f"{describe(item)} is not valid in a csv row")


def _tsv_field(item: object) -> str:
    if isinstance(item, str):
        return item.translate(_TSV_ESCAPES)
    if item is None or _is_nan(item):
        return ""
    if isinstance(item, bool):
        return "true" if item else "false"
    if _is_number(item):
        return jsonio.dumps(item, literals=False)
    raise JqError(f"{describe(item)} is not valid in a tsv row")


def _row(value: object, kind: str, field: Callable[[object], str], separator: str) -> str:
    if not isinstance(value, list):
        raise JqError(f"{describe(value)} cannot be {kind}-formatted, only an array can be")
    return separator.join(field(item) for item in value)


def _to_csv(value: object) -> str:
    return _row(value, "csv", _csv_field, ",")


def _to_tsv(value: object) -> str:
    return _row(value, "tsv", _tsv_field, "\t")


def _shell_word(item: object) -> str:
    if isinstance(item, str):
        return "'" + item.replace("'", "'\\''") + "'"
    if isinstance(item, (list, dict)):
        raise JqError(f"{describe(item)} can not be escaped for shell")
    return jsonio.dumps(item, literals=False)


def _to_sh(value: object) -> str:
    if isinstance(value, list):
        return " ".join(_shell_word(item) for item in value)
    return _shell_word(value)


def _to_base64(value: object) -> str:
    return base64.b64encode(_text_of(value).encode("utf-8")).decode("ascii")


def _from_base64(value: object) -> str:
    text = _text_of(value)
    body = text.rstrip("=")  # trailing padding is optional; the body must be pure alphabet
    if not all(byte in _BASE64_ALPHABET for byte in body.encode("utf-8")):
        raise JqError(f"{text} is not valid base64 data")
    if len(body) % 4 == 1:  # one leftover character carries no whole byte
        raise JqError(f"{text} trailing base64 byte found")
    padded = body + "=" * (-len(body) % 4)
    return base64.b64decode(padded, validate=True).decode("utf-8", errors="replace")


_FORMATS: dict[str, Callable[[object], str]] = {
    "text": _to_text,
    "json": _to_json,
    "html": _to_html,
    "uri": _to_uri,
    "urid": _from_uri,
    "csv": _to_csv,
    "tsv": _to_tsv,
    "sh": _to_sh,
    "base64": _to_base64,
    "base64d": _from_base64,
}


def _apply_format(name: object, value: object) -> str:
    """Run the format called ``name`` on ``value``; an unknown name is a catchable error."""
    convert = _FORMATS.get(name) if isinstance(name, str) else None
    if convert is None:
        raise JqError(f"{_text_of(name)} is not a valid format")
    return convert(value)


class _FormatEval(Evaluator):
    """``@name``: converts its input with the format of that name, checked when it runs."""

    def __init__(self, name: str) -> None:
        self.name = name

    def values(self, value, env, context):
        yield _apply_format(self.name, value)

    def paths(self, value, path, env, context):
        yield (None, _apply_format(self.name, value))


def _format_builtin(value, args, context) -> Iterator[object]:
    """``format(name)``: each output of the name expression selects the format for the input."""
    for name in args[0].values(value):
        yield _apply_format(name, value)


register_builtin("format", 1, _format_builtin)


class _ConcatEval(Evaluator):
    """``L + R`` where both sides always yield strings: R is the outer loop, L the inner."""

    def __init__(self, left: Evaluator, right: Evaluator) -> None:
        self.left = left
        self.right = right

    def values(self, value, env, context):
        for right in self.right.values(value, env, context):
            for left in self.left.values(value, env, context):
                yield left + right

    def paths(self, value, path, env, context):
        for result in self.values(value, env, context):
            yield (None, result)


class _BinaryEval(Evaluator):
    """``L op R`` for the arithmetic and comparison operators: R is the outer loop, L the inner.

    Both operands see the same input. Path mode yields computed values, which are not paths.
    """

    def __init__(self, op: str, left: Evaluator, right: Evaluator) -> None:
        self.op = op
        self.left = left
        self.right = right

    def values(self, value, env, context):
        for right in self.right.values(value, env, context):
            for left in self.left.values(value, env, context):
                yield ops.binary(self.op, left, right)

    def paths(self, value, path, env, context):
        for result in self.values(value, env, context):
            yield (None, result)


class _NegEval(Evaluator):
    """``-X``: negates each output of X."""

    def __init__(self, operand: Evaluator) -> None:
        self.operand = operand

    def values(self, value, env, context):
        for item in self.operand.values(value, env, context):
            yield ops.negate(item)

    def paths(self, value, path, env, context):
        for result in self.values(value, env, context):
            yield (None, result)


class _AndEval(Evaluator):
    """``L and R``: L is the outer loop. R runs only when L is truthy; results are booleans."""

    def __init__(self, left: Evaluator, right: Evaluator) -> None:
        self.left = left
        self.right = right

    def values(self, value, env, context):
        for left in self.left.values(value, env, context):
            if not ops.truthy(left):
                yield False
                continue
            for right in self.right.values(value, env, context):
                yield ops.truthy(right)

    def paths(self, value, path, env, context):
        for result in self.values(value, env, context):
            yield (None, result)


class _OrEval(Evaluator):
    """``L or R``: L is the outer loop. R runs only when L is falsy; results are booleans."""

    def __init__(self, left: Evaluator, right: Evaluator) -> None:
        self.left = left
        self.right = right

    def values(self, value, env, context):
        for left in self.left.values(value, env, context):
            if ops.truthy(left):
                yield True
                continue
            for right in self.right.values(value, env, context):
                yield ops.truthy(right)

    def paths(self, value, path, env, context):
        for result in self.values(value, env, context):
            yield (None, result)


class _AlternativeEval(Evaluator):
    """``L // R``: every truthy output of L; R runs only when L produced no truthy output.

    Errors from L propagate. In path mode the paths belong to whichever side supplies outputs.
    """

    def __init__(self, left: Evaluator, right: Evaluator) -> None:
        self.left = left
        self.right = right

    def values(self, value, env, context):
        found = False
        for item in self.left.values(value, env, context):
            if ops.truthy(item):
                found = True
                yield item
        if not found:
            yield from self.right.values(value, env, context)

    def paths(self, value, path, env, context):
        found = False
        for item_path, item in self.left.paths(value, path, env, context):
            if ops.truthy(item):
                found = True
                yield (item_path, item)
        if not found:
            yield from self.right.paths(value, path, env, context)


class _IfEval(Evaluator):
    """``if C then T else E end``: for each output of C, run the branch chosen by its truthiness
    with the original input. A missing else is identity; C with no output yields nothing."""

    def __init__(self, cond: Evaluator, then: Evaluator, otherwise: Evaluator) -> None:
        self.cond = cond
        self.then = then
        self.otherwise = otherwise

    def values(self, value, env, context):
        return _each_then(
            self.cond.values(value, env, context),
            lambda test: (self.then if ops.truthy(test) else self.otherwise).values(value, env, context),
        )

    def paths(self, value, path, env, context):
        # The condition is an ordinary value; the chosen branch keeps the path of the input.
        conditions = self.cond.values(value, env, context)
        while True:
            try:
                test = next(conditions)
            except StopIteration:
                return
            branch = self.then if ops.truthy(test) else self.otherwise
            yield from branch.paths(value, path, env, context)


class _TryEval(Evaluator):
    """``try B catch H``. Outputs of B are yielded until B raises a JqError. B is then abandoned,
    and H runs once with the error value as its input. ``handler`` None is ``catch empty``.

    Only the body's stream is advanced inside the try block. Errors raised by the consumer of an
    output, and errors raised by H, are outside it and are never caught here. Break and Halt are
    not JqError, so they pass through untouched.
    """

    def __init__(self, body: Evaluator, handler: Evaluator | None) -> None:
        self.body = body
        self.handler = handler

    def values(self, value, env, context):
        stream = self.body.values(value, env, context)
        while True:
            try:
                output = next(stream)
            except StopIteration:
                return
            except JqError as error:
                caught = error
            else:
                yield output
                continue
            break
        if self.handler is not None:
            yield from self.handler.values(error_value(caught), env, context)

    def paths(self, value, path, env, context):
        stream = self.body.paths(value, path, env, context)
        while True:
            try:
                item = next(stream)
            except StopIteration:
                return
            except JqError as error:
                caught = error
            else:
                yield item
                continue
            break
        if self.handler is not None:
            # The handler input is the error value, an ordinary value rather than a path.
            for output in self.handler.values(error_value(caught), env, context):
                yield (None, output)


# ----- bindings: variables and destructuring -----------------------------------------------


class _VarEval(Evaluator):
    """``$name``: the value the lexical environment binds to the name."""

    def __init__(self, name: str) -> None:
        self.name = name

    def values(self, value, env, context):
        yield env[self.name]

    def paths(self, value, path, env, context):
        yield (None, env[self.name])  # a bound value is not a path


class _Matcher:
    """One compiled pattern: the shared matcher of ``as``, and of reduce and foreach later.

    ``match(value, outer, env, context)`` yields the environment extended by each binding set. Key
    expressions take the value being destructured as their input and see only ``outer``, the scope
    that encloses the whole pattern. ``env`` is what the pattern has bound so far. A key with several
    outputs yields one environment per output, in order.
    """

    def match(self, value, outer, env, context) -> Iterator[Mapping]:
        raise NotImplementedError


class _VarMatcher(_Matcher):
    """``$name``: binds the whole value."""

    def __init__(self, name: str) -> None:
        self.name = name

    def match(self, value, outer, env, context):
        yield {**env, self.name: value}


class _ArrayMatcher(_Matcher):
    """``[P0, P1, ...]``: element ``i`` goes to pattern ``i``; a missing element is null."""

    def __init__(self, items: tuple) -> None:
        self.items = items

    def match(self, value, outer, env, context):
        yield from self._from(0, value, outer, env, context)

    def _from(self, index, value, outer, env, context):
        if index == len(self.items):
            yield env
            return
        element = _index(value, float(index))  # wrong input type raises JqError
        for scope in self.items[index].match(element, outer, env, context):
            yield from self._from(index + 1, value, outer, scope, context)


class _ObjectMatcher(_Matcher):
    """``{entry, ...}``: each entry is ``(key, var, sub)``; ``var`` is a name or None, ``sub`` a
    matcher or None. The key expression is evaluated once per output, against the value."""

    def __init__(self, entries: tuple) -> None:
        self.entries = entries

    def match(self, value, outer, env, context):
        yield from self._from(0, value, outer, env, context)

    def _from(self, index, value, outer, env, context):
        if index == len(self.entries):
            yield env
            return
        key_eval, var, sub = self.entries[index]
        for key in key_eval.values(value, outer, context):
            member = _index(value, key)  # ordinary index rules: null yields null, bad type raises
            scope = env if var is None else {**env, var: member}
            if sub is None:
                yield from self._from(index + 1, value, outer, scope, context)
            else:
                for bound in sub.match(member, outer, scope, context):
                    yield from self._from(index + 1, value, outer, bound, context)


class _Destructuring:
    """The compiled patterns of one ``as`` binding: its ``?//`` alternatives and every name they bind.

    ``outputs(item, env, context, outputs_for)`` runs the alternatives for one output ``item`` of the
    source. ``outputs_for(scope)`` yields the body's outputs for one binding environment.
    """

    __slots__ = ("alternatives", "names")

    def __init__(self, alternatives: tuple, names: frozenset) -> None:
        self.alternatives = alternatives
        self.names = names

    def outputs(self, item, env, context, outputs_for):
        # Every name starts as null, so a variable of an alternative that did not match is null.
        base = {**env, **dict.fromkeys(self.names)}
        last = len(self.alternatives) - 1
        for index, pattern in enumerate(self.alternatives):
            stream = self._stream(pattern, item, env, base, context, outputs_for)
            while True:
                # Only the stream is advanced inside the try. A yield below it is outside the try,
                # so an error raised by the consumer of an output never retries an alternative.
                try:
                    output = next(stream)
                except StopIteration:
                    return  # this alternative ran to completion; later alternatives are not tried
                except JqError:
                    if index == last:
                        raise
                    break  # matching or the body failed: abandon this alternative, try the next
                yield output

    @staticmethod
    def _stream(pattern, item, env, base, context, outputs_for):
        for scope in pattern.match(item, env, base, context):
            yield from outputs_for(scope)


class _BindEval(Evaluator):
    """``E as P | body``: for each output of E, run body with the original input.

    In path mode E is evaluated by value and the body keeps path tracking.
    """

    def __init__(self, source: Evaluator, destructuring: _Destructuring, body: Evaluator) -> None:
        self.source = source
        self.destructuring = destructuring
        self.body = body

    def values(self, value, env, context):
        return _each_then(
            self.source.values(value, env, context),
            lambda item: self.destructuring.outputs(
                item, env, context, lambda scope: self.body.values(value, scope, context)
            ),
        )

    def paths(self, value, path, env, context):
        return _each_then(
            self.source.values(value, env, context),
            lambda item: self.destructuring.outputs(
                item, env, context, lambda scope: self.body.paths(value, path, scope, context)
            ),
        )


# ----- folds: reduce and foreach -----------------------------------------------------------

_NO_OUTPUT = object()  # sentinel: an update that produced no output for an item


class _Tracker:
    """The last update output of one foreach item, and whether the update produced any."""

    __slots__ = ("last", "seen")

    def __init__(self) -> None:
        self.last: object = None
        self.seen = False


class _ReduceEval(Evaluator):
    """``reduce SOURCE as PATTERNS (INIT; UPDATE)``: one fold for each output of INIT.

    Each source item is matched and UPDATE runs on the state. The last UPDATE output becomes the
    state, or null when UPDATE produced nothing. The source is advanced one item at a time by an
    explicit ``next``, so it stays lazy and the fold is a loop rather than recursion per item.
    """

    def __init__(self, source: Evaluator, destructuring: _Destructuring,
                 init: Evaluator, update: Evaluator) -> None:
        self.source = source
        self.destructuring = destructuring
        self.init = init
        self.update = update

    def values(self, value, env, context):
        return _each_then(
            self.init.values(value, env, context),
            lambda state: self._fold(value, state, env, context),
        )

    def paths(self, value, path, env, context):
        return ((None, output) for output in self.values(value, env, context))  # a fold is not a path

    def _fold(self, value, state, env, context):
        items = self.source.values(value, env, context)
        while True:
            try:
                item = next(items)
            except StopIteration:
                break
            state = self._step(item, state, env, context)
        yield state

    def _step(self, item, state, env, context):
        return self._last_update(self.destructuring.outputs(
            item, env, context, lambda scope: self.update.values(state, scope, context)))

    @staticmethod
    def _last_update(outputs):
        last = _NO_OUTPUT
        while True:
            try:
                last = next(outputs)
            except StopIteration:
                break
        return None if last is _NO_OUTPUT else last


class _ForeachEval(Evaluator):
    """``foreach SOURCE as PATTERNS (INIT; UPDATE[; EXTRACT])``: one fold for each output of INIT.

    Every UPDATE output becomes the state in turn, and EXTRACT (identity when absent) runs on it with
    the pattern variables in scope. Each extract output is yielded as soon as it is produced. The
    state carried to the next item is the last UPDATE output, or null when there was none.
    """

    def __init__(self, source: Evaluator, destructuring: _Destructuring, init: Evaluator,
                 update: Evaluator, extract: Evaluator | None) -> None:
        self.source = source
        self.destructuring = destructuring
        self.init = init
        self.update = update
        self.extract = extract

    def values(self, value, env, context):
        return _each_then(
            self.init.values(value, env, context),
            lambda state: self._fold(value, state, env, context),
        )

    def paths(self, value, path, env, context):
        return ((None, output) for output in self.values(value, env, context))  # a fold is not a path

    def _fold(self, value, state, env, context):
        items = self.source.values(value, env, context)
        while True:
            try:
                item = next(items)
            except StopIteration:
                return
            tracker = _Tracker()
            yield from self._item(item, state, env, context, tracker)
            state = tracker.last if tracker.seen else None

    def _item(self, item, state, env, context, tracker):
        return self.destructuring.outputs(
            item, env, context, lambda scope: self._updates(state, scope, context, tracker))

    def _updates(self, state, scope, context, tracker):
        return _each_then(
            self.update.values(state, scope, context),
            lambda output: self._extracts(output, scope, context, tracker),
        )

    def _extracts(self, output, scope, context, tracker):
        tracker.last = output
        tracker.seen = True
        if self.extract is None:
            return iter((output,))
        return self.extract.values(output, scope, context)


_IDENTITY = _IdentityEval()
_RECURSE = _RecurseEval()


# ----- node compilers ----------------------------------------------------------------------


def _compile_identity(node, compile_child) -> Evaluator:
    return _IDENTITY


def _compile_recurse(node, compile_child) -> Evaluator:
    return _RECURSE


def _compile_literal(node, compile_child) -> Evaluator:
    return _LiteralEval(node.value)


def _compile_index(node, compile_child) -> Evaluator:
    return _IndexEval(compile_child(node.target), compile_child(node.key), node.optional)


def _compile_slice(node, compile_child) -> Evaluator:
    return _SliceEval(
        compile_child(node.target), compile_child(node.start), compile_child(node.end), node.optional
    )


def _compile_iterate(node, compile_child) -> Evaluator:
    return _IterateEval(compile_child(node.target), node.optional)


def _compile_pipe(node, compile_child) -> Evaluator:
    return _PipeEval(compile_child(node.left), compile_child(node.right))


def _compile_comma(node, compile_child) -> Evaluator:
    return _CommaEval(compile_child(node.left), compile_child(node.right))


def _compile_call(node, compile_child) -> Evaluator:
    # The static checker has already proven that the name is a builtin, a prelude entry, or in
    # scope. A name with no native builtin is resolved through the environment at run time.
    builtin = _BUILTINS.get((node.name, len(node.args)))
    return _CallEval(node.name, builtin, tuple(compile_child(arg) for arg in node.args))


def _compile_def(node, compile_child) -> Evaluator:
    params = tuple((param.name, param.is_value) for param in node.params)
    return _DefEval(node.name, params, compile_child(node.body), compile_child(node.rest))


def _compile_array(node, compile_child) -> Evaluator:
    return _ArrayEval(None if node.body is None else compile_child(node.body))


def _compile_object(node, compile_child) -> Evaluator:
    entries = []
    for key, value in node.entries:
        key_eval = compile_child(key)
        entries.append((key_eval, None if value is None else compile_child(value)))
    return _ObjectEval(tuple(entries))


def _compile_format(node, compile_child) -> Evaluator:
    return _FormatEval(node.name)


def _is_text(node: object) -> bool:
    """True when the node always yields a string: a constant string, an ``@text`` conversion, or
    a ``+`` of two such nodes. Interpolated strings lower to exactly these shapes."""
    if isinstance(node, nodes.Literal):
        return isinstance(node.value, str)
    if isinstance(node, nodes.Pipe):
        return isinstance(node.right, nodes.Format) and node.right.name == "text"
    if isinstance(node, nodes.BinOp) and node.op == "+":
        return _is_text(node.left) and _is_text(node.right)
    return False


def _compile_binop(node, compile_child) -> Evaluator:
    # Interpolation's string concatenation keeps its dedicated evaluator; every other operator,
    # including ``+`` on other types, goes through the operator semantics in jqi.ops.
    if node.op == "+" and _is_text(node.left) and _is_text(node.right):
        return _ConcatEval(compile_child(node.left), compile_child(node.right))
    return _BinaryEval(node.op, compile_child(node.left), compile_child(node.right))


def _compile_neg(node, compile_child) -> Evaluator:
    return _NegEval(compile_child(node.operand))


def _compile_and(node, compile_child) -> Evaluator:
    return _AndEval(compile_child(node.left), compile_child(node.right))


def _compile_or(node, compile_child) -> Evaluator:
    return _OrEval(compile_child(node.left), compile_child(node.right))


def _compile_alternative(node, compile_child) -> Evaluator:
    return _AlternativeEval(compile_child(node.left), compile_child(node.right))


def _compile_if(node, compile_child) -> Evaluator:
    return _IfEval(compile_child(node.cond), compile_child(node.then), compile_child(node.otherwise))


def _compile_try(node, compile_child) -> Evaluator:
    handler = None if node.handler is None else compile_child(node.handler)
    return _TryEval(compile_child(node.body), handler)


def _pattern_names(pattern: object) -> set[str]:
    """Every variable one pattern binds, at any depth."""
    if isinstance(pattern, nodes.VarPattern):
        return {pattern.name}
    if isinstance(pattern, nodes.ArrayPattern):
        return set().union(*(_pattern_names(item) for item in pattern.items))
    names: set[str] = set()
    for entry in pattern.entries:
        if entry.var is not None:
            names.add(entry.var)
        if entry.pattern is not None:
            names |= _pattern_names(entry.pattern)
    return names


def _compile_pattern(pattern: object, compile_child) -> _Matcher:
    if isinstance(pattern, nodes.VarPattern):
        return _VarMatcher(pattern.name)
    if isinstance(pattern, nodes.ArrayPattern):
        return _ArrayMatcher(tuple(_compile_pattern(item, compile_child) for item in pattern.items))
    entries = []
    for entry in pattern.entries:
        sub = None if entry.pattern is None else _compile_pattern(entry.pattern, compile_child)
        entries.append((compile_child(entry.key), entry.var, sub))
    return _ObjectMatcher(tuple(entries))


def _compile_destructuring(patterns: tuple, compile_child) -> _Destructuring:
    alternatives = tuple(_compile_pattern(pattern, compile_child) for pattern in patterns)
    names: set[str] = set()
    for pattern in patterns:
        names |= _pattern_names(pattern)
    return _Destructuring(alternatives, frozenset(names))


def _compile_var(node, compile_child) -> Evaluator:
    return _VarEval(node.name)


def _compile_bind(node, compile_child) -> Evaluator:
    return _BindEval(
        compile_child(node.source),
        _compile_destructuring(node.patterns, compile_child),
        compile_child(node.body),
    )


def _compile_reduce(node, compile_child) -> Evaluator:
    return _ReduceEval(
        compile_child(node.source),
        _compile_destructuring(node.patterns, compile_child),
        compile_child(node.init),
        compile_child(node.update),
    )


def _compile_foreach(node, compile_child) -> Evaluator:
    extract = None if node.extract is None else compile_child(node.extract)
    return _ForeachEval(
        compile_child(node.source),
        _compile_destructuring(node.patterns, compile_child),
        compile_child(node.init),
        compile_child(node.update),
        extract,
    )


# ----- generator control: label and break --------------------------------------------------
#
# ``label $name | body`` binds ``$name`` in the environment to a fresh signal object each time it is
# evaluated. ``break $name`` raises a Break carrying the signal it finds there. Only the label that
# owns the signal catches it, and it then ends its own stream; any other Break goes on unwinding.
# ``try`` and ``?`` catch JqError only, so a break passes through them. Label keys are tuples whose
# first item is not an identifier, so they cannot collide with a variable or a (name, arity) function.

_LABEL_KEY = "*label"


def _until_break(outputs: Iterator, signal: object) -> Iterator:
    """The outputs of a labelled body, ended by the break that carries ``signal``.

    Only the advance of ``outputs`` is inside the try block, so a Break raised by the consumer of
    an output is never caught here.
    """
    while True:
        try:
            item = next(outputs)
        except StopIteration:
            return
        except Break as found:
            if found.label is signal:
                return
            raise
        yield item


class _LabelEval(Evaluator):
    def __init__(self, name: str, body: Evaluator) -> None:
        self.key = (_LABEL_KEY, name)
        self.body = body

    def values(self, value, env, context):
        signal = object()
        return _until_break(self.body.values(value, {**env, self.key: signal}, context), signal)

    def paths(self, value, path, env, context):
        signal = object()
        return _until_break(self.body.paths(value, path, {**env, self.key: signal}, context), signal)


class _BreakEval(Evaluator):
    def __init__(self, name: str) -> None:
        self.key = (_LABEL_KEY, name)

    def values(self, value, env, context):
        raise Break(env[self.key])
        yield  # pragma: no cover - makes this a generator; the raise happens on first advance

    def paths(self, value, path, env, context):
        raise Break(env[self.key])
        yield  # pragma: no cover


def _compile_label(node, compile_child) -> Evaluator:
    return _LabelEval(node.name, compile_child(node.body))


def _compile_break(node, compile_child) -> Evaluator:
    return _BreakEval(node.name)


for _kind, _compiler in (
    (nodes.Identity, _compile_identity),
    (nodes.Recurse, _compile_recurse),
    (nodes.Literal, _compile_literal),
    (nodes.Index, _compile_index),
    (nodes.Slice, _compile_slice),
    (nodes.Iterate, _compile_iterate),
    (nodes.Pipe, _compile_pipe),
    (nodes.Comma, _compile_comma),
    (nodes.Call, _compile_call),
    (nodes.Def, _compile_def),
    (nodes.Array, _compile_array),
    (nodes.Object, _compile_object),
    (nodes.Format, _compile_format),
    (nodes.BinOp, _compile_binop),
    (nodes.Neg, _compile_neg),
    (nodes.And, _compile_and),
    (nodes.Or, _compile_or),
    (nodes.Alternative, _compile_alternative),
    (nodes.If, _compile_if),
    (nodes.Try, _compile_try),
    (nodes.Var, _compile_var),
    (nodes.Bind, _compile_bind),
    (nodes.Reduce, _compile_reduce),
    (nodes.Foreach, _compile_foreach),
    (nodes.Label, _compile_label),
    (nodes.Break, _compile_break),
):
    register_node(_kind, _compiler)
del _kind, _compiler


# ----- builtins ----------------------------------------------------------------------------


def _empty(value, args, context) -> Iterator[object]:
    return iter(())


register_builtin("empty", 0, _empty)
register_builtin(
    "recurse",
    0,
    lambda value, args, context: _descend(value),
    lambda value, path, args, context: _descend_paths(value, path),
)


def _not(value, args, context) -> Iterator[object]:
    yield not ops.truthy(value)


register_builtin("not", 0, _not)


def _select(value, args, context) -> Iterator[object]:
    conditions = args[0].values(value)
    while True:  # explicit next, not ``for``: see _each_then
        try:
            condition = next(conditions)
        except StopIteration:
            return
        if ops.truthy(condition):
            yield value


def _select_paths(value, path, args, context) -> Iterator[tuple]:
    conditions = args[0].values(value)
    while True:
        try:
            condition = next(conditions)
        except StopIteration:
            return
        if ops.truthy(condition):
            yield (path, value)


# Native rather than prelude: the jq definition needs ``if``, which a later story delivers.
register_builtin("select", 1, _select, _select_paths)


def _error_input(value, args, context) -> Iterator[object]:
    """``error``: raise the input, whatever its jq type, including null."""
    raise JqError(value)
    yield  # pragma: no cover - makes this a generator; the raise happens on first advance


def _error_message(value, args, context) -> Iterator[object]:
    """``error(msg)`` is ``msg | error``: each output of msg raises, so the first one is raised."""
    for message in args[0].values(value):
        raise JqError(message)
    return
    yield  # pragma: no cover - makes this a generator


register_builtin("error", 0, _error_input)
register_builtin("error", 1, _error_message)


# ----- conversion: values, JSON text, strings, numbers and booleans ------------------------
#
# Numbers written as text use the shared writer's double form (``literals=False``), so a number
# converted to text never carries its source literal.


def _tojson(value, args, context) -> Iterator[object]:
    yield jsonio.dumps(value, literals=False)


def _fromjson(value, args, context) -> Iterator[object]:
    if not isinstance(value, str):
        raise JqError(f"{describe(value)} only strings can be parsed")
    yield jsonio.parse_value(value)


def _tostring(value, args, context) -> Iterator[object]:
    yield value if isinstance(value, str) else jsonio.dumps(value, literals=False)


def _tonumber(value, args, context) -> Iterator[object]:
    if _is_number(value):
        yield value
        return
    number = jsonio.parse_number(value) if isinstance(value, str) else None
    if number is None:  # parse_number takes one complete numeric text, so padding and NUL fail
        raise JqError(f"{describe(value)} cannot be parsed as a number")
    yield number


_BOOLEAN_TEXT = {"true": True, "false": False}


def _toboolean(value, args, context) -> Iterator[object]:
    if isinstance(value, bool):
        yield value
        return
    if isinstance(value, str) and value in _BOOLEAN_TEXT:
        yield _BOOLEAN_TEXT[value]
        return
    raise JqError(f"{describe(value)} cannot be parsed as a boolean")


register_builtin("tojson", 0, _tojson)
register_builtin("fromjson", 0, _fromjson)
register_builtin("tostring", 0, _tostring)
register_builtin("tonumber", 0, _tonumber)
register_builtin("toboolean", 0, _toboolean)


# ----- generator builtins: loops, recursion and ranges -------------------------------------
#
# while, until, repeat, recurse/1,2 and range/2,3 are native. Their jq definitions recurse once per
# step, which would grow the Python stack with the length of the stream. The walks below keep an
# explicit stack of iterators instead, so a long stream costs heap, not stack. The other generator
# builtins are in the prelude, where the jq definitions give the exact edge behaviour.

_DONE = object()  # end-of-iterator sentinel for ``next(iterator, _DONE)``
_EMIT = "emit"
_STEP = "step"


def _walk(root, children: Callable) -> Iterator:
    """Pre-order walk: ``root``, then the walk of each child in order.

    ``children(item)`` returns a lazy iterator of child items. It is called only once the walk
    reaches ``item``, so nothing beyond the outputs the consumer takes is evaluated.
    """
    yield root
    stack = [children(root)]
    while stack:
        item = next(stack[-1], _DONE)
        if item is _DONE:
            stack.pop()
        else:
            yield item
            stack.append(children(item))


def _drive(root, events: Callable) -> Iterator:
    """Run the event tree of ``root``. ``events(item)`` yields ``(_EMIT, output)`` or
    ``(_STEP, item)``. A step runs the whole sub-tree of its item before the parent's next event."""
    stack = [events(root)]
    while stack:
        event = next(stack[-1], _DONE)
        if event is _DONE:
            stack.pop()
            continue
        kind, item = event
        if kind == _EMIT:
            yield item
        else:
            stack.append(events(item))


def _kept(outputs: Iterator, cond: Bound) -> Iterator:
    """``select(cond)`` over each output: an output is kept once for each truthy output of cond."""
    for item in outputs:
        for test in cond.values(item):
            if ops.truthy(test):
                yield item


def _kept_paths(pairs: Iterator, cond: Bound) -> Iterator:
    for path, item in pairs:
        for test in cond.values(item):
            if ops.truthy(test):
                yield (path, item)


def _recurse(value, args, context) -> Iterator[object]:
    return _walk(value, lambda item: args[0].values(item))


def _recurse_paths(value, path, args, context) -> Iterator[tuple]:
    return _walk((path, value), lambda pair: args[0].paths(pair[1], pair[0]))


def _recurse_if(value, args, context) -> Iterator[object]:
    return _walk(value, lambda item: _kept(args[0].values(item), args[1]))


def _recurse_if_paths(value, path, args, context) -> Iterator[tuple]:
    return _walk((path, value), lambda pair: _kept_paths(args[0].paths(pair[1], pair[0]), args[1]))


def _while_events(item, cond: Bound, update: Bound) -> Iterator:
    # ``if cond then ., (update | _while) else empty end``, one branch per output of cond
    for test in cond.values(item):
        if ops.truthy(test):
            yield (_EMIT, item)
            for nxt in update.values(item):
                yield (_STEP, nxt)


def _while(value, args, context) -> Iterator[object]:
    cond, update = args
    return _drive(value, lambda item: _while_events(item, cond, update))


def _until_events(item, cond: Bound, step: Bound) -> Iterator:
    # ``if cond then . else (next | _until) end``, one branch per output of cond
    for test in cond.values(item):
        if ops.truthy(test):
            yield (_EMIT, item)
        else:
            for nxt in step.values(item):
                yield (_STEP, nxt)


def _until(value, args, context) -> Iterator[object]:
    cond, step = args
    return _drive(value, lambda item: _until_events(item, cond, step))


def _repeat(value, args, context) -> Iterator[object]:
    # ``def _repeat: exp, _repeat;``: the outputs of exp on the same input, again and again
    while True:
        for item in args[0].values(value):
            yield item


def _last(value, args, context) -> Iterator[object]:
    found = _DONE
    for item in args[0].values(value):
        found = item
    if found is not _DONE:
        yield found


def _span(start, stop, step) -> Iterator:
    """Numbers from ``start`` by ``step``, while below ``stop`` (above it for a negative step).
    A zero step yields nothing."""
    current = start
    if step > 0:
        while current < stop:
            yield current
            current = current + step
    elif step < 0:
        while current > stop:
            yield current
            current = current + step


def _require_numbers(*bounds) -> None:
    if not all(_is_number(bound) for bound in bounds):
        raise JqError("Range bounds must be numeric")


def _range2(value, args, context) -> Iterator[object]:
    for start in args[0].values(value):  # earlier argument is the outer loop
        for stop in args[1].values(value):
            _require_numbers(start, stop)
            yield from _span(start, stop, 1)


def _range3(value, args, context) -> Iterator[object]:
    for start in args[0].values(value):
        for stop in args[1].values(value):
            for step in args[2].values(value):
                _require_numbers(start, stop, step)
                yield from _span(start, stop, step)


register_builtin("recurse", 1, _recurse, _recurse_paths)
register_builtin("recurse", 2, _recurse_if, _recurse_if_paths)
register_builtin("while", 2, _while)
register_builtin("until", 2, _until)
register_builtin("repeat", 1, _repeat)
register_builtin("last", 1, _last)
register_builtin("range", 2, _range2)
register_builtin("range", 3, _range3)


# ----- the jq-source prelude ---------------------------------------------------------------


def _called_names(node: object, found: set) -> None:
    """Collect every (name, arity) that a call node in ``node`` refers to, at any depth."""
    if isinstance(node, nodes.Call):
        found.add((node.name, len(node.args)))
    if is_dataclass(node) and not isinstance(node, type):
        for field in fields(node):
            _called_names(getattr(node, field.name), found)
    elif isinstance(node, (tuple, list)):
        for item in node:
            _called_names(item, found)


def _prelude_env(body: object) -> dict:
    """The environment of the prelude entries that ``body`` references, directly or through other
    prelude entries. Each entry is parsed and compiled here and nowhere else.

    The environment holds prelude entries only, so a prelude body never sees a user definition.
    Every closure shares this one dict, which is complete before any program runs.
    """
    referenced: dict[tuple[str, int], object] = {}
    pending: set = set()
    _called_names(body, pending)
    while pending:
        key = pending.pop()
        if key not in PRELUDE_SOURCES or key in referenced:
            continue
        (definition,) = parse_library(PRELUDE_SOURCES[key])
        referenced[key] = definition
        _called_names(definition.body, pending)
    env: dict = {}
    for key, definition in referenced.items():
        params = tuple((param.name, param.is_value) for param in definition.params)
        env[key] = _Closure(definition.name, params, _compile(definition.body), env)
    return env


# ----- programs ----------------------------------------------------------------------------


class Program:
    """A compiled program. ``run`` and ``paths`` are lazy; nothing runs until iterated.

    ``env`` is the program's outermost environment: the prelude entries the program references.
    """

    __slots__ = ("_root", "_env")

    def __init__(self, root: Evaluator, env: Mapping = EMPTY_ENV) -> None:
        self._root = root
        self._env = env

    def run(self, value: object, context: Context | None = None) -> Iterator[object]:
        """Lazy iterator of output values, in order."""
        return self._root.values(value, self._env, _context(context))

    def paths(self, value: object, context: Context | None = None) -> Iterator[tuple]:
        """Lazy iterator of ``(path, value)``; path is a list, or None when not a path."""
        for path, output in self._root.paths(value, (), self._env, _context(context)):
            yield (None if path is None else list(path), output)


def compile_program(source: str) -> Program:
    """Parse, check against the builtins and the prelude, and compile. Any failure raises
    CompileError."""
    try:
        tree = parse(source)
        check(tree, functions=(*_BUILTINS, *PRELUDE_SOURCES), variables=())
        env = _prelude_env(tree.body)
        return Program(_compile(tree.body), env)
    except RecursionError:
        raise CompileError("program is nested too deeply") from None
