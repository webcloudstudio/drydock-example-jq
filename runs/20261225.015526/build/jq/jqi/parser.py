"""Parse jq tokens into an abstract syntax tree (LANG-002), following upstream ``sources/parser.y``.

``parse`` tokenizes with ``jqi.lexer.tokenize`` and builds the tree with recursive descent: one
function per precedence level of ``parser.y``, lowest first. Lexical and syntactic failures raise
``jqi.errors.CompileError``. Nothing here reads the filesystem, including for ``import`` and
``include``.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import NoReturn, Union

from jqi.errors import CompileError
from jqi.lexer import Token, tokenize

__all__ = [
    "Alternative", "And", "Array", "Assign", "BinOp", "Bind", "Break", "Call", "Comma", "Format",
    "FuncDef", "Foreach", "Identity", "If", "Import", "Index", "Interpolation", "Iterate", "Label",
    "Literal", "Loc", "Module", "Negate", "Node", "Object", "ObjectEntry", "Or", "Pattern",
    "PatternArray", "PatternObject", "PatternEntry", "PatternVar", "Pipe", "Reduce", "Slice", "Try",
    "Var", "parse",
]


# --- tree shape ------------------------------------------------------------------------------
# Class and field names are the contract of FEATURE-Parser. Sequences are tuples.


@dataclass(frozen=True, slots=True)
class Identity:
    """``.``"""


@dataclass(frozen=True, slots=True)
class Literal:
    """A number (``JNum``), a string without interpolation, ``true``, ``false`` or ``null``."""

    value: object


@dataclass(frozen=True, slots=True)
class Interpolation:
    """A string with ``\\( )``. ``parts`` holds ``str`` text and nodes."""

    format: str
    parts: tuple[object, ...]


@dataclass(frozen=True, slots=True)
class Format:
    """A bare ``@name``."""

    name: str


@dataclass(frozen=True, slots=True)
class Pipe:
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class Comma:
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class Alternative:
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class And:
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class Or:
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class BinOp:
    op: str
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class Assign:
    op: str
    target: Node
    value: Node


@dataclass(frozen=True, slots=True)
class Negate:
    operand: Node


@dataclass(frozen=True, slots=True)
class Index:
    """``.a``, ``."a"``, ``.[k]`` and their suffix forms. ``optional`` is the ``?`` form."""

    target: Node
    key: Node
    optional: bool


@dataclass(frozen=True, slots=True)
class Slice:
    """``.[a:b]``. An omitted bound is ``None``."""

    target: Node
    start: Node | None
    end: Node | None
    optional: bool


@dataclass(frozen=True, slots=True)
class Iterate:
    """``.[]``"""

    target: Node
    optional: bool


@dataclass(frozen=True, slots=True)
class Try:
    """``try``, ``try-catch`` and ``Term?``. ``handler`` is ``None`` when absent."""

    body: Node
    handler: Node | None


@dataclass(frozen=True, slots=True)
class Call:
    name: str
    args: tuple[Node, ...]


@dataclass(frozen=True, slots=True)
class Var:
    """``$name``, without the ``$``."""

    name: str


@dataclass(frozen=True, slots=True)
class Loc:
    """``$__loc__``, with its one-based line."""

    line: int


@dataclass(frozen=True, slots=True)
class Array:
    """``[q]``; ``body`` is ``None`` for ``[]``."""

    body: Node | None


@dataclass(frozen=True, slots=True)
class ObjectEntry:
    key: Node
    value: Node | None


@dataclass(frozen=True, slots=True)
class Object:
    entries: tuple[ObjectEntry, ...]


@dataclass(frozen=True, slots=True)
class FuncDef:
    """``def``. Value parameters keep their leading ``$``. ``rest`` is the query it scopes over."""

    name: str
    params: tuple[str, ...]
    body: Node
    rest: Node


@dataclass(frozen=True, slots=True)
class PatternVar:
    name: str


@dataclass(frozen=True, slots=True)
class PatternArray:
    items: tuple[Pattern, ...]


@dataclass(frozen=True, slots=True)
class PatternEntry:
    """One object-pattern entry: ``key`` is a node, ``binding`` a name or ``None``."""

    key: Node
    binding: str | None
    pattern: Pattern | None


@dataclass(frozen=True, slots=True)
class PatternObject:
    entries: tuple[PatternEntry, ...]


Pattern = Union[PatternVar, PatternArray, PatternObject]


@dataclass(frozen=True, slots=True)
class Bind:
    """``E as P | q``. More than one pattern means ``?//``."""

    source: Node
    patterns: tuple[Pattern, ...]
    body: Node


