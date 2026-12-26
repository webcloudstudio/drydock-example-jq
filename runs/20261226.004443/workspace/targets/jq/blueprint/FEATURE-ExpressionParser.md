---
drydock_blueprint_id: c8c4a204-7e0f-4604-a386-61110b37d30b
drydock_core_id: c8c4a204-7e0f-4604-a386-61110b37d30b
---
# FEATURE: Expression Parser

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Parse jq operators, terms, suffixes, and construction syntax into an AST. |

## Purpose

`jqlib.parser.parse(program_text)` turns a jq program into an abstract syntax tree (AST). It reads tokens from `jqlib.lexer.tokenize` and follows the grammar in `sources/parser.y`. Any syntax error raises `jqlib.errors.JqCompileError`, including errors the lexer reports.

## AST form

A node is a Python tuple whose first element is its kind. Child sequences are tuples.

| Source form | Node |
|---|---|
| `.` | `("identity",)` |
| number literal | `("num", source_text)` |
| string without interpolation, with or without an `@name` prefix | `("str", decoded_text)` |
| string with interpolation | `("interp", format_name, parts)` |
| `true`, `false`, `null` | `("const", True)`, `("const", False)`, `("const", None)` |
| `a \| b` | `("pipe", a, b)` |
| `a, b` | `("comma", a, b)` |
| `a // b` | `("alt", a, b)` |
| `=` `\|=` `+=` `-=` `*=` `/=` `%=` `//=` | `("assign", op, lhs, rhs)` |
| `a or b`, `a and b` | `("or", a, b)`, `("and", a, b)` |
| `+ - * / % == != < > <= >=` | `("binop", op, a, b)` |
| `-term` | `("neg", term)` |
| field, string, or bracket index | `("index", target, key, optional)` |
| `target[start:end]` | `("slice", target, start, end, optional)` |
| `target[]` | `("iterate", target, optional)` |
| `term?` on any other term | `("try", term, None)` |
| `[]`, `[q]` | `("array", None)`, `("array", q)` |
| `{...}` | `("object", entries)` |
| `name`, `name(a; b)` | `("call", name, args)` |
| `..` | `("call", "recurse", ())` |
| `@name` alone | `("format", name)` |
| `$name` | `("var", name)` |
| `$__loc__` | `("loc", line)` with a 1-based line number |

- `parts` holds `("text", decoded_text)` and `("expr", query)` items in source order. `format_name` is the `@` name without `@`, or `text` when there is no prefix.
- A missing slice bound is `("const", None)`.
- `optional` is `True` when `?` directly follows the index, slice, or iterator. It covers only that access, not errors raised by the target or the key.
- Object `entries` is a tuple of `(key_node, value_node_or_None)`. `None` means "read this same key from the input".

## Precedence

From lowest to highest:

1. `|`, right associative
2. `,`, left associative
3. `//`, right associative
4. assignment operators, non-associative
5. `or`, left associative
6. `and`, left associative
7. comparisons, non-associative
8. `+` and `-`, left associative
9. `*`, `/`, and `%`, left associative

Unary `-` applies to one term including all of its suffixes.

## Terms and suffixes

- `.name`, `."str"`, `."str"?`, `.[q]`, `.[a:b]`, `.[a:]`, `.[:b]`, and `.[]`, each with an optional `?` where `parser.y` allows it.
- Suffixes chain: `.a.b`, `.a[0]`, `.a.[]`, `.["x"].y`. A dotted slice such as `.a.[1:2]` is not in the grammar and is rejected.
- Index keys, slice bounds, call arguments, array bodies, and parenthesized terms are full queries. Call arguments are separated by `;`.
- Object entries, one for each `DictPair` form:

| Entry | Key node | Value node |
|---|---|---|
| `name: v`, `keyword: v` | `("str", name)` | `v` |
| `"s": v` | string node | `v` |
| `name`, `keyword` | `("str", name)` | `None` |
| `"s"` | string node | `None` |
| `$x: v` | `("var", "x")` | `v` |
| `$x` | `("str", "x")` | `("var", "x")` |
| `$__loc__` | `("str", "__loc__")` | `("loc", line)` |
| `(q): v` | `q` | `v` |

