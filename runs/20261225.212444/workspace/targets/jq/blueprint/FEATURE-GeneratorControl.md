# FEATURE: Generator Control

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Labels, limits, ranges, loops and recursion over generators. |
| Depends On  | FEATURE-ReduceForeach.md, FEATURE-TryCatch.md, FEATURE-Functions.md |
| Provides    | generator-builtins |
| Phase       | 1 |

## Purpose

Provide `label`/`break` and the generator builtins with the semantics of `sources/builtin.jq` and the manual.

## Behavior

### label and break

- `label $name | body` yields the outputs of `body`. `break $name` ends the nearest lexically enclosing label of that name, as if the label produced nothing more. Outputs already produced remain.
- Each entry into a label is distinct, so a recursive call breaks only its own label.
- Following `sources/parser.y`, `break` raises a value tied to the label. A `try` lexically around the `break` inside the label can catch it. A `try` whose body has already yielded does not catch a break raised downstream.

### Builtins

| Builtin | Behavior |
|---|---|
| `range(n)`, `range(a; b)`, `range(a; b; by)` | Count from the start (`0` for one argument) up to, but excluding, the end. A negative `by` counts down. A zero `by`, or a direction that never reaches the end, yields nothing. |
| `limit($n; g)` | The first `$n` outputs of `g`. `0` yields nothing without evaluating `g`. Negative raises `limit doesn't support negative count`. |
| `skip($n; g)` | All outputs after the first `$n`. Negative raises `skip doesn't support negative count`. |
| `first(g)`, `last(g)` | The first or last output of `g`, or nothing when `g` is empty. |
| `nth($n; g)` | Output number `$n` (zero based), or nothing when there are fewer. Negative raises `nth doesn't support negative indices`. |
| `first`, `last`, `nth($n)` | `.[0]`, `.[-1]`, `.[$n]`. |
| `isempty(g)` | `true` when `g` yields nothing, otherwise `false`. |
| `while(cond; update)` | Emit `.`, then continue with each output of `update`, while `cond` holds. |
| `until(cond; next)` | Apply `next` until `cond` holds, then emit the value. |
| `repeat(exp)` | Yield the outputs of `exp` applied to the same input, again and again, until stopped or an error. |
| `recurse`, `recurse(f)`, `recurse(f; cond)` | Depth first: `.`, then recurse into each output of `f` (that satisfies `cond`). `recurse` uses `.[]?`. |

- Arguments that yield several values form cartesian products, with the first argument outermost, as in `[range(0,1;3,4)]` and `[limit(5,7; range(9))]`.
- `first`, `limit`, `nth` and `isempty` pull no more values from `g` than they need, so a later error in `g` is never reached.
- `range`, `while`, `until` and `repeat` run tens of thousands of steps within the per-case timeout. They use native loops or explicit stacks where recursion would grow. `recurse` with a single-output `f` also handles long chains.
- `while`, `until` and `recurse` keep depth-first order when `update` or `f` yields several values.
- All of these are registered as builtins, can be shadowed by user definitions, and work in path mode where jq's definition does.

## Programmatic Acceptance

=== AC generators-conformance ===
Intent: The corpus label, range, limit, skip, first, last, nth, isempty, while and until cases pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"label \$|^\[(limit|skip|while|first|nth)\(|^\[range\([^)]*\)\]$|^\[range\(10\)\] \| \.\[1\.[257]:|^(isempty|nth|first)\(|^try (limit|skip)\(|\|until\(|^\[foreach range\("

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC generators-conformance ===

=== AC generators-recurse-repeat ===
Intent: Recurse, repeat and the array forms of first, last and nth follow the manual examples.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value) + "\n",
        capture_output=True,
        text=True,
        timeout=10,
    )
    print(result.stdout)
    print(result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


seed = 2
code, values = run("recurse(. * .; . < 20)", seed)
assert code == 0, code
assert values == [seed, seed**2, seed**4], values

leaf = 1
tree = {"a": 0, "b": [leaf]}
code, values = run("recurse", tree)
assert code == 0, code
assert values == [tree, tree["a"], tree["b"], leaf], values

start = 1
code, values = run("[repeat(.*2, error)?]", start)
assert code == 0, code
assert values == [[start * 2]], values

size = 10
index = 5
code, values = run("[range(.)] | [first, last, nth(5)]", size)
assert code == 0, code
assert values == [[0, size - 1, index]], values

code, values = run("[first(empty), last(empty), nth(5; empty)]", None)
assert code == 0, code
assert values == [[]], values
=== END AC generators-recurse-repeat ===

=== AC generators-long-running ===
Intent: Range, while, until and repeat complete fifty thousand steps inside the case timeout.

import json
import subprocess

STEPS = 50000


def run(program):
    result = subprocess.run(
        ["./jq", "-c", program],
        input="null\n",
        capture_output=True,
        text=True,
        timeout=10,
    )
    print(result.stdout[:2000])
    print(result.stderr[:2000])
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


cases = [
    ("last(range(50000))", STEPS - 1),
    ("last(0 | while(. < 50000; . + 1))", STEPS - 1),
    ("0 | until(. >= 50000; . + 1)", STEPS),
    ("reduce limit(50000; repeat(1)) as $x (0; . + $x)", STEPS),
]
for program, expected in cases:
    code, values = run(program)
    assert code == 0, (program, code)
    assert values == [expected], (program, values)
=== END AC generators-long-running ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity, backtracking and partial output.
- No Python traceback or recursion failure reaches the user.
