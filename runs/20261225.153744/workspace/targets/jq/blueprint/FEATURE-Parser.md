---
drydock_blueprint_id: a987361c-aaf9-4a24-8f0b-8174b51b6e04
drydock_core_id: a987361c-aaf9-4a24-8f0b-8174b51b6e04
---
# FEATURE: Parser

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Parser that builds an AST for every syntactic form with the precedence of sources/parser.y. |
| Depends On  | FEATURE-Lexer.md |
| Provides    | jqi.parser.parse |
| Phase       | 1 |

## Purpose

Turn program text into the AST that static checks and the evaluator consume.

## Interface

- `jqi.parser.parse(source: str) -> Program`
- `jqi.parser.parse_library(source: str) -> tuple[Def, ...]` parses definitions only, for the prelude. Each returned `Def` has `rest=None`.
- A syntax error raises `jqi.lexer.CompileError`.

## AST (`jqi.nodes`)

Nodes are dataclasses with value equality. Fields are positional in the order shown, and sequences are tuples.

| Node | Meaning |
|---|---|
| `Program(body, imports=(), module=None)` | Top level; `body` is `None` when there are only definitions |
| `Identity()`, `Recurse()` | `.`, `..` |
| `Literal(value)` | Constant null, boolean, number, string or `$__loc__` object |
| `Var(name)`, `Format(name)` | `$name`, `@name` |
| `Index(target, key, optional=False)` | `.a`, `.[k]` |
| `Slice(target, start, end, optional=False)` | An omitted bound is `Literal(None)` |
| `Iterate(target, optional=False)` | `.[]` |
| `Pipe`, `Comma`, `Alternative`, `And`, `Or` `(left, right)` | `\|`, `,`, `//`, `and`, `or` |
| `BinOp(op, left, right)` | Arithmetic and comparison |
| `Neg(operand)` | Unary minus |
| `Assign(op, target, value)` | `=`, `\|=`, `+=`, `-=`, `*=`, `/=`, `%=`, `//=` |
| `Array(body)` | `body` is `None` for `[]` |
| `Object(entries)` | `(key, value)` pairs; `value` is `None` for a string key shorthand, meaning the input indexed by that key |
| `If(cond, then, otherwise)` | `elif` nests; a missing `else` is `Identity()` |
| `Try(body, handler=None)` | `try`, and `Term?` |
| `Reduce(source, patterns, init, update)` | `patterns` lists the `?//` alternatives |
| `Foreach(source, patterns, init, update, extract=None)` | Two or three clauses |
| `Bind(source, patterns, body)` | `as` |
| `Label(name, body)`, `Break(name)` | Labels |
| `Call(name, args=())` | Function call |
| `Def(name, params, body, rest)` | Definition scoped over `rest` |
| `Param(name, is_value)` | `$name` parameters have `is_value=True` |
| `VarPattern(name)`, `ArrayPattern(items)`, `ObjectPattern(entries)` | Destructuring |
| `ObjectPatternEntry(key, var, pattern)` | `{$a}` has `var="a"` and `pattern=None`; `{$a: p}` has both; other keys have `var=None` |
| `Import(path, alias, is_data, metadata)` | `alias` is `None` for `include` |

## Grammar Rules

`sources/parser.y` is the authority.

- Precedence from lowest: `|` (right), `,` (left), `//` (right), assignment operators (non-associative), `or`, `and`, comparisons (non-associative), `+ -`, `* / %`.
- `def`, `as` and `label` extend as far right as possible. `as` binds the whole preceding operator expression.
- The operands of `try` and `catch` are each one term with its suffixes.
- Unary `-` applies to a term including its suffixes.
- Object values allow only pipes of non-comma expressions. A trailing comma is allowed in an object, not in a pattern.
- Keywords are valid object keys and pattern keys.
- All term suffix forms are supported: `.a`, `."a"`, `.[k]`, `.[]`, slices, the `.` before `[` or a string, and the optional `?` on each.
- `true`, `false` and `null` without arguments are literals.
- `$__loc__` is the literal `{"file":"<top-level>","line":N}` with the token's line.
- `$$$$name` (used by the prelude) parses as `Var(name)`.
- A string without interpolation is one `Literal`. With interpolation it is a left-nested `BinOp("+", ...)` starting from `Literal("")`, where each interpolation is `Pipe(query, Format(name))` and adjacent constant text is folded. `name` is the preceding format, or `text`. Literal text is never formatted.
- `module`, `import` and `include` are parsed. Their constancy rules belong to static checks.