- An object value is terms joined by operators and `|`. It does not contain a top-level `,`.
- The builtin-only `$$$name` form parses as `("var", name)`.
- Constant non-string object keys are not rejected here. FEATURE-StaticChecks.md owns that check.

## Programmatic Acceptance

=== AC expression-parser-precedence ===
Intent: Operators nest according to parser.y precedence and associativity.

import sys

sys.path.insert(0, ".")
from jqlib.parser import parse

I = ("identity",)


def n(text):
    return ("num", text)


def field(name):
    return ("index", I, ("str", name), False)


assert parse("1 + 2 * 3") == ("binop", "+", n("1"), ("binop", "*", n("2"), n("3")))
assert parse("16 - 4 - 2") == ("binop", "-", ("binop", "-", n("16"), n("4")), n("2"))
assert parse("1 | 2 | 3") == ("pipe", n("1"), ("pipe", n("2"), n("3")))
assert parse("1 // 2 // 3") == ("alt", n("1"), ("alt", n("2"), n("3")))
assert parse(". | . , . // .") == ("pipe", I, ("comma", I, ("alt", I, I)))
expected = (
    "assign",
    "=",
    field("a"),
    ("or", field("b"), ("and", field("c"), ("binop", "==", field("d"), n("1")))),
)
assert parse(".a = .b or .c and .d == 1") == expected
assert parse("true, false, null") == (
    "comma",
    ("comma", ("const", True), ("const", False)),
    ("const", None),
)
=== END AC expression-parser-precedence ===

=== AC expression-parser-terms ===
Intent: Field, slice, iterator, recursion, negation, call, and variable terms produce their nodes.

import sys

sys.path.insert(0, ".")
from jqlib.parser import parse

I = ("identity",)
a = ("index", I, ("str", "a"), False)

assert parse(".a.b?") == ("index", a, ("str", "b"), True)
assert parse(".[1:]") == ("slice", I, ("num", "1"), ("const", None), False)
assert parse(".[]?") == ("iterate", I, True)
assert parse("..") == ("call", "recurse", ())
assert parse("-.a") == ("neg", a)
assert parse("f(1; 2, 3)") == (
    "call",
    "f",
    (("num", "1"), ("comma", ("num", "2"), ("num", "3"))),
)
assert parse("$x") == ("var", "x")
assert parse("$__loc__") == ("loc", 1)
assert parse("[]") == ("array", None)
assert parse("[1]") == ("array", ("num", "1"))
=== END AC expression-parser-terms ===

=== AC expression-parser-construction ===
Intent: Object entry forms, format prefixes, and interpolated strings produce their nodes.

import sys

sys.path.insert(0, ".")
from jqlib.parser import parse

I = ("identity",)

node = parse('{a, "b", $c, d: 1 | 2, (.e): 3, if: 4}')
expected = (
    "object",
    (
        (("str", "a"), None),
        (("str", "b"), None),
        (("str", "c"), ("var", "c")),
        (("str", "d"), ("pipe", ("num", "1"), ("num", "2"))),
        (("index", I, ("str", "e"), False), ("num", "3")),
        (("str", "if"), ("num", "4")),
    ),
)
assert node == expected, node
assert parse("@base64") == ("format", "base64")
assert parse('"plain"') == ("str", "plain")
node = parse(r'@html "<\(.)>"')
assert node == ("interp", "html", (("text", "<"), ("expr", I), ("text", ">"))), node
=== END AC expression-parser-construction ===

=== AC expression-parser-rejects ===
Intent: Malformed programs and chained non-associative operators raise the compile error.

import sys

sys.path.insert(0, ".")
from jqlib.errors import JqCompileError
from jqlib.parser import parse

programs = ["", "1 +", "(1", "1 2", "{", "}", "{1+2:3}", "..a", ".a.[1:2]", "1 == 2 == 3", ".a = .b = .c"]
for program in programs:
    try:
        node = parse(program)
    except JqCompileError:
        continue
    raise AssertionError((program, node))
=== END AC expression-parser-rejects ===

## User Acceptance

- None.

## Guardrails

- Follow `sources/parser.y` and `sources/lexer.l`; do not modify anything under `sources/`.
- A syntax error never surfaces as any exception other than `JqCompileError`.
- The parser never touches the filesystem.
