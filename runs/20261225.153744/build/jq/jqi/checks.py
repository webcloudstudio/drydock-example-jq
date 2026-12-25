"""Static checks for parsed jq programs (jqi.checks.check).

``check`` runs after ``jqi.parser.parse`` and before evaluation. It rejects a program that parses
but is statically invalid:

- a variable, function (by name and arity) or label that is not visible where it is used;
- a constant object key that is not a string, in construction and in patterns;
- module metadata that is not a constant object; every import and include directive is rejected,
  after its path and metadata are checked.

Scope follows the feature specification. A function is visible in its own body and in the rest of
its definition. A parameter is a zero-arity function in the body, and a ``$`` parameter is also a
variable there. Variables bound by a pattern are visible in the ``as`` body, or in ``update`` and
``extract``; they are never visible in the source, ``init`` or pattern keys. Labels have their own
namespace, and a function body sees the labels in scope where it is defined.

Constant folding decides which expressions are constant. Division or remainder by zero does not
fold, so it stays a run-time error. The check never opens a file.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable

from jqi.lexer import CompileError
from jqi.nodes import (
    Alternative, And, Array, ArrayPattern, Assign, BinOp, Bind, Break, Call, Comma, Def, Format,
    Foreach, Identity, If, Index, Iterate, Label, Literal, Neg, Object, ObjectPattern,
    ObjectPatternEntry, Or, Pipe, Program, Recurse, Reduce, Slice, Try, Var, VarPattern,
)

__all__ = ["check"]

_NOT_CONSTANT = object()  # sentinel: an expression that does not fold
_COMPARISONS = frozenset({"==", "!=", "<", ">", "<=", ">="})


@dataclass(frozen=True, slots=True)
class _Scope:
    """What is visible at one point of the program: (name, arity) pairs, variables and labels."""

    functions: frozenset
    variables: frozenset
    labels: frozenset

    def with_functions(self, pairs: frozenset) -> "_Scope":
        return _Scope(self.functions | pairs, self.variables, self.labels)

    def with_variables(self, names: frozenset) -> "_Scope":
        return _Scope(self.functions, self.variables | names, self.labels)

    def with_label(self, name: str) -> "_Scope":
        return _Scope(self.functions, self.variables, self.labels | {name})


def check(
    program: Program,
    functions: Iterable[tuple[str, int]] = frozenset(),
    variables: Iterable[str] = frozenset(),
) -> None:
    """Raise CompileError if ``program`` is statically invalid; return None otherwise.

    ``functions`` holds the known builtins as (name, arity) pairs. ``variables`` holds the global
    variable names without ``$``. The caller supplies both, so later stages add builtins here.
    """
    scope = _Scope(frozenset(functions), frozenset(variables), frozenset())
    try:
        _check_directives(program)
        if program.body is None:
            raise CompileError("program has no main expression")
        _walk(program.body, scope)
    except RecursionError:
        raise CompileError("program is nested too deeply") from None


# ----- module and import directives --------------------------------------------------------


def _check_directives(program: Program) -> None:
    if program.module is not None:
        _require_constant_object(program.module, "module")
    for directive in program.imports:
        if not isinstance(_fold(directive.path), str):
            raise CompileError("import path must be a constant string")
        if directive.metadata is not None:
            _require_constant_object(directive.metadata, "import")
        # The front end accepts a module loader's syntax but never loads a module or data file.
        raise CompileError("import and include directives are not supported")


def _require_constant_object(node: object, what: str) -> None:
    if not isinstance(_fold(node), dict):
        raise CompileError(f"{what} metadata must be a constant object")


# ----- scope walk --------------------------------------------------------------------------


def _walk(node: object, scope: _Scope) -> None:
    if isinstance(node, (Identity, Recurse, Literal, Format)):
        return
    if isinstance(node, Var):
        if node.name not in scope.variables:
            raise CompileError(f"variable ${node.name} is not defined")
        return
    if isinstance(node, Call):
        if (node.name, len(node.args)) not in scope.functions:
            raise CompileError(f"function {node.name}/{len(node.args)} is not defined")
        for arg in node.args:
            _walk(arg, scope)
        return
    if isinstance(node, Break):
        if node.name not in scope.labels:
            raise CompileError(f"label ${node.name} is not defined")
        return
    if isinstance(node, Def):
        _walk_def(node, scope)
        return
    if isinstance(node, Label):
        _walk(node.body, scope.with_label(node.name))
        return
    if isinstance(node, Bind):
        _walk(node.source, scope)
        names = _bind_patterns(node.patterns, scope)
        _walk(node.body, scope.with_variables(names))
        return
    if isinstance(node, Reduce):
        _walk(node.source, scope)
        _walk(node.init, scope)
        inner = scope.with_variables(_bind_patterns(node.patterns, scope))
        _walk(node.update, inner)
        return
    if isinstance(node, Foreach):
        _walk(node.source, scope)
        _walk(node.init, scope)
        inner = scope.with_variables(_bind_patterns(node.patterns, scope))
        _walk(node.update, inner)
        if node.extract is not None:
            _walk(node.extract, inner)
        return
    if isinstance(node, Object):
        for key, value in node.entries:
            _walk_key(key, scope)
            if value is not None:
                _walk(value, scope)
        return
    if isinstance(node, Array):
        if node.body is not None:
            _walk(node.body, scope)
        return
    if isinstance(node, Index):
        _walk(node.target, scope)
        _walk(node.key, scope)
        return
    if isinstance(node, Slice):
        _walk(node.target, scope)
        _walk(node.start, scope)
        _walk(node.end, scope)
        return
    if isinstance(node, Iterate):
        _walk(node.target, scope)
        return
    if isinstance(node, Assign):
        _walk(node.target, scope)
        _walk(node.value, scope)
        return
    if isinstance(node, (Pipe, Comma, Alternative, And, Or, BinOp)):
        _walk(node.left, scope)
        _walk(node.right, scope)
        return
    if isinstance(node, Neg):
        _walk(node.operand, scope)
        return
    if isinstance(node, If):
        _walk(node.cond, scope)
        _walk(node.then, scope)
        _walk(node.otherwise, scope)
        return
    if isinstance(node, Try):
        _walk(node.body, scope)
        if node.handler is not None:
            _walk(node.handler, scope)
        return
    raise AssertionError(f"unknown node {type(node).__name__}")  # pragma: no cover


def _walk_def(node: Def, scope: _Scope) -> None:
    # The definition is visible in its own body (recursion) and in its rest.
    defined = frozenset({(node.name, len(node.params))})
    params = frozenset((param.name, 0) for param in node.params)
    value_params = frozenset(param.name for param in node.params if param.is_value)
    body_scope = scope.with_functions(defined).with_functions(params).with_variables(value_params)
    _walk(node.body, body_scope)
    if node.rest is not None:
        _walk(node.rest, scope.with_functions(defined))


def _walk_key(key: object, scope: _Scope) -> None:
    """An object key or a pattern key: an expression in the outer scope, string if constant."""
    _walk(key, scope)
    value = _fold(key)
    if value is not _NOT_CONSTANT and not isinstance(value, str):
        raise CompileError("cannot use a non-string constant as object key")


def _bind_patterns(patterns: tuple, scope: _Scope) -> frozenset:
    """Check the key expressions of every alternative and return all variables they bind."""
    names: set[str] = set()
    for pattern in patterns:
        names |= _bind_pattern(pattern, scope)
    return frozenset(names)


def _bind_pattern(pattern: object, scope: _Scope) -> set[str]:
    if isinstance(pattern, VarPattern):
        return {pattern.name}
    if isinstance(pattern, ArrayPattern):
        names: set[str] = set()
        for item in pattern.items:
            names |= _bind_pattern(item, scope)
        return names
    if isinstance(pattern, ObjectPattern):
        names = set()
        for entry in pattern.entries:
            assert isinstance(entry, ObjectPatternEntry)
            _walk_key(entry.key, scope)
            if entry.var is not None:
                names.add(entry.var)
            if entry.pattern is not None:
                names |= _bind_pattern(entry.pattern, scope)
        return names
    raise AssertionError(f"unknown pattern {type(pattern).__name__}")  # pragma: no cover


# ----- constant folding --------------------------------------------------------------------
#
# _fold returns the constant value of an expression, or _NOT_CONSTANT. Constant values are None,
# bool, number, str, list (only ``[]``) and dict (an object with constant string keys).


def _fold(node: object) -> object:
    if isinstance(node, Literal):
        return node.value
    if isinstance(node, Array):
        return [] if node.body is None else _NOT_CONSTANT
    if isinstance(node, Object):
        return _fold_object(node)
    if isinstance(node, BinOp):
        left = _fold(node.left)
        right = _fold(node.right)
        if left is _NOT_CONSTANT or right is _NOT_CONSTANT:
            return _NOT_CONSTANT
        return _fold_binop(node.op, left, right)
    return _NOT_CONSTANT  # including Neg, which is never constant


def _fold_object(node: Object) -> object:
    result: dict = {}
    constant = True
    for key, value in node.entries:
        key_value = _fold(key)
        if key_value is _NOT_CONSTANT:
            constant = False
            continue
        if not isinstance(key_value, str):
            raise CompileError("cannot use a non-string constant as object key")
        if value is None:  # the ``{name}`` shorthand reads the input, so it is not constant
            constant = False
            continue
        item = _fold(value)
        if item is _NOT_CONSTANT:
            constant = False
            continue
        result[key_value] = item
    return result if constant else _NOT_CONSTANT


def _fold_binop(op: str, left: object, right: object) -> object:
    if op in _COMPARISONS:
        return _fold_comparison(op, left, right)
    if op == "+" and isinstance(left, str) and isinstance(right, str):
        return left + right
    if not (_is_number(left) and _is_number(right)):
        return _NOT_CONSTANT
    if op == "+":
        return left + right
    if op == "-":
        return left - right
    if op == "*":
        return left * right
    if op == "/":
        return _NOT_CONSTANT if right == 0 else left / right
    if op == "%":
        if not (math.isfinite(left) and math.isfinite(right)):
            return _NOT_CONSTANT
        dividend, divisor = int(left), int(right)
        if divisor == 0:
            return _NOT_CONSTANT
        remainder = abs(dividend) % abs(divisor)
        return float(-remainder if dividend < 0 else remainder)
    return _NOT_CONSTANT  # pragma: no cover - the parser only builds the operators above


def _fold_comparison(op: str, left: object, right: object) -> bool:
    if op == "==":
        return _equal(left, right)
    if op == "!=":
        return not _equal(left, right)
    order = _order(left, right)
    if op == "<":
        return order < 0
    if op == ">":
        return order > 0
    if op == "<=":
        return order <= 0
    return order >= 0


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _rank(value: object) -> int:
    """jq's type order: null, false, true, number, string, array, object."""
    if value is None:
        return 0
    if isinstance(value, bool):
        return 2 if value else 1
    if _is_number(value):
        return 3
    if isinstance(value, str):
        return 4
    if isinstance(value, list):
        return 5
    return 6


