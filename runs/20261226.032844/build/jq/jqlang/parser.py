"""Parser for jq programs: the whole grammar of ``sources/parser.y``, producing a syntax tree.

Precedence, loosest first (see the FEATURE specification): ``|`` right, ``,`` left, ``//`` right,
assignments non-associative, ``or``, ``and``, comparisons non-associative, ``+ -``, ``* / %``.
``def``, ``label`` and ``EXPR as PATTERNS |`` each extend as far right as possible. ``try`` body and
handler bind tighter than binary operators, and unary minus applies to a term.

:func:`parse` raises :class:`jqlang.errors.CompileError` for any program that is not valid.
"""

from __future__ import annotations

from typing import Any, Optional

from jqlang import lexer
from jqlang import syntax as s
from jqlang.errors import CompileError
from jqlang.lexer import Token
from jqlang.values import Number

#: Binary operators: (precedence, associativity). Larger precedence binds tighter.
_BINARY: dict[str, tuple[int, str]] = {
    "//": (1, "right"),
    "or": (3, "left"),
    "and": (4, "left"),
    "==": (5, "none"),
    "!=": (5, "none"),
    "<": (5, "none"),
    ">": (5, "none"),
    "<=": (5, "none"),
    ">=": (5, "none"),
    "+": (6, "left"),
    "-": (6, "left"),
    "*": (7, "left"),
    "/": (7, "left"),
    "%": (7, "left"),
}
_ASSIGN_OPS = frozenset({"=", "|=", "+=", "-=", "*=", "/=", "%=", "//="})
_ASSIGN_PREC = 2

#: Words that may be used as object keys and as object-pattern keys.
_KEYWORD_KEYS = lexer.KEYWORDS


def parse(source: str) -> s.Program:
    """Parse a whole jq program. Raises :class:`CompileError` when it is not valid."""
    try:
        tokens = lexer.tokenize(source)
        return _Parser(tokens, source).parse_program()
    except RecursionError:
        raise CompileError("program is nested too deeply") from None


