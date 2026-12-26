---
drydock_blueprint_id: 9cd33d07-ec04-496d-a932-d91e0f076b66
drydock_core_id: 9cd33d07-ec04-496d-a932-d91e0f076b66
---
# FEATURE: Syntax Parser

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Parse definitions, bindings, patterns, and control forms. |

## Purpose

Extend `jqlib.parser.parse` with the binding and control forms of `sources/parser.y`, using the AST tuple form defined in FEATURE-ExpressionParser.md.

## AST additions

| Source form | Node |
|---|---|
| `def name(p; $q): body; rest` | `("def", name, ("p", "$q"), body, rest)`; no parameters gives `()` |
| `expr as patterns \| body` | `("as", expr, patterns, body)` |
| `label $name \| body` | `("label", name, body)` |
| `break $name` | `("break", name)` |
| `reduce expr as patterns (init; update)` | `("reduce", expr, patterns, init, update)` |
| `foreach expr as patterns (init; update; extract)` | `("foreach", expr, patterns, init, update, extract)`; two parts give `extract` of `None` |
| `if c then a else b end` | `("if", c, a, b)`; `elif` nests another `if` as `b`; no `else` gives `("identity",)` |
| `try body catch handler` | `("try", body, handler)`; no `catch` gives `None` |

`patterns` is a tuple of alternatives in `?//` order. A plain binding has one.

| Pattern | Node |
|---|---|
| `$x` | `("pvar", "x")` |
| `[p, q]` | `("parray", (p, q))` |
| `{...}` | `("pobject", entries)` |

Each object pattern entry is `(key_node, bind_name_or_None, pattern_or_None)`:

| Entry | Triple |
|---|---|
| `$x` | `(("str", "x"), "x", None)` |
| `$x: p` | `(("str", "x"), "x", p)` |
| `name: p`, `keyword: p` | `(("str", name), None, p)` |
| `"s": p` | `(string_node, None, p)` |
| `(q): p` | `(q, None, p)` |

## Binding extent

- `def`, `as`, and `label` are query-level forms. The body or rest extends as far right as possible, across `|` and `,`.
- The source of `as` is the operator expression immediately before it. In `a | b as $x | c` only `b` is bound. In `1 + 2 as $x | c` the source is `1 + 2`.
- The sources of `reduce` and `foreach` are operator expressions, so they hold no top-level `|` or `,`.
- The operands of `try` and `catch` are single terms with their suffixes. `1 + try 2 catch 3 + 4` is `(1 + (try 2 catch 3)) + 4`.
- `if` conditions and branches are full queries. `if`, `reduce`, `foreach`, and `try` are terms and take suffixes and unary minus.
- `break` to an unseen label parses here. FEATURE-StaticChecks.md rejects it.

## Programmatic Acceptance

=== AC syntax-parser-bindings ===
Intent: Definitions, array and object patterns, and pattern alternatives produce their nodes.

import sys

sys.path.insert(0, ".")
from jqlib.parser import parse

I = ("identity",)

node = parse("def f(g; $x): g; f(1; 2)")
assert node == (
    "def",
    "f",
    ("g", "$x"),
    ("call", "g", ()),
    ("call", "f", (("num", "1"), ("num", "2"))),
), node

node = parse(". as [$a, {b: $c}] | $a")
array = ("parray", (("pvar", "a"), ("pobject", ((("str", "b"), None, ("pvar", "c")),))))
assert node == ("as", I, (array,), ("var", "a")), node

node = parse(". as {$a, $b: [$c]} ?// [$a] ?// $d | .")
first = (
    "pobject",
    (
        (("str", "a"), "a", None),
        (("str", "b"), "b", ("parray", (("pvar", "c"),))),
    ),
)
second = ("parray", (("pvar", "a"),))
assert node == ("as", I, (first, second, ("pvar", "d")), I), node
=== END AC syntax-parser-bindings ===

=== AC syntax-parser-extent ===
Intent: Bindings and labels extend rightwards, and try takes only single terms.

import sys

sys.path.insert(0, ".")
from jqlib.parser import parse

I = ("identity",)


def n(text):
    return ("num", text)


node = parse("1 + 2 as $x | $x, . | .")
body = ("pipe", ("comma", ("var", "x"), I), I)
assert node == ("as", ("binop", "+", n("1"), n("2")), (("pvar", "x"),), body), node

node = parse(". | 1 as $x | 2")
assert node == ("pipe", I, ("as", n("1"), (("pvar", "x"),), n("2"))), node

node = parse("label $out | break $out, 1")
assert node == ("label", "out", ("comma", ("break", "out"), n("1"))), node

node = parse("1 + try 2 catch 3 + 4")
inner = ("binop", "+", n("1"), ("try", n("2"), n("3")))
assert node == ("binop", "+", inner, n("4")), node

node = parse("try error // 1")
assert node == ("alt", ("try", ("call", "error", ()), None), n("1")), node
=== END AC syntax-parser-extent ===

=== AC syntax-parser-control ===
Intent: Reduction, both foreach forms, and if with elif produce their nodes.

import sys

sys.path.insert(0, ".")
from jqlib.parser import parse

I = ("identity",)


def n(text):
    return ("num", text)


items = ("iterate", I, False)
pats = (("pvar", "x"),)

node = parse("reduce .[] as $x (0; . + $x)")
assert node == ("reduce", items, pats, n("0"), ("binop", "+", I, ("var", "x"))), node
node = parse("foreach .[] as $x (0; .)")
assert node == ("foreach", items, pats, n("0"), I, None), node
node = parse("foreach .[] as $x (0; .; $x)")
assert node == ("foreach", items, pats, n("0"), I, ("var", "x")), node
node = parse("if 1 then 2 elif 3 then 4 end")
assert node == ("if", n("1"), n("2"), ("if", n("3"), n("4"), I)), node
=== END AC syntax-parser-control ===

=== AC syntax-parser-rejects ===
Intent: Empty patterns and incomplete binding or control forms raise the compile error.

import sys

sys.path.insert(0, ".")
from jqlib.errors import JqCompileError
from jqlib.parser import parse

programs = [
    ". as [] | null",
    ". as {} | null",
    "if . then 1",
    "reduce .[] as $x (0)",
    "label x | .",
    "def f: 1",
    ". as $x",
]
for program in programs:
    try:
        node = parse(program)
    except JqCompileError:
        continue
    raise AssertionError((program, node))
=== END AC syntax-parser-rejects ===

## User Acceptance

- None.

## Guardrails

- Keep every node form and precedence rule of FEATURE-ExpressionParser.md unchanged.
- A syntax error never surfaces as any exception other than `JqCompileError`.
