"""Parser for jq programs (jqi.parser.parse and jqi.parser.parse_library).

A recursive-descent parser that follows the grammar and precedence of sources/parser.y. From the
lowest precedence to the highest:

    |          right associative; the body of ``as``, ``label`` and ``def`` takes all of it
    ,          left associative
    //         right associative
    = |= += -= *= /= %= //=     non-associative
    or         left associative
    and        left associative
    == != < > <= >=            non-associative
    + -        left associative
    * / %      left associative
    term       unary minus, primary terms and their suffixes

The parser resolves no names and opens no files. A syntax error raises jqi.lexer.CompileError.
"""

from __future__ import annotations

import dataclasses

from jqi.lexer import CompileError, Token, tokenize
from jqi.nodes import (
    Alternative, And, Array, ArrayPattern, Assign, BinOp, Bind, Break, Call, Comma, Def, Format,
    Foreach, Identity, If, Import, Index, Iterate, Label, Literal, Neg, Object, ObjectPattern,
    ObjectPatternEntry, Or, Param, Pipe, Program, Recurse, Reduce, Slice, Try, Var, VarPattern,
)

__all__ = ["parse", "parse_library"]

KEYWORDS = frozenset({
    "as", "def", "module", "import", "include", "if", "then", "else", "elif", "reduce",
    "foreach", "end", "and", "or", "try", "catch", "label", "break",
})
ASSIGN_OPS = frozenset({"=", "|=", "+=", "-=", "*=", "/=", "%=", "//="})
COMPARE_OPS = frozenset({"==", "!=", "<", ">", "<=", ">="})
ADDITIVE_OPS = frozenset({"+", "-"})
MULTIPLICATIVE_OPS = frozenset({"*", "/", "%"})
# Tokens that may follow a ``.`` as a term suffix: ``.[``, ``."string"`` and ``.@format"string"``.
AFTER_DOT = frozenset({"[", "QQSTRING_START", "FORMAT"})