class _Parser:
    def __init__(self, tokens: list[Token], source: str = "") -> None:
        self._tokens = tokens
        self._source = source
        self._pos = 0

    # ----------------------------------------------------------------- token helpers

    @property
    def _tok(self) -> Token:
        return self._tokens[self._pos]

    def _kind(self, ahead: int = 0) -> str:
        index = min(self._pos + ahead, len(self._tokens) - 1)
        return self._tokens[index].kind

    def _advance(self) -> Token:
        token = self._tokens[self._pos]
        if token.kind != lexer.EOF:
            self._pos += 1
        return token

    def _expect(self, kind: str) -> Token:
        if self._tok.kind != kind:
            raise self._error(f"expected {kind!r}")
        return self._advance()

    def _error(self, message: str) -> CompileError:
        tok = self._tok
        shown = "end of program" if tok.kind == lexer.EOF else repr(tok.kind)
        return CompileError(f"syntax error at offset {tok.pos}: {message}, found {shown}")

    def _line_at(self, pos: int) -> int:
        """One-based line number of the source offset ``pos``."""
        return self._source.count("\n", 0, pos) + 1

    # ----------------------------------------------------------------- program

    def parse_program(self) -> s.Program:
        module: Optional[s.Module] = None
        if self._kind() == "module":
            self._advance()
            metadata = self._parse_query()
            self._expect(";")
            if not _is_constant_object(metadata):
                raise CompileError("module metadata must be a constant object")
            module = s.Module(metadata)

        imports: list[s.Import] = []
        while self._kind() in ("import", "include"):
            imports.append(self._parse_import())

        defs: list[tuple[str, tuple[s.Param, ...], s.Node]] = []
        while self._kind() == "def":
            defs.append(self._parse_funcdef())

        # A program needs a main expression. An empty program, or one holding only imports and
        # definitions, is a compile error (FEATURE-SyntaxErrors), not the identity filter.
        if self._kind() == lexer.EOF:
            raise self._error("program has no main expression")
        body: s.Node = self._parse_query()
        if self._kind() != lexer.EOF:
            raise self._error("expected end of program")

        for name, params, fbody in reversed(defs):
            body = s.Def(name, params, fbody, body)
        return s.Program(module, tuple(imports), body)

    def _parse_import(self) -> s.Import:
        is_include = self._advance().kind == "include"
        path_node = self._parse_string()
        if not (isinstance(path_node, s.Str) and path_node.format is None
                and all(isinstance(part, str) for part in path_node.parts)):
            raise CompileError("import path must be a constant string")
        path = "".join(path_node.parts)  # type: ignore[arg-type]

        name: Optional[str] = None
        binding = False
        if not is_include:
            self._expect("as")
            if self._kind() == lexer.BINDING:
                binding = True
                name = self._advance().value
            elif self._kind() == lexer.IDENT:
                name = self._advance().value
            else:
                raise self._error("expected a name after 'as'")

        metadata: Optional[s.Node] = None
        if self._kind() != ";":
            metadata = self._parse_query()
            if not _is_constant_object(metadata):
                raise CompileError("import metadata must be a constant object")
        self._expect(";")
        return s.Import(path, name, is_include, binding, metadata)

    def _parse_funcdef(self) -> tuple[str, tuple[s.Param, ...], s.Node]:
        self._expect("def")
        if self._kind() != lexer.IDENT:
            raise self._error("expected a function name")
        name = self._advance().value
        params: list[s.Param] = []
        if self._kind() == "(":
            self._advance()
            params.append(self._parse_param())
            while self._kind() == ";":
                self._advance()
                params.append(self._parse_param())
            self._expect(")")
        self._expect(":")
        body = self._parse_query()
        self._expect(";")
        return name, tuple(params), body

    def _parse_param(self) -> s.Param:
        if self._kind() == lexer.BINDING:
            return s.Param(self._advance().value, True)
        if self._kind() == lexer.IDENT:
            return s.Param(self._advance().value, False)
        raise self._error("expected a parameter name")

    # ----------------------------------------------------------------- queries

    def _parse_query(self) -> s.Node:
        """Query: the pipe level, right associative and loosest."""
        left = self._parse_comma()
        if self._kind() == "|":
            self._advance()
            return s.Pipe(left, self._parse_query())
        return left

    def _parse_comma(self) -> s.Node:
        left = self._parse_operand()
        while self._kind() == ",":
            self._advance()
            left = s.Comma(left, self._parse_operand())
        return left

    def _parse_operand(self) -> s.Node:
        """A query operand. ``def``, ``label`` and ``as`` bindings take the rest of the query."""
        kind = self._kind()
        if kind == "def":
            name, params, body = self._parse_funcdef()
            return s.Def(name, params, body, self._parse_query())
        if kind == "label":
            self._advance()
            label = self._expect(lexer.BINDING).value
            self._expect("|")
            return s.Label(label, self._parse_query())
        source = self._parse_expr()
        if self._kind() == "as":
            self._advance()
            patterns = self._parse_patterns()
            self._expect("|")
            return s.Bind(source, patterns, self._parse_query())
        return source

    # ----------------------------------------------------------------- expressions

    def _binary_op(self) -> Optional[str]:
        kind = self._kind()
        if kind in _BINARY or kind in _ASSIGN_OPS:
            return kind
        return None

    def _parse_expr(self, min_prec: int = 1) -> s.Node:
        """Precedence climbing over the binary and assignment operators."""
        left = self._parse_postfix()
        while True:
            op = self._binary_op()
            if op is None:
                break
            if op in _ASSIGN_OPS:
                prec, assoc = _ASSIGN_PREC, "none"
            else:
                prec, assoc = _BINARY[op]
            if prec < min_prec:
                break
            self._advance()
            right = self._parse_expr(prec if assoc == "right" else prec + 1)
            if assoc == "none":
                following = self._binary_op()
                if following is not None and self._level(following) == prec:
                    raise self._error(f"operator {op!r} cannot be chained")
            if op in _ASSIGN_OPS:
                left = s.Assign(op, left, right)
            else:
                left = s.Binary(op, left, right)
        return left

    @staticmethod
    def _level(op: str) -> int:
        return _ASSIGN_PREC if op in _ASSIGN_OPS else _BINARY[op][0]

    # ----------------------------------------------------------------- terms

    def _parse_postfix(self) -> s.Node:
        """A term followed by any number of suffixes: fields, brackets, string keys and ``?``."""
        node = self._parse_primary()
        while True:
            kind = self._kind()
            if kind == lexer.FIELD:
                name = self._advance().value
                node = s.Index(node, s.Literal(name))
            elif kind == "[":
                node = self._parse_bracket_suffix(node)
            elif kind == "." and self._dot_is_suffix():
                self._advance()
                if self._kind() == "[":
                    node = self._parse_bracket_suffix(node)
                else:
                    node = s.Index(node, self._parse_string())
            elif kind == "?":
                self._advance()
                node = s.Try(node, None)
            else:
                return node

    def _dot_is_suffix(self) -> bool:
        """A ``.`` after a term starts ``.[`` or ``."string"`` (possibly formatted)."""
        nxt = self._kind(1)
        if nxt in ("[", lexer.QQSTRING_START):
            return True
        return nxt == lexer.FORMAT and self._kind(2) == lexer.QQSTRING_START

    def _parse_bracket_suffix(self, target: s.Node) -> s.Node:
        self._expect("[")
        if self._kind() == "]":
            self._advance()
            return s.Iterate(target)
        if self._kind() == ":":
            self._advance()
            end = self._parse_query()
            self._expect("]")
            return s.Slice(target, None, end)
        first = self._parse_query()
        if self._kind() == ":":
            self._advance()
            end = None if self._kind() == "]" else self._parse_query()
            self._expect("]")
            return s.Slice(target, first, end)
        self._expect("]")
        return s.Index(target, first)

    def _parse_primary(self) -> s.Node:
        tok = self._tok
        kind = tok.kind
        if kind == ".":
            self._advance()
            if self._kind() == "[" or self._dot_is_string_start():
                if self._kind() == "[":
                    return self._parse_bracket_suffix(s.Identity())
                return s.Index(s.Identity(), self._parse_string())
            return s.Identity()
        if kind == lexer.REC:
            self._advance()
            return s.Recurse()
        if kind == lexer.FIELD:
            self._advance()
            return s.Index(s.Identity(), s.Literal(tok.value))
        if kind == lexer.LITERAL:
            self._advance()
            return s.Literal(tok.value)
        if kind == lexer.QQSTRING_START:
            return self._parse_string()
        if kind == lexer.FORMAT:
            if self._kind(1) == lexer.QQSTRING_START:
                return self._parse_string()
            self._advance()
            return s.Format(tok.value)
        if kind == lexer.BINDING:
            self._advance()
            return s.Variable(tok.value)
        if kind == "$":
            if self._kind(1) == "$" and self._kind(2) == "$" and self._kind(3) == lexer.BINDING:
                self._pos += 3
                return s.ConsumeVariable(self._advance().value)
            raise self._error("expected a variable name after '$'")
        if kind == lexer.LOC:
            self._advance()
            return s.Location(self._line_at(tok.pos))
        if kind == lexer.IDENT:
            return self._parse_identifier()
        if kind == "-":
            self._advance()
            return s.Negate(self._parse_postfix())
        if kind == "(":
            self._advance()
            inner = self._parse_query()
            self._expect(")")
            return inner
        if kind == "[":
            self._advance()
            if self._kind() == "]":
                self._advance()
                return s.Array(None)
            body = self._parse_query()
            self._expect("]")
            return s.Array(body)
        if kind == "{":
            return self._parse_object()
        if kind == "reduce":
            return self._parse_reduce()
        if kind == "foreach":
            return self._parse_foreach()
        if kind == "if":
            return self._parse_if()
        if kind == "try":
            self._advance()
            body = self._parse_postfix()
            handler = None
            if self._kind() == "catch":
                self._advance()
                handler = self._parse_postfix()
            return s.Try(body, handler)
        if kind == "break":
            self._advance()
            return s.Break(self._expect(lexer.BINDING).value)
        raise self._error("expected a term")

    def _dot_is_string_start(self) -> bool:
        if self._kind() == lexer.QQSTRING_START:
            return True
        return self._kind() == lexer.FORMAT and self._kind(1) == lexer.QQSTRING_START

    def _parse_identifier(self) -> s.Node:
        name = self._advance().value
        if self._kind() == "(":
            self._advance()
            args = [self._parse_query()]
            while self._kind() == ";":
                self._advance()
                args.append(self._parse_query())
            self._expect(")")
            return s.Call(name, tuple(args))
        if name == "true":
            return s.Literal(True)
        if name == "false":
            return s.Literal(False)
        if name == "null":
            return s.Literal(None)
        return s.Call(name, ())

    def _parse_string(self) -> s.Str:
        fmt: Optional[str] = None
        if self._kind() == lexer.FORMAT:
            fmt = self._advance().value
        self._expect(lexer.QQSTRING_START)
        parts: list[Any] = []
        while self._kind() != lexer.QQSTRING_END:
            kind = self._kind()
            if kind == lexer.QQSTRING_TEXT:
                text = self._advance().value
                if parts and isinstance(parts[-1], str):
                    parts[-1] += text
                else:
                    parts.append(text)
            elif kind == lexer.QQSTRING_INTERP_START:
                self._advance()
                parts.append(self._parse_query())
                self._expect(lexer.QQSTRING_INTERP_END)
            else:
                raise self._error("unterminated string")
        self._advance()
        return s.Str(tuple(parts), fmt)

    def _parse_object(self) -> s.Object:
        self._expect("{")
        entries: list[s.ObjectEntry] = []
        if self._kind() != "}":
            entries.append(self._parse_dict_pair())
            while self._kind() == ",":
                self._advance()
                if self._kind() == "}":
                    break  # a trailing comma is allowed
                entries.append(self._parse_dict_pair())
        self._expect("}")
        return s.Object(tuple(entries))

    def _parse_dict_pair(self) -> s.ObjectEntry:
        kind = self._kind()
        if kind == lexer.IDENT or kind in _KEYWORD_KEYS:
            token = self._advance()
            name = token.value if kind == lexer.IDENT else kind
            key: s.Node = s.Literal(name)
            if self._kind() == ":":
                self._advance()
                return s.ObjectEntry(key, self._parse_dict_value())
            return s.ObjectEntry(key, s.Index(s.Identity(), key))
        if kind == lexer.QQSTRING_START or kind == lexer.FORMAT:
            key = self._parse_string()
            if self._kind() == ":":
                self._advance()
                return s.ObjectEntry(key, self._parse_dict_value())
            return s.ObjectEntry(key, s.Index(s.Identity(), key))
        if kind == lexer.BINDING:
            name = self._advance().value
            if self._kind() == ":":
                self._advance()
                return s.ObjectEntry(s.Variable(name), self._parse_dict_value())
            return s.ObjectEntry(s.Literal(name), s.Variable(name))
        if kind == lexer.LOC:
            line = self._line_at(self._advance().pos)
            return s.ObjectEntry(s.Literal("__loc__"), s.Location(line))
        if kind == "(":
            self._advance()
            key = self._parse_query()
            self._expect(")")
            self._expect(":")
            _check_object_key(key)
            return s.ObjectEntry(key, self._parse_dict_value())
        raise self._error("expected an object entry")

    def _parse_dict_value(self) -> s.Node:
        """DictExpr: expressions joined by ``|``. A comma ends the value."""
        node = self._parse_expr()
        while self._kind() == "|":
            self._advance()
            node = s.Pipe(node, self._parse_expr())
        return node

    def _parse_else(self) -> Optional[s.Node]:
        kind = self._kind()
        if kind == "elif":
            self._advance()
            cond = self._parse_query()
            self._expect("then")
            then = self._parse_query()
            return s.If(cond, then, self._parse_else())
        if kind == "else":
            self._advance()
            body = self._parse_query()
            self._expect("end")
            return body
        if kind == "end":
            self._advance()
            return None
        raise self._error("expected 'elif', 'else' or 'end'")

    def _parse_if(self) -> s.If:
        self._expect("if")
        cond = self._parse_query()
        self._expect("then")
        then = self._parse_query()
        return s.If(cond, then, self._parse_else())

    def _parse_reduce(self) -> s.Reduce:
        self._expect("reduce")
        source = self._parse_expr()
        self._expect("as")
        patterns = self._parse_patterns()
        self._expect("(")
        init = self._parse_query()
        self._expect(";")
        update = self._parse_query()
        self._expect(")")
        return s.Reduce(source, patterns, init, update)

    def _parse_foreach(self) -> s.Foreach:
        self._expect("foreach")
        source = self._parse_expr()
        self._expect("as")
        patterns = self._parse_patterns()
        self._expect("(")
        init = self._parse_query()
        self._expect(";")
        update = self._parse_query()
        extract: Optional[s.Node] = None
        if self._kind() == ";":
            self._advance()
            extract = self._parse_query()
        self._expect(")")
        return s.Foreach(source, patterns, init, update, extract)

    # ----------------------------------------------------------------- patterns

    def _parse_patterns(self) -> tuple[s.Pattern, ...]:
        patterns = [self._parse_pattern()]
        while self._kind() == "?//":
            self._advance()
            patterns.append(self._parse_pattern())
        return tuple(patterns)

    def _parse_pattern(self) -> s.Pattern:
        kind = self._kind()
        if kind == lexer.BINDING:
            return s.PVariable(self._advance().value)
        if kind == "[":
            self._advance()
            items = [self._parse_pattern()]
            while self._kind() == ",":
                self._advance()
                items.append(self._parse_pattern())
            self._expect("]")
            return s.PArray(tuple(items))
        if kind == "{":
            self._advance()
            entries = [self._parse_object_pattern()]
            while self._kind() == ",":
                self._advance()
                entries.append(self._parse_object_pattern())
            self._expect("}")
            return s.PObject(tuple(entries))
        raise self._error("expected a pattern")

    def _parse_object_pattern(self) -> s.PObjectEntry:
        kind = self._kind()
        if kind == lexer.BINDING:
            name = self._advance().value
            if self._kind() == ":":
                self._advance()
                return s.PObjectEntry(s.Literal(name), name, self._parse_pattern())
            return s.PObjectEntry(s.Literal(name), name, None)
        if kind == lexer.IDENT or kind in _KEYWORD_KEYS:
            token = self._advance()
            name = token.value if kind == lexer.IDENT else kind
            self._expect(":")
            return s.PObjectEntry(s.Literal(name), None, self._parse_pattern())
        if kind == lexer.QQSTRING_START or kind == lexer.FORMAT:
            key = self._parse_string()
            self._expect(":")
            return s.PObjectEntry(key, None, self._parse_pattern())
        if kind == "(":
            self._advance()
            key = self._parse_query()
            self._expect(")")
            self._expect(":")
            _check_object_key(key)
            return s.PObjectEntry(key, None, self._parse_pattern())
        raise self._error("expected an object pattern key")


