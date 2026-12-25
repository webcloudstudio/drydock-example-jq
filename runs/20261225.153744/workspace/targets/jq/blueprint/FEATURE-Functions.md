---
drydock_blueprint_id: 3b434560-8545-4e73-a883-af12740e0514
drydock_core_id: 3b434560-8545-4e73-a883-af12740e0514
---
# FEATURE: Functions

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | User-defined jq functions with closures and recursion, plus the on-demand jq-source builtin prelude, starting with map and select. |
| Depends On  | FEATURE-Bindings.md |
| Provides    | jqi.builtins prelude, jq user functions |
| Phase       | 1 |

## Purpose

Evaluate `def` in every form the grammar allows. Provide the mechanism that later stories use to add builtins written in jq.

## Definitions and scope

- A function is identified by name and arity. `f/0`, `f/1` and `f/2` are separate functions.
- Scope is lexical. A body sees the variables, labels and functions visible where it is defined, plus itself and its parameters.
- A redefinition affects only references that follow it. Earlier bodies keep the definition they saw.
- A `def` may appear wherever the grammar allows a query, and is visible only to the rest of that query.
- A user definition overrides a builtin of the same name and arity for later references.
- A wrong arity or an undefined name stays a compile error (exit `3`), as FEATURE-StaticChecks.md defines.

## Parameters

- A filter parameter `f` is a closure over the caller's environment. It is re-evaluated at each use, against the input at that use. Its outputs keep generator order.
- A `$name` parameter is shorthand for `name as $name |` around the body. The parameter is usable both as `$name` and as the filter `name`.
- Several `$name` parameters produce a cartesian product. The first parameter is the outermost loop.
- Arguments are passed without evaluating them at the call site, except through the `$name` shorthand.

## Recursion

- A function may call itself. Each call gets its own bindings.
- Backtracking through a call resumes inside the callee with the bindings of that call.
- A call in tail position whose step has a single output should not grow the stack without bound.
- Recursion at least 10000 calls deep completes.
- Runaway recursion ends with a diagnostic on stderr and exit `5`. It never shows a Python traceback and never crashes the process.

## Path mode

A function call and a filter argument are transparent to path mode. Path tracking continues through the callee, so path builtins added later work through user functions.

## Builtin prelude

- The `jqi` package holds a prelude of definitions written in jq, adapted from `sources/builtin.jq`. The package owns this text. The product never reads `sources/` at run time.
- Only definitions that a program references, directly or through another prelude definition, are parsed and compiled. Startup stays fast as the prelude grows.
- Names inside a prelude body resolve against builtins and other prelude definitions, never against user definitions.
- Later stories add definitions to the same prelude.
- This story adds `map(f)` as `[.[] | f]` and `select(f)`, which yields its input once for each truthy output of `f`.
- `if` is delivered by FEATURE-Conditionals.md. At this story, `select` must work using only what already exists, for example as a native builtin registered with `jqi.interp.register_builtin`.

## Corpus coverage

The scoped criterion selects the `def` cases that need no later capability, and the `map(. == 1)` case. The `def fac` case needs conditionals and belongs to FEATURE-Conditionals.md. The `def` cases that use assignment belong to the assignment story.

## Programmatic Acceptance

Intent: Filter parameters are re-evaluated closures over the caller, $name parameters form a cartesian product, and redefinition is lexical.
Intent: Each program isolates one of these rules with small numbers, so a wrong result points at the single rule that broke.

=== AC eval005-closures-and-scope ===
"""
Intent: Filter parameters are re-evaluated closures over the caller, $name parameters form a cartesian product, and redefinition is lexical.
Intent: Each closure, product and redefinition fixture isolates one scoping rule, so a broken rule changes its single expected output.
"""

import json
import subprocess
import sys

cases = [
    ("def twice(f): f | f; 5 | twice(. * 2)", [20]),
    ("def apply(f): 100 as $x | f; 7 as $x | apply($x)", [7]),
    ("def pair($a; $b): [$a, $b]; pair(1, 2; 3, 4)", [[1, 3], [1, 4], [2, 3], [2, 4]]),
    ("def f: 1; def g: f; def f: 2; [g, f]", [[1, 2]]),
]
for program, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input="null\n", capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    observed = [json.loads(line) for line in result.stdout.split("\n") if line]
    assert observed == expected, (program, observed)
=== END AC eval005-closures-and-scope ===

Intent: map and select work, a user definition overrides a builtin, and a user definition never changes what a prelude body means.
Intent: The redefined empty fixture is what select(false) depends on through the prelude, so the output stays [] only if the prelude resolves against builtins; a user-definition leak changes that output.

