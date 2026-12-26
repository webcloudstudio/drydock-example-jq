"""Syntax tree for jq programs.

The parser builds these nodes and does not resolve names. Evaluation of each node kind is added
by later stories; a node without an evaluation is rejected at compile time by the evaluator.

Nodes are immutable dataclasses, so two trees compare equal when they are structurally equal.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional, Union


class Node:
    """Base class of every syntax-tree node."""


# --------------------------------------------------------------------------------------------
# Terms
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Identity(Node):
    """``.``"""


@dataclass(frozen=True)
class Recurse(Node):
    """``..``"""


@dataclass(frozen=True)
class Literal(Node):
    """``null``, ``true``, ``false`` or a number literal. ``value`` is the Python value."""

    value: Any


@dataclass(frozen=True)
class Str(Node):
    """A string literal. ``parts`` holds ``str`` text and interpolated ``Node`` queries.

    ``format`` is the ``@name`` prefix, or ``None``.
    """

    parts: tuple[Union[str, Node], ...]
    format: Optional[str] = None


@dataclass(frozen=True)
class Format(Node):
    """A bare format filter such as ``@base64``."""

    name: str


@dataclass(frozen=True)
class Index(Node):
    """``target[key]``, ``target.name`` and ``target."name"``. ``key`` is a query."""

    target: Node
    key: Node


@dataclass(frozen=True)
class Slice(Node):
    """``target[start:end]``. Either bound may be absent."""

    target: Node
    start: Optional[Node]
    end: Optional[Node]


@dataclass(frozen=True)
class Iterate(Node):
    """``target[]``"""

    target: Node


@dataclass(frozen=True)
class Try(Node):
    """``try body catch handler``, or ``body?`` when ``handler`` is ``None``."""

    body: Node
    handler: Optional[Node]


@dataclass(frozen=True)
class Negate(Node):
    """Unary minus applied to a term."""

    operand: Node


@dataclass(frozen=True)
class Array(Node):
    """``[query]``; ``body`` is ``None`` for ``[]``."""

    body: Optional[Node]


@dataclass(frozen=True)
class ObjectEntry(Node):
    key: Node
    value: Node


@dataclass(frozen=True)
class Object(Node):
    """``{key: value, ...}``"""

    entries: tuple[ObjectEntry, ...]


@dataclass(frozen=True)
class Call(Node):
    """A named function call. ``args`` are queries separated by ``;`` in the source."""

    name: str
    args: tuple[Node, ...]


@dataclass(frozen=True)
class Variable(Node):
    """``$name``"""

    name: str


@dataclass(frozen=True)
class ConsumeVariable(Node):
    """``$$$$name``: a private builtin form that reads ``$name`` and sets it to null."""

    name: str


@dataclass(frozen=True)
class Location(Node):
    """``$__loc__``. ``line`` is the one-based line of the program on which it occurs."""

    line: int = 1


@dataclass(frozen=True)
class Break(Node):
    """``break $label``"""

    label: str


# --------------------------------------------------------------------------------------------
# Operators and control
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Pipe(Node):
    left: Node
    right: Node


@dataclass(frozen=True)
class Comma(Node):
    left: Node
    right: Node


@dataclass(frozen=True)
class Binary(Node):
    """A binary operator. ``op`` is one of ``//``, ``or``, ``and``, a comparison, ``+ - * / %``."""

    op: str
    left: Node
    right: Node


@dataclass(frozen=True)
class Assign(Node):
    """An assignment: ``=``, ``|=``, ``+=``, ``-=``, ``*=``, ``/=``, ``%=`` or ``//=``."""

    op: str
    left: Node
    right: Node


@dataclass(frozen=True)
class Bind(Node):
    """``source as PATTERNS | body``. ``patterns`` has one entry per ``?//`` alternative."""

    source: Node
    patterns: tuple[Pattern, ...]
    body: Node


@dataclass(frozen=True)
class Label(Node):
    """``label $name | body``"""

    name: str
    body: Node


@dataclass(frozen=True)
class Reduce(Node):
    source: Node
    patterns: tuple[Pattern, ...]
    init: Node
    update: Node


@dataclass(frozen=True)
class Foreach(Node):
    source: Node
    patterns: tuple[Pattern, ...]
    init: Node
    update: Node
    extract: Optional[Node]


@dataclass(frozen=True)
class If(Node):
    """``if cond then body else otherwise end``. ``otherwise`` is ``None`` when omitted."""

    cond: Node
    then: Node
    otherwise: Optional[Node]


@dataclass(frozen=True)
class Param(Node):
    """A function parameter. ``binding`` is true for ``$name`` parameters."""

    name: str
    binding: bool


@dataclass(frozen=True)
class Def(Node):
    """``def name(params): body; rest``"""

    name: str
    params: tuple[Param, ...]
    body: Node
    rest: Node


# --------------------------------------------------------------------------------------------
# Destructuring patterns
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class PVariable(Node):
    name: str


@dataclass(frozen=True)
class PArray(Node):
    items: tuple[Pattern, ...]


@dataclass(frozen=True)
class PObjectEntry(Node):
    """One object-pattern entry. ``key`` is an expression; ``variable`` binds the field's value."""

    key: Node
    variable: Optional[str]
    pattern: Optional[Pattern]


@dataclass(frozen=True)
class PObject(Node):
    entries: tuple[PObjectEntry, ...]


Pattern = Union[PVariable, PArray, PObject]


# --------------------------------------------------------------------------------------------
# Modules and the whole program
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Module(Node):
    """``module METADATA;``. ``metadata`` is a constant object."""

    metadata: Node


@dataclass(frozen=True)
class Import(Node):
    """``import "path" as name [METADATA];`` or ``include "path" [METADATA];``."""

    path: str
    name: Optional[str]
    is_include: bool
    binding: bool
    metadata: Optional[Node]


@dataclass(frozen=True)
class Program(Node):
    """A whole program. ``body`` is the main query; a defs-only program has identity as body."""

    module: Optional[Module]
    imports: tuple[Import, ...]
    body: Node
