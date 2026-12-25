---
drydock_blueprint_id: ee4ba62f-3230-4573-a8f1-c0f407bb9fd9
drydock_core_id: ee4ba62f-3230-4573-a8f1-c0f407bb9fd9
---
# FEATURE: Static Checks

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Lexical name resolution and constant checks that reject invalid programs before evaluation. |
| Depends On  | FEATURE-Parser.md |
| Provides    | jqi.checks.check |
| Phase       | 1 |

## Purpose

Reject, at compile time, programs that parse but are statically invalid.

## Interface

`jqi.checks.check(program, functions=frozenset(), variables=frozenset()) -> None`

- `functions` holds the known builtins as `(name, arity)` pairs.
- `variables` holds the global variable names without `$`.
- Invalid programs raise `jqi.lexer.CompileError`.

The caller supplies both sets, so later stories add builtins without editing this stage.

## Name Resolution

- A function is visible by name and arity inside its own body and in the `rest` of its definition.
- A parameter is a zero-arity function in the body. A `$` parameter is also a variable there.
- Variables bound by `as`, `reduce` or `foreach` patterns, from all `?//` alternatives, are visible in the `as` body, or in `update` and `extract`. Sources, `init` and pattern key expressions use the outer scope.
- Function bodies see the variables and labels in scope where they are defined.
- Labels have their own namespace. `break $x` needs a visible `label $x`.
- A program with no main expression is rejected.

## Constants

A node is constant when it is a `Literal`, `[]`, an object with constant string keys and constant values, or a `BinOp` of constants that folds. Folding covers arithmetic on numbers, string concatenation and comparisons. Division or remainder by zero does not fold and remains a runtime error. Any other pairing does not fold. `Neg` is not constant.

Reject:

- a constant non-string object key in construction or in a pattern
- `module` or import metadata that is not constant, or not an object
- an import path that is not a constant string
- every `import` and `include`, even when syntactically valid

No module or data file is ever opened.

## Programmatic Acceptance

=== AC checks-corpus-rejections ===
Intent: The compile-failure programs of the corpus are rejected by parsing or checking.

import sys

sys.path.insert(0, ".")
from jqi.checks import check
from jqi.lexer import CompileError
from jqi.parser import parse

sources = [
    r'"u\vw"', "{(0):1}", "{1+2:3}", "{non_const:., (0):1}", ". as $foo | break $foo",
    ". as [] | null", ". as {} | null", ". as $foo | [$foo, $bar]", ". as {(true):$foo} | $foo",
    "module (.+1); 0", "module []; 0", 'include "a" (.+1); 0', 'include "a" []; 0',
    r'include "\ "; 0', r'include "\(a)"; 0', "%::wat", "{", "}",
]
for source in sources:
    try:
        check(parse(source))
    except CompileError:
        continue
    raise AssertionError(("accepted", source))
=== END AC checks-corpus-rejections ===

=== AC checks-scoping ===
Intent: Undefined or out-of-scope functions, variables and labels are rejected.

import sys

sys.path.insert(0, ".")
from jqi.checks import check
from jqi.lexer import CompileError
from jqi.parser import parse

sources = [
    "f", "length", "def f(a): a; f", "def f: g; def g: 1; f", "def f(a): 1; a", "$x",
    "(1 as $x | $x) | $x", "(label $a | .) | break $a", "1 as $x | break $x",
    "def f($a): 1; $a", "reduce . as $x ($x; .)", "def a: 1;",
]
for source in sources:
    try:
        check(parse(source))
    except CompileError:
        continue
    raise AssertionError(("accepted", source))
=== END AC checks-scoping ===

=== AC checks-accepts ===
Intent: Recursion, parameters, closures, supplied globals and runtime-only errors compile.

import sys

sys.path.insert(0, ".")
from jqi.checks import check
from jqi.parser import parse

sources = [
    "def f: f; .", "def f(g; $v): g, v, $v; f(1; 2)", ". as [$a] ?// $b | $a, $b",
    "label $x | def g: break $x; g", "1 as $y | def h: $y; h", "1/0", "{(1/0): 1}",
    '{("a" + "b"): 1}', "module {a: 1}; .", "reduce .[] as $x (0; . + $x)",
    "foreach .[] as $x (0; . + $x; [$x, .])",
]
for source in sources:
    check(parse(source))
check(parse("$ENV, length, has(1)"), functions={("length", 0), ("has", 1)}, variables={"ENV"})
=== END AC checks-accepts ===

=== AC checks-imports ===
Intent: Valid import and include directives are rejected without opening any file.

import builtins
import io
import sys

sys.path.insert(0, ".")
from jqi.checks import check
from jqi.lexer import CompileError
from jqi.parser import parse

sources = ['import "a" as foo; .', 'include "c"; .', 'import "data" as $d; .']
opened = []

def refuse(*args, **kwargs):
    opened.append(args)
    raise OSError("file access during static check")

saved = builtins.open, io.open
builtins.open = io.open = refuse
try:
    for source in sources:
        try:
            check(parse(source))
        except CompileError:
            continue
        raise AssertionError(("accepted", source))
finally:
    builtins.open, io.open = saved
assert not opened, opened
=== END AC checks-imports ===

## User Acceptance

- None.

## Guardrails

- A constant division by zero is never a compile error.
- No module or data file is opened for any program.