@dataclass(frozen=True, slots=True)
class Reduce:
    source: Node
    patterns: tuple[Pattern, ...]
    init: Node
    update: Node


@dataclass(frozen=True, slots=True)
class Foreach:
    source: Node
    patterns: tuple[Pattern, ...]
    init: Node
    update: Node
    extract: Node | None


@dataclass(frozen=True, slots=True)
class If:
    """``if``. ``elif`` nests in ``otherwise``; ``None`` means identity."""

    cond: Node
    then: Node
    otherwise: Node | None


@dataclass(frozen=True, slots=True)
class Label:
    name: str
    body: Node


@dataclass(frozen=True, slots=True)
class Break:
    name: str


@dataclass(frozen=True, slots=True)
class Import:
    """One ``import`` or ``include`` directive."""

    path: str
    alias: str | None
    is_data: bool
    include: bool
    metadata: Node | None


@dataclass(frozen=True, slots=True)
class Module:
    """A program with a ``module`` directive or with imports."""

    metadata: Node | None
    imports: tuple[Import, ...]
    body: Node


Node = Union[
    Identity, Literal, Interpolation, Format, Pipe, Comma, Alternative, And, Or, BinOp, Assign,
    Negate, Index, Slice, Iterate, Try, Call, Var, Loc, Array, Object, FuncDef, Bind, Reduce,
    Foreach, If, Label, Break, Module,
]

# --- grammar ---------------------------------------------------------------------------------

_KEYWORDS = frozenset({
    "as", "import", "include", "module", "def", "if", "then", "else", "elif", "and", "or", "end",
    "reduce", "foreach", "try", "catch", "label", "break",
})
_ASSIGN_OPS = frozenset({"=", "|=", "+=", "-=", "*=", "/=", "%=", "//="})
_COMPARE_OPS = frozenset({"==", "!=", "<", ">", "<=", ">="})
_ADDITIVE_OPS = frozenset({"+", "-"})
_MULTIPLICATIVE_OPS = frozenset({"*", "/", "%"})
_BARE_IDENTS = {"true": True, "false": False, "null": None}
_EOF = "<end of program>"


def parse(source: str) -> Node:
    """Return the root node of ``source``. Any lexical or syntax failure raises ``CompileError``."""
    return _Parser(tokenize(source), len(source)).program()


