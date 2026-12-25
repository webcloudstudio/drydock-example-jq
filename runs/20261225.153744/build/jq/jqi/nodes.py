"""AST node types produced by jqi.parser.

Every node is a frozen dataclass, so nodes compare by value. Fields are positional in the order
given here, and sequences are tuples. Static checks and the evaluator consume these nodes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Union

__all__ = [
    "Node", "Program", "Identity", "Recurse", "Literal", "Var", "Format", "Index", "Slice",
    "Iterate", "Pipe", "Comma", "Alternative", "And", "Or", "BinOp", "Neg", "Assign", "Array",
    "Object", "If", "Try", "Reduce", "Foreach", "Bind", "Label", "Break", "Call", "Def", "Param",
    "VarPattern", "ArrayPattern", "ObjectPattern", "ObjectPatternEntry", "Import",
]


@dataclass(frozen=True, slots=True)
class Program:
    """Top level. ``body`` is None when the program holds only definitions."""

    body: object
    imports: tuple = ()
    module: object = None


@dataclass(frozen=True, slots=True)
class Identity:
    """``.``"""


@dataclass(frozen=True, slots=True)
class Recurse:
    """``..``"""


@dataclass(frozen=True, slots=True)
class Literal:
    """A constant: null, boolean, number, string, or the ``$__loc__`` object."""

    value: object


@dataclass(frozen=True, slots=True)
class Var:
    """``$name``"""

    name: str


@dataclass(frozen=True, slots=True)
class Format:
    """``@name``"""

    name: str


@dataclass(frozen=True, slots=True)
class Index:
    """``.a``, ``.[k]``, ``."a"``; ``optional`` is the trailing ``?``."""

    target: object
    key: object
    optional: bool = False


@dataclass(frozen=True, slots=True)
class Slice:
    """``.[start:end]``; an omitted bound is ``Literal(None)``."""

    target: object
    start: object
    end: object
    optional: bool = False


@dataclass(frozen=True, slots=True)
class Iterate:
    """``.[]``"""

    target: object
    optional: bool = False


@dataclass(frozen=True, slots=True)
class Pipe:
    """``left | right``"""

    left: object
    right: object


@dataclass(frozen=True, slots=True)
class Comma:
    """``left, right``"""

    left: object
    right: object


@dataclass(frozen=True, slots=True)
class Alternative:
    """``left // right``"""

    left: object
    right: object


@dataclass(frozen=True, slots=True)
class And:
    """``left and right``"""

    left: object
    right: object


@dataclass(frozen=True, slots=True)
class Or:
    """``left or right``"""

    left: object
    right: object


@dataclass(frozen=True, slots=True)
class BinOp:
    """Arithmetic and comparison operators: ``+ - * / % == != < > <= >=``."""

    op: str
    left: object
    right: object


@dataclass(frozen=True, slots=True)
class Neg:
    """Unary minus."""

    operand: object


@dataclass(frozen=True, slots=True)
class Assign:
    """``= |= += -= *= /= %= //=``"""

    op: str
    target: object
    value: object


@dataclass(frozen=True, slots=True)
class Array:
    """``[body]``; ``body`` is None for ``[]``."""

    body: object


@dataclass(frozen=True, slots=True)
class Object:
    """``{...}``; each entry is ``(key, value)``. A None value is the string key shorthand."""

    entries: tuple


@dataclass(frozen=True, slots=True)
class If:
    """``if cond then then otherwise end``; ``elif`` nests. A missing ``else`` is ``Identity()``."""

    cond: object
    then: object
    otherwise: object


@dataclass(frozen=True, slots=True)
class Try:
    """``try body catch handler``, or ``body?`` when ``handler`` is None."""

    body: object
    handler: object = None


@dataclass(frozen=True, slots=True)
class Reduce:
    """``reduce source as patterns (init; update)``"""

    source: object
    patterns: tuple
    init: object
    update: object


@dataclass(frozen=True, slots=True)
class Foreach:
    """``foreach source as patterns (init; update[; extract])``"""

    source: object
    patterns: tuple
    init: object
    update: object
    extract: object = None


@dataclass(frozen=True, slots=True)
class Bind:
    """``source as patterns | body``"""

    source: object
    patterns: tuple
    body: object


@dataclass(frozen=True, slots=True)
class Label:
    """``label $name | body``"""

    name: str
    body: object


@dataclass(frozen=True, slots=True)
class Break:
    """``break $name``"""

    name: str


@dataclass(frozen=True, slots=True)
class Call:
    """``name(args; ...)``; ``args`` is a tuple of query nodes."""

    name: str
    args: tuple = ()


@dataclass(frozen=True, slots=True)
class Def:
    """``def name(params): body; rest``. ``rest`` is None for library definitions."""

    name: str
    params: tuple
    body: object
    rest: object


@dataclass(frozen=True, slots=True)
class Param:
    """A definition parameter. ``is_value`` is True for ``$name`` parameters."""

    name: str
    is_value: bool


@dataclass(frozen=True, slots=True)
class VarPattern:
    """``$name`` in a destructuring pattern."""

    name: str


@dataclass(frozen=True, slots=True)
class ArrayPattern:
    """``[p, ...]``"""

    items: tuple


@dataclass(frozen=True, slots=True)
class ObjectPattern:
    """``{...}``"""

    entries: tuple


@dataclass(frozen=True, slots=True)
class ObjectPatternEntry:
    """One ``{...}`` pattern entry. ``{$a}`` has ``var="a"`` and ``pattern=None``."""

    key: object
    var: object
    pattern: object


@dataclass(frozen=True, slots=True)
class Import:
    """``import path as alias`` (``is_data`` for ``$alias``) or ``include path``."""

    path: object
    alias: object
    is_data: bool
    metadata: object


Node = Union[
    Program, Identity, Recurse, Literal, Var, Format, Index, Slice, Iterate, Pipe, Comma,
    Alternative, And, Or, BinOp, Neg, Assign, Array, Object, If, Try, Reduce, Foreach, Bind,
    Label, Break, Call, Def, Param, VarPattern, ArrayPattern, ObjectPattern, ObjectPatternEntry,
    Import,
]