## Programmatic Acceptance

=== AC parser-precedence ===
Intent: One expression using every binary level nests in grammar order, with correct associativity.

import sys

sys.path.insert(0, ".")
from jqi.nodes import Alternative, And, Assign, BinOp, Comma, Identity, Index, Literal, Or, Pipe
from jqi.parser import parse

def f(name):
    return Index(Identity(), Literal(name))

tree = parse(".a | .b, .c // .d // .e = .f or .g and .h == .i + .j * .k").body
right = Or(f("f"), And(f("g"), BinOp("==", f("h"), BinOp("+", f("i"), BinOp("*", f("j"), f("k"))))))
expected = Pipe(f("a"), Comma(f("b"), Alternative(f("c"), Alternative(f("d"), Assign("=", f("e"), right)))))
assert tree == expected, tree
tree = parse("1 - 2 - 3").body
assert tree == BinOp("-", BinOp("-", Literal(1.0), Literal(2.0)), Literal(3.0)), tree
tree = parse(".a | .b | .c").body
assert tree == Pipe(f("a"), Pipe(f("b"), f("c"))), tree
=== END AC parser-precedence ===

=== AC parser-extent ===
Intent: def, as and label extend rightwards, and try and unary minus take single terms.

import sys

sys.path.insert(0, ".")
from jqi.nodes import Alternative, BinOp, Bind, Break, Call, Comma, Def, Identity, Label, Literal, Neg, Pipe, Try, Var, VarPattern
from jqi.parser import parse

call = Call("f")
tree = parse("def f: .; f | f, f").body
assert tree == Def("f", (), Identity(), Pipe(call, Comma(call, call))), tree
tree = parse("1 + 2 as $x | $x, $x").body
assert tree == Bind(BinOp("+", Literal(1.0), Literal(2.0)), (VarPattern("x"),), Comma(Var("x"), Var("x"))), tree
tree = parse("label $out | ., break $out").body
assert tree == Label("out", Comma(Identity(), Break("out"))), tree
tree = parse("1 + try 2 catch 3 + 4").body
expected = BinOp("+", BinOp("+", Literal(1.0), Try(Literal(2.0), Literal(3.0))), Literal(4.0))
assert tree == expected, tree
tree = parse("try error(0) // 1").body
assert tree == Alternative(Try(Call("error", (Literal(0.0),))), Literal(1.0)), tree
tree = parse("-.?").body
assert tree == Neg(Try(Identity())), tree
=== END AC parser-extent ===

=== AC parser-suffixes ===
Intent: Chained field, index, slice and iteration suffixes keep their order and optional flags.

import sys

sys.path.insert(0, ".")
from jqi.nodes import Identity, Index, Iterate, Literal, Neg, Slice, Var
from jqi.parser import parse

tree = parse(".a.b?[0][1:][]?").body
inner = Index(Index(Index(Identity(), Literal("a")), Literal("b"), True), Literal(0.0))
expected = Iterate(Slice(inner, Literal(1.0), Literal(None)), True)
assert tree == expected, tree
dotted = parse('."a".["b"].[]').body
assert dotted == Iterate(Index(Index(Identity(), Literal("a")), Literal("b"))), dotted
tree = parse("-$x.a").body
assert tree == Neg(Index(Var("x"), Literal("a"))), tree
=== END AC parser-suffixes ===

=== AC parser-strings ===
Intent: A format applies to interpolations only, and constant strings are single literals.

import sys

sys.path.insert(0, ".")
from jqi.nodes import BinOp, Format, Identity, Index, Literal, Pipe
from jqi.parser import parse

field = Index(Identity(), Literal("a"))
tree = parse(r'@base64 "x\(.a)y"').body
expected = BinOp("+", BinOp("+", Literal("x"), Pipe(field, Format("base64"))), Literal("y"))
assert tree == expected, tree
tree = parse(r'"\(.a)"').body
assert tree == BinOp("+", Literal(""), Pipe(field, Format("text"))), tree
tree = parse(r'"a\tb"').body
assert tree == Literal("a" + chr(9) + "b"), tree
assert parse("@json").body == Format("json")
=== END AC parser-strings ===