class _Parser:
    def __init__(self, tokens: list[Token], end: int) -> None:
        self._tokens = tokens
        last_line = tokens[-1].line if tokens else 1
        self._eof = Token(_EOF, None, end, end, last_line)
        self._pos = 0

    # --- token access ---------------------------------------------------------------------

    def _peek(self, offset: int = 0) -> Token:
        index = self._pos + offset
        return self._tokens[index] if index < len(self._tokens) else self._eof

    def _kind(self, offset: int = 0) -> str:
        return self._peek(offset).kind

    def _advance(self) -> Token:
        token = self._peek()
        self._pos += 1
        return token

    def _expect(self, kind: str) -> Token:
        if self._kind() != kind:
            self._fail(f"expected {kind!r} but found {self._describe()}")
        return self._advance()

    def _at_string(self, offset: int = 0) -> bool:
        if self._kind(offset) == "QQSTRING_START":
            return True
        return self._kind(offset) == "FORMAT" and self._kind(offset + 1) == "QQSTRING_START"

    def _describe(self) -> str:
        token = self._peek()
        return "end of program" if token.kind == _EOF else repr(token.kind)

    def _fail(self, message: str) -> NoReturn:
        raise CompileError(f"syntax error at line {self._peek().line}: {message}")

    # --- program and module ---------------------------------------------------------------

    def program(self) -> Node:
        metadata: Node | None = None
        has_module = False
        if self._kind() == "module":
            self._advance()
            metadata = _check_metadata(self._query(), "module")
            self._expect(";")
            has_module = True
        imports: list[Import] = []
        while self._kind() in ("import", "include"):
            imports.append(self._import())
        body = self._query()
        if self._kind() != _EOF:
            self._fail(f"unexpected {self._describe()}")
        if not has_module and not imports:
            return body
        return Module(metadata, tuple(imports), body)

    def _import(self) -> Import:
        keyword = self._advance().kind
        if not self._at_string():
            self._fail("import path must be a string")
        path = self._string()
        if not (isinstance(path, Literal) and isinstance(path.value, str)):
            self._fail("import path must be constant")
        alias: str | None = None
        is_data = False
        if keyword == "import":
            self._expect("as")
            if self._kind() == "BINDING":
                is_data = True
                alias = self._advance().value
            else:
                alias = self._expect("IDENT").value
        metadata: Node | None = None
        if self._kind() != ";":
            metadata = _check_metadata(self._query(), "import")
        self._expect(";")
        return Import(path.value, alias, is_data, keyword == "include", metadata)

    # --- query: def, label, as, comma, pipe -----------------------------------------------

    def _query(self) -> Node:
        left = self._comma()
        if self._kind() == "|":
            self._advance()
            return Pipe(left, self._query())
        return left

    def _comma(self) -> Node:
        left = self._query_term()
        while self._kind() == ",":
            self._advance()
            left = Comma(left, self._query_term())
        return left

    def _query_term(self) -> Node:
        kind = self._kind()
        if kind == "def":
            return self._funcdef()
        if kind == "label":
            self._advance()
            name = self._expect("BINDING").value
            self._expect("|")
            return Label(name, self._query())
        source = self._alt()
        if self._kind() == "as":
            self._advance()
            patterns = self._patterns()
            self._expect("|")
            return Bind(source, patterns, self._query())
        return source

    def _funcdef(self) -> Node:
        self._expect("def")
        name = self._expect("IDENT").value
        params: list[str] = []
        if self._kind() == "(":
            self._advance()
            params.append(self._param())
            while self._kind() == ";":
                self._advance()
                params.append(self._param())
            self._expect(")")
        self._expect(":")
        body = self._query()
        self._expect(";")
        return FuncDef(name, tuple(params), body, self._query())

    def _param(self) -> str:
        if self._kind() == "BINDING":
            return "$" + self._advance().value
        return self._expect("IDENT").value

    # --- expression: operators, lowest precedence first -----------------------------------

    def _alt(self) -> Node:
        left = self._assign()
        if self._kind() == "//":
            self._advance()
            return Alternative(left, self._alt())
        return left

    def _assign(self) -> Node:
        left = self._or()
        if self._kind() in _ASSIGN_OPS:
            op = self._advance().kind
            value = self._or()
            if self._kind() in _ASSIGN_OPS:
                self._fail("assignment operators do not associate")
            return Assign(op, left, value)
        return left

    def _or(self) -> Node:
        left = self._and()
        while self._kind() == "or":
            self._advance()
            left = Or(left, self._and())
        return left

    def _and(self) -> Node:
        left = self._compare()
        while self._kind() == "and":
            self._advance()
            left = And(left, self._compare())
        return left

    def _compare(self) -> Node:
        left = self._additive()
        if self._kind() in _COMPARE_OPS:
            op = self._advance().kind
            left = BinOp(op, left, self._additive())
            if self._kind() in _COMPARE_OPS:
                self._fail("comparison operators do not associate")
        return left

    def _additive(self) -> Node:
        left = self._multiplicative()
        while self._kind() in _ADDITIVE_OPS:
            op = self._advance().kind
            left = BinOp(op, left, self._multiplicative())
        return left

    def _multiplicative(self) -> Node:
        left = self._unary()
        while self._kind() in _MULTIPLICATIVE_OPS:
            op = self._advance().kind
            left = BinOp(op, left, self._unary())
        return left

    def _unary(self) -> Node:
        if self._kind() == "-":
            self._advance()
            return Negate(self._unary())
        return self._postfix()

    # --- terms and suffixes ---------------------------------------------------------------

    def _postfix(self) -> Node:
        node, suffix = self._primary()
        while True:
            kind = self._kind()
            if kind == "FIELD":
                node = Index(node, Literal(self._advance().value), False)
                suffix = True
            elif kind == "." and self._kind(1) == "[":
                self._advance()
                node = self._bracket(node)
                suffix = True
            elif kind == "." and self._at_string(1):
                self._advance()
                node = Index(node, self._string(), False)
                suffix = True
            elif kind == "[":
                node = self._bracket(node)
                suffix = True
            elif kind == "?":
                self._advance()
                # After a suffix, ``?`` marks that suffix optional; otherwise it is ``Term?``.
                node = replace(node, optional=True) if suffix else Try(node, None)
                suffix = False
            else:
                return node

    def _bracket(self, target: Node) -> Node:
        self._expect("[")
        if self._kind() == "]":
            self._advance()
            return Iterate(target, False)
        if self._kind() == ":":
            self._advance()
            end = self._query()
            self._expect("]")
            return Slice(target, None, end, False)
        start = self._query()
        if self._kind() == ":":
            self._advance()
            end = None if self._kind() == "]" else self._query()
            self._expect("]")
            return Slice(target, start, end, False)
        self._expect("]")
        return Index(target, start, False)

    def _primary(self) -> tuple[Node, bool]:
        """Return a term and whether it is a suffix form (which ``?`` can make optional)."""
        token = self._peek()
        kind = token.kind
        if kind == ".":
            self._advance()
            if self._at_string():
                return Index(Identity(), self._string(), False), True
            return Identity(), False
        if kind == "..":
            self._advance()
            return Call("recurse", ()), False
        if kind == "FIELD":
            self._advance()
            return Index(Identity(), Literal(token.value), False), True
        if kind == "LITERAL":
            self._advance()
            return Literal(token.value), False
        if self._at_string():
            return self._string(), False
        if kind == "FORMAT":
            self._advance()
            return Format(token.value), False
        if kind == "(":
            self._advance()
            inner = self._query()
            self._expect(")")
            return inner, False
        if kind == "[":
            self._advance()
            if self._kind() == "]":
                self._advance()
                return Array(None), False
            body = self._query()
            self._expect("]")
            return Array(body), False
        if kind == "{":
            return self._object(), False
        if kind == "reduce":
            return self._reduce(), False
        if kind == "foreach":
            return self._foreach(), False
        if kind == "if":
            return self._if(), False
        if kind == "try":
            self._advance()
            body = self._unary()
            handler = None
            if self._kind() == "catch":
                self._advance()
                handler = self._unary()
            return Try(body, handler), False
        if kind == "BINDING":
            self._advance()
            return Var(token.value), False
        if kind == "$__loc__":
            self._advance()
            return Loc(token.line), False
        if kind == "IDENT":
            return self._ident(), False
        if kind == "break":
            self._advance()
            return Break(self._expect("BINDING").value), False
        self._fail(f"unexpected {self._describe()}")

    def _ident(self) -> Node:
        name = self._advance().value
        if self._kind() == "(":
            self._advance()
            args = [self._query()]
            while self._kind() == ";":
                self._advance()
                args.append(self._query())
            self._expect(")")
            return Call(name, tuple(args))
        if name in _BARE_IDENTS:
            return Literal(_BARE_IDENTS[name])
        return Call(name, ())

    def _reduce(self) -> Node:
        self._expect("reduce")
        source = self._alt()
        self._expect("as")
        patterns = self._patterns()
        self._expect("(")
        init = self._query()
        self._expect(";")
        update = self._query()
        self._expect(")")
        return Reduce(source, patterns, init, update)

    def _foreach(self) -> Node:
        self._expect("foreach")
        source = self._alt()
        self._expect("as")
        patterns = self._patterns()
        self._expect("(")
        init = self._query()
        self._expect(";")
        update = self._query()
        extract: Node | None = None
        if self._kind() == ";":
            self._advance()
            extract = self._query()
        self._expect(")")
        return Foreach(source, patterns, init, update, extract)

    def _if(self) -> Node:
        self._expect("if")
        cond = self._query()
        self._expect("then")
        then = self._query()
        return If(cond, then, self._else_body())

    def _else_body(self) -> Node | None:
        kind = self._kind()
        if kind == "elif":
            self._advance()
            cond = self._query()
            self._expect("then")
            then = self._query()
            return If(cond, then, self._else_body())
        if kind == "else":
            self._advance()
            body = self._query()
            self._expect("end")
            return body
        if kind == "end":
            self._advance()
            return None
        self._fail(f"expected 'elif', 'else' or 'end' but found {self._describe()}")

    # --- strings --------------------------------------------------------------------------

    def _string(self) -> Node:
        fmt = "text"
        if self._kind() == "FORMAT":
            fmt = self._advance().value
        self._expect("QQSTRING_START")
        parts: list[object] = []
        while self._kind() != "QQSTRING_END":
            kind = self._kind()
            if kind == "QQSTRING_TEXT":
                text = self._advance().value
                if parts and isinstance(parts[-1], str):
                    parts[-1] += text
                else:
                    parts.append(text)
            elif kind == "QQSTRING_INTERP_START":
                self._advance()
                parts.append(self._query())
                self._expect("QQSTRING_INTERP_END")
            else:
                self._fail(f"unexpected {self._describe()} in string")
        self._advance()
        if all(isinstance(part, str) for part in parts):
            return Literal("".join(parts))  # type: ignore[arg-type]
        return Interpolation(fmt, tuple(parts))

    # --- objects --------------------------------------------------------------------------

    def _object(self) -> Node:
        self._expect("{")
        entries: list[ObjectEntry] = []
        while self._kind() != "}":
            entries.append(self._dict_pair())
            if self._kind() != ",":
                break
            self._advance()
        self._expect("}")
        return Object(tuple(entries))

    def _dict_pair(self) -> ObjectEntry:
        token = self._peek()
        kind = token.kind
        if kind == "IDENT" or kind in _KEYWORDS:
            self._advance()
            key = Literal(token.value if kind == "IDENT" else kind)
            return ObjectEntry(key, self._optional_value())
        if self._at_string():
            key = self._string()
            return ObjectEntry(key, self._optional_value())
        if kind == "BINDING":
            self._advance()
            if self._kind() == ":":
                self._advance()
                return ObjectEntry(Var(token.value), self._dict_expr())
            return ObjectEntry(Literal(token.value), Var(token.value))
        if kind == "$__loc__":
            self._advance()
            return ObjectEntry(Literal("__loc__"), Loc(token.line))
        if kind == "(":
            self._advance()
            key = self._query()
            self._expect(")")
            self._expect(":")
            return ObjectEntry(key, self._dict_expr())
        self._fail(f"unexpected {self._describe()} in object")

    def _optional_value(self) -> Node | None:
        """A colon and value, or none: ``{a}`` indexes the input by the key."""
        if self._kind() == ":":
            self._advance()
            return self._dict_expr()
        return None

    def _dict_expr(self) -> Node:
        left = self._alt()
        if self._kind() == "|":
            self._advance()
            return Pipe(left, self._dict_expr())
        return left

    # --- destructuring patterns -----------------------------------------------------------

    def _patterns(self) -> tuple[Pattern, ...]:
        patterns = [self._pattern()]
        while self._kind() == "?//":
            self._advance()
            patterns.append(self._pattern())
        return tuple(patterns)

    def _pattern(self) -> Pattern:
        kind = self._kind()
        if kind == "BINDING":
            return PatternVar(self._advance().value)
        if kind == "[":
            self._advance()
            items = [self._pattern()]
            while self._kind() == ",":
                self._advance()
                items.append(self._pattern())
            self._expect("]")
            return PatternArray(tuple(items))
        if kind == "{":
            self._advance()
            entries = [self._object_pattern_entry()]
            while self._kind() == ",":
                self._advance()
                entries.append(self._object_pattern_entry())
            self._expect("}")
            return PatternObject(tuple(entries))
        self._fail(f"expected a pattern but found {self._describe()}")

    def _object_pattern_entry(self) -> PatternEntry:
        token = self._peek()
        kind = token.kind
        if kind == "BINDING":
            self._advance()
            if self._kind() == ":":
                self._advance()
                return PatternEntry(Literal(token.value), token.value, self._pattern())
            return PatternEntry(Literal(token.value), token.value, None)
        if kind == "IDENT" or kind in _KEYWORDS:
            self._advance()
            self._expect(":")
            return PatternEntry(Literal(token.value if kind == "IDENT" else kind), None, self._pattern())
        if self._at_string():
            key = self._string()
            self._expect(":")
            return PatternEntry(key, None, self._pattern())
        if kind == "(":
            self._advance()
            key = self._query()
            self._expect(")")
            self._expect(":")
            return PatternEntry(key, None, self._pattern())
        self._fail(f"expected an object pattern key but found {self._describe()}")


# --- module metadata -------------------------------------------------------------------------


def _check_metadata(node: Node, what: str) -> Node:
    """``module`` and ``import`` metadata must be a constant object."""
    if not _is_constant(node):
        raise CompileError(f"{what} metadata must be constant")
    if not isinstance(node, Object):
        raise CompileError(f"{what} metadata must be an object")
    return node


def _is_constant(node: Node) -> bool:
    """A literal, ``[]``, or an object or operator expression built only from constants."""
    if isinstance(node, Literal):
        return True
    if isinstance(node, Array):
        return node.body is None
    if isinstance(node, Object):
        return all(
            entry.value is not None and _is_constant(entry.key) and _is_constant(entry.value)
            for entry in node.entries
        )
    if isinstance(node, (BinOp, And, Or, Alternative)):
        return _is_constant(node.left) and _is_constant(node.right)
    if isinstance(node, Negate):
        return _is_constant(node.operand)
    return False
