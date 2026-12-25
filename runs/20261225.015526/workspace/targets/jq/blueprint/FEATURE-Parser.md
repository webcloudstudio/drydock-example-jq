---
drydock_blueprint_id: 3ec6b4cd-702a-4691-a9e8-9805a1100144
drydock_core_id: 3ec6b4cd-702a-4691-a9e8-9805a1100144
---
# FEATURE: Parser

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Parse jq tokens into an abstract syntax tree that follows the upstream grammar. |
| Depends On  | ARCHITECTURE.md, FEATURE-Lexer.md |
| Provides    | jqi.parser.parse |
| Phase       | 1 |

## Purpose

Turn a program string into a tree for the compiler. `sources/parser.y` is the authority on every production, precedence level and associativity. The parser is hand-written with the standard library, reads tokens from `jqi.lexer.tokenize`, and never touches the filesystem.

## Interface

`jqi.parser.parse(source: str)` returns the root node.

Any lexical or syntax failure raises `jqi.errors.CompileError`. This includes invalid characters, unbalanced brackets and invalid string escapes, whatever form the lexer reports them in. This story creates `jqi/errors.py` with `CompileError` if it does not exist yet. CORE-001 extends that module.

## Tree Shape

Nodes are immutable dataclasses. Class names and field names below are the contract. Sequences are tuples.

| Node | Fields | Source form |
|---|---|---|
| `Identity` | | `.` |
| `Literal` | `value` | number (`JNum`), string without interpolation, `true`, `false`, `null` |
| `Interpolation` | `format`, `parts` | string with `\( )`; `format` is `"text"` by default; `parts` holds `str` and nodes |
| `Format` | `name` | bare `@name` |
| `Pipe`, `Comma`, `Alternative`, `And`, `Or` | `left`, `right` | `\|`, `,`, `//`, `and`, `or` |
| `BinOp` | `op`, `left`, `right` | `+ - * / % == != < > <= >=` |
| `Assign` | `op`, `target`, `value` | `= \|= += -= *= /= %= //=` |
| `Negate` | `operand` | `-Term` |
| `Index` | `target`, `key`, `optional` | `.a`, `."a"`, `.[k]`, and suffix forms |
| `Slice` | `target`, `start`, `end`, `optional` | `.[a:b]`; an omitted bound is `None` |
| `Iterate` | `target`, `optional` | `.[]` |
| `Try` | `body`, `handler` | `try`, `try-catch`, `Term?`; `handler` is `None` when absent |
| `Call` | `name`, `args` | `name`, `name(a; b)`; `..` is `Call("recurse", ())` |
| `Var` | `name` | `$name`, without the `$` |
| `Loc` | `line` | `$__loc__`, one-based line |
| `Array` | `body` | `[q]`; `body` is `None` for `[]` |
| `Object` | `entries` | `{...}`; each entry has `key` and `value` |
| `FuncDef` | `name`, `params`, `body`, `rest` | `def`; value parameters keep their leading `$` |
| `Bind` | `source`, `patterns`, `body` | `E as P \| q`; more than one pattern means `?//` |
| `Reduce` | `source`, `patterns`, `init`, `update` | `reduce` |
| `Foreach` | `source`, `patterns`, `init`, `update`, `extract` | `foreach`; `extract` may be `None` |
| `If` | `cond`, `then`, `otherwise` | `elif` nests in `otherwise`; `None` means identity |
| `Label` | `name`, `body` | `label $name \| q` |
| `Break` | `name` | `break $name` |
| `Module` | `metadata`, `imports`, `body` | only when `module`, `import` or `include` is present |

Patterns are `PatternVar(name)`, `PatternArray(items)` and `PatternObject(entries)`. Each object-pattern entry has `key` (a node), `binding` (a name or `None`) and `pattern` (a pattern or `None`).

Object entry shorthands:

- An identifier, keyword or string key without a value has `value=None`. It means "index the input by the produced key".
- `$x` alone is key `Literal("x")` with value `Var("x")`.
- `$x: v` is key `Var("x")` with value `v`.
- `$__loc__` is key `Literal("__loc__")` with value `Loc`.

## Grammar Rules

Precedence from lowest to highest:

1. `|` (right)
2. `,` (left)
3. `//` (right)
4. `=` and the update assignments (non-associative)
5. `or` (left)
6. `and` (left)
7. Comparisons (non-associative)
8. `+ -` (left)
9. `* / %` (left)
10. Unary minus, `try`, and Term suffixes

- `def`, `label` and `as` take the whole remaining query as their body. The source of `as` is a full operator expression without `|` or `,`. So `1 + 2 as $x | -$x` binds the sum.
- `try` and `catch` take a single operand. Every binary operator ends it, so `try .a + 1` is `(try .a) + 1`.
- Suffixes bind tighter than unary minus: `-.a` negates `.a`.
- Object values allow `|` but not `,`. A trailing comma in an object is accepted.
- Array and object patterns need at least one element. A call with empty parentheses is an error.
- Keywords are legal as object keys, object-pattern keys, field names and `$` names, as the grammar and corpus allow.
- A program made only of definitions, with no main query, is an error.
- The private `$$$$name` form is not supported.