class _Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.index = 0

    # ----- token access -------------------------------------------------------------------

    @property
    def tok(self) -> Token:
        return self.tokens[self.index]

    @property
    def kind(self) -> str:
        return self.tokens[self.index].kind

    def peek(self, offset: int = 1) -> str:
        return self.tokens[min(self.index + offset, len(self.tokens) - 1)].kind

    def advance(self) -> Token:
        tok = self.tokens[self.index]
        if tok.kind != "EOF":
            self.index += 1
        return tok

    def accept(self, kind: str) -> bool:
        if self.kind == kind:
            self.advance()
            return True
        return False

    def expect(self, kind: str) -> Token:
        if self.kind != kind:
            self.fail(f"expected '{kind}'")
        return self.advance()

    def fail(self, detail: str = "") -> None:
        found = "end of program" if self.kind == "EOF" else f"'{self.kind}'"
        raise CompileError(f"line {self.tok.line}: syntax error, unexpected {found} {detail}".rstrip())

    # ----- top level ----------------------------------------------------------------------

    def program(self) -> Program:
        module = None
        if self.accept("module"):
            module = self.query()
            self.expect(";")
        imports = []
        while self.kind in ("import", "include"):
            imports.append(self.import_())
        body = None
        if self.kind == "def":
            defs = []
            while self.kind == "def":
                defs.append(self.funcdef())
            if self.kind != "EOF":
                body = self.query()
                for definition in reversed(defs):
                    body = dataclasses.replace(definition, rest=body)
        elif self.kind != "EOF":
            body = self.query()
        self.expect("EOF")
        return Program(body, tuple(imports), module)

    def library(self) -> tuple:
        defs = []
        while self.kind == "def":
            defs.append(self.funcdef())
        self.expect("EOF")
        return tuple(defs)

    def import_(self) -> Import:
        keyword = self.advance().kind
        path = self.string()
        alias = None
        is_data = False
        if keyword == "import":
            self.expect("as")
            if self.kind == "BINDING":
                alias = self.advance().value
                is_data = True
            else:
                alias = self.expect("IDENT").value
        metadata = None
        if self.kind != ";":
            metadata = self.query()
        self.expect(";")
        return Import(path, alias, is_data, metadata)

    def funcdef(self) -> Def:
        self.expect("def")
        name = self.expect("IDENT").value
        params: tuple = ()
        if self.accept("("):
            items = [self.param()]
            while self.accept(";"):
                items.append(self.param())
            self.expect(")")
            params = tuple(items)
        self.expect(":")
        body = self.query()
        self.expect(";")
        return Def(name, params, body, None)

    def param(self) -> Param:
        if self.kind == "BINDING":
            return Param(self.advance().value, True)
        return Param(self.expect("IDENT").value, False)

    # ----- queries and expressions --------------------------------------------------------

    def query(self):
        left = self.comma()
        if self.accept("|"):
            return Pipe(left, self.query())
        return left

    def comma(self):
        left = self.element()
        while self.accept(","):
            left = Comma(left, self.element())
        return left

    def element(self):
        """A Query operand that may own the rest of the query: def, label and ``as``."""
        if self.kind == "def":
            definition = self.funcdef()
            return dataclasses.replace(definition, rest=self.query())
        if self.accept("label"):
            name = self.expect("BINDING").value
            self.expect("|")
            return Label(name, self.query())
        source = self.alternative()
        if self.accept("as"):
            patterns = self.patterns()
            self.expect("|")
            return Bind(source, patterns, self.query())
        return source

    def alternative(self):
        left = self.assignment()
        if self.accept("//"):
            return Alternative(left, self.alternative())
        return left

    def assignment(self):
        left = self.disjunction()
        if self.kind in ASSIGN_OPS:
            op = self.advance().kind
            value = self.disjunction()
            if self.kind in ASSIGN_OPS:
                self.fail("(assignment operators do not associate)")
            return Assign(op, left, value)
        return left

    def disjunction(self):
        left = self.conjunction()
        while self.accept("or"):
            left = Or(left, self.conjunction())
        return left

    def conjunction(self):
        left = self.comparison()
        while self.accept("and"):
            left = And(left, self.comparison())
        return left

    def comparison(self):
        left = self.additive()
        if self.kind in COMPARE_OPS:
            op = self.advance().kind
            right = self.additive()
            if self.kind in COMPARE_OPS:
                self.fail("(comparison operators do not associate)")
            return BinOp(op, left, right)
        return left

    def additive(self):
        left = self.multiplicative()
        while self.kind in ADDITIVE_OPS:
            op = self.advance().kind
            left = BinOp(op, left, self.multiplicative())
        return left

    def multiplicative(self):
        left = self.unary()
        while self.kind in MULTIPLICATIVE_OPS:
            op = self.advance().kind
            left = BinOp(op, left, self.unary())
        return left

    def unary(self):
        if self.accept("-"):
            return Neg(self.unary())
        return self.postfix(self.primary())

    # ----- terms --------------------------------------------------------------------------

    def primary(self):
        kind = self.kind
        if kind == ".":
            # A following suffix is consumed by postfix(); a bare dot is consumed here.
            if self.peek() not in AFTER_DOT:
                self.advance()
            return Identity()
        if kind == "FIELD":
            return Identity()  # the field access itself is applied by postfix()
        if kind == "..":
            self.advance()
            return Recurse()
        if kind == "LITERAL":
            return Literal(self.advance().value)
        if kind == "QQSTRING_START" or (kind == "FORMAT" and self.peek() == "QQSTRING_START"):
            return self.string()
        if kind == "FORMAT":
            return Format(self.advance().value)
        if kind == "$__loc__":
            tok = self.advance()
            return Literal({"file": "<top-level>", "line": tok.line})
        if kind == "BINDING":
            return Var(self.advance().value)
        if kind == "$":
            self.advance()
            self.expect("$")
            self.expect("$")
            return Var(self.expect("BINDING").value)
        if kind == "break":
            self.advance()
            return Break(self.expect("BINDING").value)
        if kind == "IDENT":
            return self.identifier()
        if kind == "(":
            self.advance()
            body = self.query()
            self.expect(")")
            return body
        if kind == "[":
            self.advance()
            if self.accept("]"):
                return Array(None)
            body = self.query()
            self.expect("]")
            return Array(body)
        if kind == "{":
            return self.object_()
        if kind == "reduce":
            self.advance()
            source = self.alternative()
            self.expect("as")
            patterns = self.patterns()
            self.expect("(")
            init = self.query()
            self.expect(";")
            update = self.query()
            self.expect(")")
            return Reduce(source, patterns, init, update)
        if kind == "foreach":
            self.advance()
            source = self.alternative()
            self.expect("as")
            patterns = self.patterns()
            self.expect("(")
            init = self.query()
            self.expect(";")
            update = self.query()
            extract = None
            if self.accept(";"):
                extract = self.query()
            self.expect(")")
            return Foreach(source, patterns, init, update, extract)
        if kind == "if":
            self.advance()
            cond = self.query()
            self.expect("then")
            then = self.query()
            return If(cond, then, self.else_body())
        if kind == "try":
            self.advance()
            body = self.unary()
            handler = self.unary() if self.accept("catch") else None
            return Try(body, handler)
        self.fail()
        return None  # pragma: no cover - fail() always raises

    def identifier(self):
        tok = self.advance()
        name = tok.value
        if self.kind == "(":
            self.advance()
            args = [self.query()]
            while self.accept(";"):
                args.append(self.query())
            self.expect(")")
            return Call(name, tuple(args))
        if name == "true":
            return Literal(True)
        if name == "false":
            return Literal(False)
        if name == "null":
            return Literal(None)
        return Call(name, ())

    def else_body(self):
        if self.accept("elif"):
            cond = self.query()
            self.expect("then")
            then = self.query()
            return If(cond, then, self.else_body())
        if self.accept("else"):
            body = self.query()
            self.expect("end")
            return body
        self.expect("end")
        return Identity()

    def postfix(self, node):
        while True:
            kind = self.kind
            if kind == "FIELD":
                name = self.advance().value
                node = Index(node, Literal(name), self.accept("?"))
            elif kind == "." and self.peek() in AFTER_DOT:
                self.advance()
                if self.kind == "[":
                    node = self.bracket(node)
                else:
                    key = self.string()
                    node = Index(node, key, self.accept("?"))
            elif kind == "[":
                node = self.bracket(node)
            elif kind == "?":
                self.advance()
                node = Try(node)
            else:
                return node

    def bracket(self, node):
        self.expect("[")
        if self.accept("]"):
            return Iterate(node, self.accept("?"))
        if self.accept(":"):
            end = self.query()
            self.expect("]")
            return Slice(node, Literal(None), end, self.accept("?"))
        key = self.query()
        if self.accept(":"):
            if self.accept("]"):
                return Slice(node, key, Literal(None), self.accept("?"))
            end = self.query()
            self.expect("]")
            return Slice(node, key, end, self.accept("?"))
        self.expect("]")
        return Index(node, key, self.accept("?"))

    def string(self):
        """A string literal, optionally prefixed by a format; interpolations apply the format."""
        fmt = "text"
        if self.kind == "FORMAT":
            fmt = self.advance().value
        self.expect("QQSTRING_START")
        parts: list = []  # constant text (str) or interpolation nodes
        while True:
            kind = self.kind
            if kind == "QQSTRING_TEXT":
                parts.append(self.advance().value)
            elif kind == "QQSTRING_INTERP_START":
                self.advance()
                parts.append(Pipe(self.query(), Format(fmt)))
                self.expect("QQSTRING_INTERP_END")
            elif kind == "QQSTRING_END":
                self.advance()
                break
            else:
                self.fail("inside a string")
        return _fold_string(parts)

    def object_(self):
        self.expect("{")
        entries = []
        while self.kind != "}":
            entries.append(self.dict_pair())
            if not self.accept(","):
                break
        self.expect("}")
        return Object(tuple(entries))

    def dict_pair(self):
        tok = self.tok
        kind = self.kind
        if kind == "IDENT":
            self.advance()
            if self.accept(":"):
                return (Literal(tok.value), self.dict_expr())
            return (Literal(tok.value), Index(Identity(), Literal(tok.value)))
        if kind in KEYWORDS:
            self.advance()
            if self.accept(":"):
                return (Literal(kind), self.dict_expr())
            return (Literal(kind), Index(Identity(), Literal(kind)))
        if kind == "$__loc__":
            self.advance()
            return (Literal("__loc__"), Literal({"file": "<top-level>", "line": tok.line}))
        if kind == "BINDING":
            self.advance()
            if self.accept(":"):
                return (Var(tok.value), self.dict_expr())
            return (Literal(tok.value), Var(tok.value))
        if kind in ("QQSTRING_START", "FORMAT"):
            key = self.string()
            if self.accept(":"):
                return (key, self.dict_expr())
            return (key, None)
        if kind == "(":
            self.advance()
            key = self.computed_key()
            self.expect(":")
            return (key, self.dict_expr())
        self.fail("in object construction")
        return None  # pragma: no cover

    def computed_key(self):
        """The ``(query)`` key of an object entry or pattern, after the opening parenthesis.

        As in parser.y, a literal key must be a string. Keys that only fold to a constant are
        left for the static checks.
        """
        key = self.query()
        self.expect(")")
        if isinstance(key, Literal) and not isinstance(key.value, str):
            raise CompileError(f"line {self.tok.line}: cannot use a non-string constant as object key")
        return key

    def dict_expr(self):
        value = self.alternative()
        if self.accept("|"):
            return Pipe(value, self.dict_expr())
        return value

    def patterns(self) -> tuple:
        items = [self.pattern()]
        while self.accept("?//"):
            items.append(self.pattern())
        return tuple(items)

    def pattern(self):
        if self.kind == "BINDING":
            return VarPattern(self.advance().value)
        if self.accept("["):
            items = [self.pattern()]
            while self.accept(","):
                items.append(self.pattern())
            self.expect("]")
            return ArrayPattern(tuple(items))
        if self.accept("{"):
            entries = [self.object_pattern_entry()]
            while self.accept(","):
                entries.append(self.object_pattern_entry())
            self.expect("}")
            return ObjectPattern(tuple(entries))
        self.fail("in pattern")
        return None  # pragma: no cover

    def object_pattern_entry(self) -> ObjectPatternEntry:
        tok = self.tok
        kind = self.kind
        if kind == "BINDING":
            self.advance()
            if self.accept(":"):
                return ObjectPatternEntry(Literal(tok.value), tok.value, self.pattern())
            return ObjectPatternEntry(Literal(tok.value), tok.value, None)
        if kind == "IDENT" or kind in KEYWORDS:
            self.advance()
            name = tok.value if kind == "IDENT" else kind
            self.expect(":")
            return ObjectPatternEntry(Literal(name), None, self.pattern())
        if kind in ("QQSTRING_START", "FORMAT"):
            key = self.string()
            self.expect(":")
            return ObjectPatternEntry(key, None, self.pattern())
        if self.accept("("):
            key = self.computed_key()
            self.expect(":")
            return ObjectPatternEntry(key, None, self.pattern())
        self.fail("in object pattern")
        return None  # pragma: no cover


def _fold_string(parts: list):
    """Build the node for a string from its constant text and interpolation parts.

    A string with no interpolation is one Literal. Otherwise the result is a left-nested ``+``
    that starts from ``Literal("")``; adjacent constant text is folded into one Literal.
    """
    merged: list = []
    for part in parts:
        if isinstance(part, str) and merged and isinstance(merged[-1], str):
            merged[-1] += part
        else:
            merged.append(part)
    if all(isinstance(part, str) for part in merged):
        return Literal("".join(merged))
    if isinstance(merged[0], str):
        acc, rest = Literal(merged[0]), merged[1:]
    else:
        acc, rest = Literal(""), merged
    for part in rest:
        acc = BinOp("+", acc, Literal(part) if isinstance(part, str) else part)
    return acc


def parse(source: str) -> Program:
    """Parse a jq program. Raises CompileError on a syntax error."""
    try:
        return _Parser(tokenize(source)).program()
    except RecursionError:
        raise CompileError("program is nested too deeply") from None


def parse_library(source: str) -> tuple:
    """Parse definitions only, as used by the prelude. Each returned Def has ``rest=None``."""
    try:
        return _Parser(tokenize(source)).library()
    except RecursionError:
        raise CompileError("library is nested too deeply") from None
