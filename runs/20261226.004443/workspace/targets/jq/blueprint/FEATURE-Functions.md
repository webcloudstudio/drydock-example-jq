---
drydock_blueprint_id: ed057a69-0024-49be-86cd-30f820094090
drydock_core_id: ed057a69-0024-49be-86cd-30f820094090
---
# FEATURE: User-Defined Functions

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Function definitions, closures, $ parameters, recursion, and the lazily compiled jq prelude. |
| Depends On  | FEATURE-Conditionals.md |
| Provides    | jqlib.prelude |
| Phase       | 2 |

## Purpose

Evaluate `def` with any arity, and establish the package's jq-source builtin library.

## Semantics

- A function is identified by name and arity. `f` and `f(a)` are distinct.
- A filter parameter is a closure. It is evaluated in the caller's lexical scope, with the input present where the parameter is referenced, once per reference.
- A `$a` parameter is shorthand for `def f(a): a as $a | body`. The body runs once per output of the argument. With several `$` parameters, the first is the outermost loop. The name is also callable as the filter `a`.
- This story provides the variable reference needed by `$` parameters. It does not depend on the `as` syntax being evaluated, which belongs to the variables story.
- Scoping is lexical. A body sees the definitions that precede it, its parameters, and itself.
- A redefinition affects only later references. Earlier bodies keep the definition they bound to.
- A nested `def` is visible only within its enclosing expression.
- A user definition shadows a builtin of the same name and arity.
- A reference to an undefined name or arity is a compile error and exits `3`.
- Recursion is allowed. Recursion to a depth of several thousand completes without a Python traceback, using the evaluation model of the generator core.

## Prelude

`jqlib.prelude` holds jq source inside the package, following `sources/builtin.jq`.

- A definition is parsed and compiled only when a program references it, directly or through another builtin.
- Prelude bodies resolve names in the builtin scope. User definitions never change the behavior of a builtin.
- This story seeds it with `map/1` and `select/1`. Later stories add definitions or register native builtins in the same name-and-arity registry.
- The static checks use that registry to decide whether a name is defined.
- Nothing is read from `sources/` at run time.

## Programmatic Acceptance

=== AC functions-corpus ===
Intent: The corpus cases for generator bodies, def precedence against pipe, and many parameters pass.
Suite: scoped
Probe: the corpus must contain at least one program matching SELECT before the run
Probe Count: lines

import json
import os
import re
import subprocess
import sys

SELECT = r"^def (f: \(1000,2000\)|a: 0|f\(a;b;c;d;e;f)"

sys.path.insert(0, "sources")
import run_conformance as harness

probe_cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
probe_matched = [case.program for case in probe_cases if re.search(SELECT, case.program)]
print(f"probe: {len(probe_matched)} corpus programs match {SELECT}")
assert len(probe_matched) > 0, f"probe: selector matched no corpus case: {SELECT}"


def run(program, value):
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout, result.stderr[:500])
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


assert run("def f($a; $b): $a * 10 + $b; [f((1,2); (3,4))]", None) == [[13, 14, 23, 24]]
assert run("def f: (1,2) | . * 10; [f]", None) == [[10, 20]]
assert run("def f: 1 | . + 1; f", None) == [2]
assert run("def f(g): [g, g]; f(1,2)", None) == [[1, 2, 1, 2]]
=== END AC functions-corpus ===

=== AC functions-scoping ===
Intent: Closures, $ parameters, arity, redefinition, and recursion behave lexically.
Suite: scoped

import json
import subprocess

depth = 5000
cases = [
    ("def f: .+1; def g: f; def f: .+100; [g, f]", 1, [2, 101]),
    ("def f: 1; def f(a): a; [f, f(2)]", None, [1, 2]),
    ("def f(a): a, .; [f(.+1)]", 10, [11, 10]),
    ("def foo(f): f|f; [foo(.*2)]", 5, [20]),
    ("def outer(x): def inner(x): x + 1; inner(x * 10); [outer(.)]", 2, [21]),
    ("def f($a; $b): $a * 10 + $b; [f((1,2); (3,4))]", None, [13, 14, 23, 24]),
    ("def f($a): [$a, a]; f(.)", 3, [3, 3]),
    ("def fac: if . <= 1 then 1 else . * ((. - 1) | fac) end; [.[] | fac]", [1, 2, 3, 4], [1, 2, 6, 24]),
    (f"def f: if . < {depth} then . + 1 | f else . end; f", 0, depth),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr[:500])
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == [expected], program

for program in ("def f: g; def g: 1; f", "def f(a): a; f", "def f: def g: 1; g; g"):
    result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True)
    print(program, result.returncode, result.stderr)
    assert result.returncode == 3, program
=== END AC functions-scoping ===

=== AC functions-prelude ===
Intent: The map and select builtins work, can be shadowed, and ignore user redefinitions inside their bodies.
Suite: scoped

import json
import subprocess

cases = [
    ("map(select(. >= 2))", [1, 5, 3, 0, 7], [5, 3, 7]),
    ("map(., .)", [1, 2], [1, 1, 2, 2]),
    ("def map(f): 7; map(.)", [1], 7),
    ("def empty: 7; [.[] | select(.)]", [1, False, 2], [1, 2]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == [expected], program
=== END AC functions-prelude ===

## User Acceptance

- None.

## Guardrails

- Do not evaluate a filter argument eagerly or cache its outputs.
- Preserve generator ordering and backtracking through function calls.
- Do not read `sources/builtin.jq` at run time, and do not modify anything under `sources/`.