## Module Grammar

- `module <q>;` requires a constant object. `import` and `include` metadata has the same requirement. A constant is a literal, `[]`, or an object or operator expression built only from constants.
- An import path must be a string without interpolation.
- Each import records `path`, `alias`, `is_data`, `include` and `metadata`.
- A valid directive parses successfully. Rejecting a valid `import` or `include` is not the parser's job.
- Rejection of constant non-string object keys belongs to LANG-003.

## Programmatic Acceptance

=== AC parser-precedence ===
Intent: Operator precedence and associativity follow parser.y. Each program mixes adjacent levels so a wrong binding changes the root node.
Requires: executable=python3; scope=test

from jqi.parser import parse

def name(node):
    return type(node).__name__

node = parse(".a, .b | .c")
assert name(node) == "Pipe" and name(node.left) == "Comma"

node = parse("1 + 2 * 3")
assert node.op == "+" and node.right.op == "*"

node = parse("1 - 2 - 3")
assert node.op == "-" and node.left.op == "-"

node = parse(".a // .b // .c")
assert name(node) == "Alternative" and name(node.right) == "Alternative"

node = parse(".a // .b = 1")
assert name(node) == "Alternative" and name(node.right) == "Assign"

node = parse(".x |= 1 or 2")
assert name(node) == "Assign" and node.op == "|=" and name(node.value) == "Or"

node = parse("try .a + 1")
assert name(node) == "BinOp" and name(node.left) == "Try" and node.left.handler is None

node = parse("-.a")
assert name(node) == "Negate" and name(node.operand) == "Index"

node = parse("1 + 2 as $x | $x, 3")
assert name(node) == "Bind" and name(node.source) == "BinOp" and name(node.body) == "Comma"
=== END AC parser-precedence ===

=== AC parser-term-forms ===
Intent: Suffixes, slices, objects, keywords, control forms, definitions and destructuring alternatives produce the declared node shapes.
Requires: executable=python3; scope=test

from jqi.parser import parse

def name(node):
    return type(node).__name__

node = parse(".a.b[0][]?")
assert name(node) == "Iterate" and node.optional is True
assert name(node.target) == "Index"
assert node.target.target.key.value == "b"

node = parse(".[1:]")
assert name(node) == "Slice" and node.end is None

node = parse('{a, "b", $c, if: 1, ("d"): .e | .f}')
assert name(node) == "Object" and len(node.entries) == 5
assert node.entries[0].value is None and node.entries[1].value is None
assert name(node.entries[2].value) == "Var"
assert node.entries[3].key.value == "if"
assert name(node.entries[4].value) == "Pipe"

node = parse(". as {as: $kw, $a: [$b]} ?// [$c] ?// $d | $d")
assert name(node) == "Bind" and len(node.patterns) == 3

node = parse("reduce .[] / .[] as $i (0; . + $i)")
assert name(node) == "Reduce" and name(node.source) == "BinOp"

node = parse("foreach .[] as $x (0; .)")
assert name(node) == "Foreach" and node.extract is None

node = parse("if . then 1 elif . then 2 end")
assert name(node) == "If" and name(node.otherwise) == "If" and node.otherwise.otherwise is None

node = parse("def f($a; b): a; f(1; 2)")
assert name(node) == "FuncDef" and node.params == ("$a", "b")
assert name(node.rest) == "Call" and len(node.rest.args) == 2

node = parse("label $if | break $if")
assert name(node) == "Label" and name(node.body) == "Break"

node = parse('@base64 "x\\(.)y"')
assert name(node) == "Interpolation" and node.format == "base64"

node = parse("$__loc__")
assert name(node) == "Loc" and node.line == 1
=== END AC parser-term-forms ===

=== AC parser-rejects ===
Intent: Syntax errors and the module grammar checks raise the compile error, while valid directives parse.
Requires: executable=python3; scope=test

from jqi.errors import CompileError
from jqi.parser import parse

bad = [
    "(", "[1", "{", "}", ".a ..", "1 < 2 < 3", ".a = .b = .c",
    ". as [] | .", ". as {} | .", "f()", "def f: .;", "if . then .",
    "%::wat", "{1+2:3}", ". foo",
    "module (.+1); 0", "module []; 0",
    'include "a" (.+1); 0', 'include "a" []; 0',
    r'include "\ "; 0', r'include "\(a)"; 0',
]
accepted = []
for program in bad:
    try:
        parse(program)
    except CompileError:
        continue
    accepted.append(program)
assert accepted == [], accepted

node = parse('import "m" as m; .')
assert type(node).__name__ == "Module" and len(node.imports) == 1
node = parse('module {"a": 1}; .')
assert type(node).__name__ == "Module" and len(node.imports) == 0
=== END AC parser-rejects ===

## User Acceptance

- None.

## Guardrails

- The parser must not read the filesystem, including for `import` and `include`.
- Do not modify any file under `sources/`.
- Use only the Python standard library.