# --------------------------------------------------------------------------------------------
# Compile-time checks
# --------------------------------------------------------------------------------------------


def _check_object_key(key: s.Node) -> None:
    """A constant object key must be a string. Constant non-string keys are compile errors.

    A multi-output key such as ``("a", "b")`` is checked one alternative at a time, so each of
    its constant outputs must be a string.
    """
    if isinstance(key, s.Comma):
        _check_object_key(key.left)
        _check_object_key(key.right)
        return
    if not _is_constant(key):
        return
    if isinstance(key, s.Str):
        return
    raise CompileError("object keys must be strings")


def _is_constant(node: s.Node) -> bool:
    if isinstance(node, s.Literal):
        return True
    if isinstance(node, s.Str):
        return node.format is None and all(isinstance(part, str) for part in node.parts)
    if isinstance(node, s.Negate):
        return isinstance(node.operand, s.Literal) and isinstance(node.operand.value, Number)
    if isinstance(node, s.Array):
        return node.body is None or _is_constant(node.body)
    if isinstance(node, s.Comma):
        return _is_constant(node.left) and _is_constant(node.right)
    if isinstance(node, s.Object):
        return all(_is_constant(entry.key) and _is_constant(entry.value) for entry in node.entries)
    return False


def _is_constant_object(node: s.Node) -> bool:
    return isinstance(node, s.Object) and _is_constant(node)