def _order(a: object, b: object) -> int:
    """-1, 0 or 1. NaN orders below every number, and two NaNs order equal."""
    rank_a, rank_b = _rank(a), _rank(b)
    if rank_a != rank_b:
        return (rank_a > rank_b) - (rank_a < rank_b)
    if rank_a == 3:
        nan_a, nan_b = math.isnan(a), math.isnan(b)
        if nan_a or nan_b:
            return (not nan_a) - (not nan_b)
        return (a > b) - (a < b)
    if rank_a == 4:
        return (a > b) - (a < b)
    if rank_a == 5:
        for x, y in zip(a, b):
            order = _order(x, y)
            if order:
                return order
        return (len(a) > len(b)) - (len(a) < len(b))
    if rank_a == 6:
        keys_a, keys_b = sorted(a), sorted(b)
        order = _order(keys_a, keys_b)
        if order:
            return order
        for key in keys_a:
            order = _order(a[key], b[key])
            if order:
                return order
    return 0


def _equal(a: object, b: object) -> bool:
    """Structural equality. Object key order is ignored, and NaN equals nothing."""
    if _rank(a) != _rank(b):
        return False
    if _is_number(a):
        return a == b
    if isinstance(a, list):
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_equal(a[key], b[key]) for key in a)
    return a == b