=== AC parser-objects ===
Intent: Every object key form, including shorthands, keywords and $__loc__ with its line, is parsed.

import sys

sys.path.insert(0, ".")
from jqi.nodes import Identity, Index, Literal, Object, Pipe, Var
from jqi.parser import parse

def f(name):
    return Index(Identity(), Literal(name))

tree = parse('{a, "b", $c, d: 1 | 2, (.e): 3, if: 4,\n$__loc__,}').body
expected = Object((
    (Literal("a"), f("a")),
    (Literal("b"), None),
    (Literal("c"), Var("c")),
    (Literal("d"), Pipe(Literal(1.0), Literal(2.0))),
    (f("e"), Literal(3.0)),
    (Literal("if"), Literal(4.0)),
    (Literal("__loc__"), Literal({"file": "<top-level>", "line": 2})),
))
assert tree == expected, tree
=== END AC parser-objects ===

=== AC parser-control ===
Intent: Destructuring alternatives, reduce, foreach and elif chains build their nodes.

import sys

sys.path.insert(0, ".")
from jqi.nodes import ArrayPattern, Bind, Foreach, Identity, If, Iterate, Literal, ObjectPattern, ObjectPatternEntry, Reduce, Var, VarPattern
from jqi.parser import parse

tree = parse(". as [$a, {b: $c, $d}] ?// $e | .").body
entries = (
    ObjectPatternEntry(Literal("b"), None, VarPattern("c")),
    ObjectPatternEntry(Literal("d"), "d", None),
)
patterns = (ArrayPattern((VarPattern("a"), ObjectPattern(entries))), VarPattern("e"))
assert tree == Bind(Identity(), patterns, Identity()), tree

source, x = Iterate(Identity()), (VarPattern("x"),)
tree = parse("reduce .[] as $x (0; $x)").body
assert tree == Reduce(source, x, Literal(0.0), Var("x")), tree
tree = parse("foreach .[] as $x (0; $x)").body
assert tree == Foreach(source, x, Literal(0.0), Var("x")), tree
tree = parse("foreach .[] as $x (0; $x; .)").body
assert tree == Foreach(source, x, Literal(0.0), Var("x"), Identity()), tree
tree = parse("if . then 1 elif . then 2 end").body
assert tree == If(Identity(), Literal(1.0), If(Identity(), Literal(2.0), Identity())), tree
assert parse("$$$$v").body == Var("v")
=== END AC parser-control ===

=== AC parser-top-level ===
Intent: Module directives, value parameters and definition-only libraries are parsed.

import sys

sys.path.insert(0, ".")
from jqi.nodes import Identity, Import, Literal, Object, Param
from jqi.parser import parse, parse_library

program = parse('module {}; import "m" as $d; include "n"; .')
assert program.body == Identity(), program
assert program.module == Object(()), program.module
expected = (Import(Literal("m"), "d", True, None), Import(Literal("n"), None, False, None))
assert program.imports == expected, program.imports

definitions = parse_library("def a: 1; def b($x; g): g;")
assert [d.name for d in definitions] == ["a", "b"], definitions
assert definitions[1].params == (Param("x", True), Param("g", False)), definitions[1]
=== END AC parser-top-level ===

=== AC parser-errors ===
Intent: Syntactically invalid programs raise CompileError.

import sys

sys.path.insert(0, ".")
from jqi.lexer import CompileError
from jqi.parser import parse

sources = ["{", "}", "%::wat", ". as [] | null", ". as {} | null", "{1+2:3}", "{a:1, 2}",
           ".foo::bar", "break", "if . then 1", ". == . == .", ". = . = .", "(.]", '"abc']
for source in sources:
    try:
        parse(source)
    except CompileError:
        continue
    raise AssertionError(("accepted", source))
=== END AC parser-errors ===

## User Acceptance

- None.

## Guardrails

- `sources/parser.y` is the authority for precedence and syntax. Do not read it at run time.
- The parser resolves no names and opens no files.