=== AC eval005-prelude-resolution ===
"""
Intent: map and select work, a user definition overrides a builtin, and a user definition never changes what a prelude body means.
Intent: The fixture redefines empty, which select(false) depends on through the prelude, so the output stays [] only if the prelude resolves against builtins rather than user definitions.
"""

import json
import subprocess
import sys

cases = [
    ("map(select(. >= 2))", [1, 5, 3, 0, 7], [[5, 3, 7]]),
    ("def map(f): 7; map(.)", [1], [7]),
    ("def empty: 5; [select(false)]", None, [[]]),
]
for program, value, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    observed = [json.loads(line) for line in result.stdout.split("\n") if line]
    assert observed == expected, (program, observed)
=== END AC eval005-prelude-resolution ===

Intent: Tail recursion to depth 10000 completes, runaway recursion exits 5 without a traceback, and a wrong arity is a compile error.
Intent: The depth of 10000 is the story's stated minimum, and the unbounded self-addition shows that runaway recursion is caught as exit 5 instead of a Python traceback.

=== AC eval005-recursion-limits ===
"""
Intent: Tail recursion to depth 10000 completes, runaway recursion exits 5 without a traceback, and a wrong arity is a compile error.
Intent: The 10000 depth fixture sits on the stated minimum and the unbounded addition exercises the runaway path, so each boundary is checked at its own value.
"""

import json
import subprocess
import sys

deep = "def down: select(. <= 0), (select(. > 0) | . - 1 | down); down"
result = subprocess.run(["./jq", "-c", deep], input="10000\n", capture_output=True, text=True, timeout=60)
print(result.returncode, result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
assert [json.loads(line) for line in result.stdout.split("\n") if line] == [0]

runaway = subprocess.run(["./jq", "-c", "def f: 1 + f; f"], input="null\n", capture_output=True, text=True, timeout=60)
print(runaway.returncode, runaway.stderr[-2000:], file=sys.stderr)
assert runaway.returncode == 5, runaway.returncode

arity = subprocess.run(["./jq", "-c", "def f(x): x; f"], input="null\n", capture_output=True, text=True, timeout=30)
print(arity.returncode, arity.stderr, file=sys.stderr)
assert arity.returncode == 3, arity.returncode
=== END AC eval005-recursion-limits ===

Intent: User-defined functions behave as this story declares for the constructs it owns, covering multi-argument filters, redefinition, a closure re-evaluated per use, and map keeping repeated outputs.
Intent: The redefinition, closure-per-use and map fixtures each isolate one rule, so the expected outputs 2, 5 and [true,false,true] change if that rule breaks.

=== AC eval005-corpus-functions ===
"""
Intent: User-defined functions behave as this story declares for the constructs it owns; the fixtures cover multi-argument filters, redefinition, a closure re-evaluated per use (3 becomes 5), and map keeping repeated outputs.
Intent: The redefinition, closure-per-use and map fixtures each isolate one rule, so the expected outputs 2, 5 and [true,false,true] change if that rule breaks.
Probe: the corpus selector matches at least one case in sources/jq.test. It is read in process through the harness parser before any build runs, and the harness is not launched.
"""

import json
import re
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r'^def f: \. \+ 1; def g:|^def f: \(1000,2000\); f$|^def f\(a;b;c;d;e;f\):|^def f: 1; def g: f, def f: 2;|^def a: 0; \. \| a$|^def f\(a;b;c;d;e;f;g;h;i;j\):|^def f\(x\): x \| x;|^def f: \.\+1; def g: f;|^def id\(x\):x;|^def x\(a;b\): a as|^\[\[20,10\]\[1,0\] as \$x \| def f:|^map\(\. == 1\)$'

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
matched = [case for case in cases if re.search(SELECT, case.program)]
print(f"selector matched {len(matched)} corpus cases")
assert len(matched) > 0, SELECT


def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


def outputs(result):
    return [json.loads(line) for line in result.stdout.split("\n") if line]


checks = [
    ("def f(a;b): a + b; f(1;2)", None, [3]),
    ("def f: 1; def f: 2; f", None, [2]),
    ("def id(x): x; [id(1,2)]", None, [[1, 2]]),
    ("def f(x): x | x; 3 | f(. + 1)", None, [5]),
    ("map(. == 1)", [1, 2, 1], [[True, False, True]]),
]
for program, value, expected in checks:
    result = run(program, value)
    assert result.returncode == 0, (program, result.returncode)
    assert outputs(result) == expected, (program, outputs(result))
=== END AC eval005-corpus-functions ===

## User Acceptance

- None.

## Guardrails

- Never leak a Python `RecursionError` or traceback.
- Never let a user definition change the meaning of a prelude body.
- Do not evaluate a filter argument once and reuse its result.
- Use only the Python standard library. Do not modify any file under `sources/`.
