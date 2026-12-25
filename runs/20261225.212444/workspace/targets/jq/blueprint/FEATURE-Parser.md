# FEATURE: Parser

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Parse every expression form into a syntax tree with upstream precedence. |

## Purpose

`sources/parser.y` is the authority for the grammar, precedence and associativity. The parser
consumes the lexer's tokens. Literal and identity evaluation keep working over the new tree.

## Interface

`jqi.parser.parse(source: str)` returns the syntax tree of the whole program, or raises
`jqi.errors.CompileError`. Nodes are dataclasses in `jqi/ast.py` that compare by structure.
Positions and line numbers are excluded from comparison. Parentheses create no node. Binary
operators, including `|` and `,`, are binary nodes that reflect their associativity.

The parser does not resolve names or check object key constants.

## Precedence

Lowest to highest binding:

| Level | Forms | Associativity |
|-------|-------|---------------|
| 1 | `def` body scope | — |
| 2 | `\|` | right |
| 3 | `,` | left |
| 4 | `//` | right |
| 5 | `=` `\|=` `+=` `-=` `*=` `/=` `%=` `//=` | none |
| 6 | `or` | left |
| 7 | `and` | left |
| 8 | `==` `!=` `<` `>` `<=` `>=` | none |
| 9 | `+` `-` | left |
| 10 | `*` `/` `%` | left |
| 11 | postfix forms | left |

- `try` and `catch` bodies are `Expr`, so `try .a + 1` is `(try .a) + 1`.
- Unary minus applies to a `Term`, including its postfix forms.
- `Expr as Patterns | Query` and `label $name | Query` extend as far right as possible.

## Forms Covered

- `.`, `..`, literals, `true`, `false`, `null`, variables, `$__loc__`, `break $name`.
- Field access `.a`, `."a"`, `.["a"]`, `.a.[0]`; iteration `.[]`; slices `[a:b]`, `[a:]`, `[:b]`;
  each with an optional `?`, and `?` after any term.
- Array construction, and object construction with identifier, keyword, string, `$var`,
  `$var: value`, `(expr): value`, shorthand and `$__loc__` keys. Values may use `|` but not `,`.
  A trailing comma is accepted.
- `as` with variable, array and object patterns, and `?//` alternatives.
- `reduce`, and `foreach` with two or three clauses.
- `if`/`elif`/`else`/`end`, where a missing `else` is identity.
- `try` and `try`/`catch`.
- `label`, `def` with filter and `$value` parameters, and calls with `;`-separated arguments.
- String interpolation, `@format`, and `@format "..."`.
- The `$$$$name` form of `parser.y`, parsed as a variable reference.

A syntax error exits `3` with a diagnostic on stderr. An empty program, or one with only
definitions, has no main expression and is a compile error. Module directive productions are
specified by the module syntax story.

## Programmatic Acceptance

=== AC parser-slice ===
Intent: The corpus programs made of a lone brace are rejected at compile time.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^[{}]$"

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": f"{os.getcwd()}/jq"},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC parser-slice ===

=== AC parser-precedence ===
Intent: Each program parses to the same tree as its explicitly parenthesized form, and a different grouping gives a different tree.

import sys

sys.path.insert(0, ".")
from jqi.parser import parse

same = [
    (".a | .b | .c", ".a | (.b | .c)"),
    (".a, .b | .c", "(.a, .b) | .c"),
    (".a, .b, .c", "(.a, .b), .c"),
    (".a // .b // .c", ".a // (.b // .c)"),
    (".a // .b = .c", ".a // (.b = .c)"),
    (".a = .b or .c", ".a = (.b or .c)"),
    (".a |= . + 1", ".a |= (. + 1)"),
    ("1 or 2 and 3", "1 or (2 and 3)"),
    ("1 and 2 == 3", "1 and (2 == 3)"),
    ("1 == 2 + 3", "1 == (2 + 3)"),
    ("1 + 2 * 3", "1 + (2 * 3)"),
    ("1 - 2 - 3", "(1 - 2) - 3"),
    ("-.a + 1", "(-.a) + 1"),
    ("-.a.b", "-(.a.b)"),
    ("-.a?", "-(.a?)"),
    ("try .a + 1", "(try .a) + 1"),
    ("1 + try 2 catch 3 + 4", "1 + (try 2 catch 3) + 4"),
    ("def a: 0; . | a", "def a: 0; (. | a)"),
    ("1 + 2 as $x | $x", "(1 + 2) as $x | $x"),
    ("1, 2 as $x | $x", "1, (2 as $x | $x)"),
    ("1 as $x | 2, 3", "1 as $x | (2, 3)"),
    ("label $o | 1, 2", "label $o | (1, 2)"),
]
for left, right in same:
    assert parse(left) == parse(right), (left, right)

different = [
    ("1 + 2 * 3", "(1 + 2) * 3"),
    ("1 - 2 - 3", "1 - (2 - 3)"),
    (".a, .b | .c", ".a, (.b | .c)"),
    ("try .a + 1", "try (.a + 1)"),
]
for left, right in different:
    assert parse(left) != parse(right), (left, right)
=== END AC parser-precedence ===

=== AC parser-errors ===
Intent: Malformed programs and chained non-associative operators exit 3 with no output.

import subprocess

programs = [
    "1 +",
    "[1",
    "if 1 then 2",
    "..a",
    "break",
    "try",
    "{1+2:3}",
    ". as [] | null",
    ". as {} | null",
    "%::wat",
    "1 == 2 == 3",
    "1 < 2 < 3",
    ".a = .b = .c",
    "def f(): 1; f",
    "def f: 1;",
]
for program in programs:
    result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True)
    print(program, result.returncode, result.stderr)
    assert result.returncode == 3, (program, result.returncode)
    assert result.stdout == ""
    assert result.stderr != ""
=== END AC parser-errors ===

=== AC parser-corpus ===
Intent: Every runnable corpus program that must compile parses, which covers all syntactic forms the corpus uses.

import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
sys.path.insert(0, ".")
import run_conformance as harness
from jqi.parser import parse

sys.setrecursionlimit(10000)
cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
bad = []
for case in cases:
    if case.expect_failure or case.line in excluded:
        continue
    try:
        parse(case.program)
    except Exception as exc:
        bad.append((case.line, case.program, repr(exc)))
print(f"{len(bad)} programs failed to parse")
for entry in bad[:20]:
    print(entry)
assert not bad
=== END AC parser-corpus ===

## User Acceptance

- None.

## Guardrails

- Compile failures exit `3`, never `5`.
- Do not edit `sources/parser.y` or any other file under `sources/`.
