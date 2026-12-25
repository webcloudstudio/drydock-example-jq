# FEATURE: Reduce and Foreach

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Accumulation with `reduce` and `foreach`. |
| Depends On  | FEATURE-Variables.md, FEATURE-Conditionals.md |
| Provides    | reduce-foreach |
| Phase       | 1 |

## Purpose

Evaluate `reduce source as P (init; update)` and `foreach source as P (init; update; extract)` as the manual and `sources/parser.y` define them.

## Behavior

- `source` and `init` receive the input of the whole expression. For each output of `init`, the source is iterated from the start and the results follow in `init` order. An empty `init` produces nothing.
- `update` receives the current state as its input, with the pattern variables bound to the current source value.

### reduce

- After each item the state is the last output of `update`, or `null` when `update` produces nothing.
- When the source is exhausted, the final state is emitted once. An empty source emits the `init` value.

### foreach

- Every output of `update` becomes the state and passes through `extract`, in order. `extract` receives that state as input and can see the pattern variables.
- An omitted `extract` is the identity filter.
- All outputs of one `update` run are computed from the state held before that item. The last one is carried to the next item.

### Both

- Array and object destructuring patterns work.
- Errors and breaks raised by any part propagate. Outputs already emitted by `foreach` remain.
- The construct can be used in value and path mode.
- Items are processed in a loop, with no recursion per item. `foreach` emits lazily, so a consumer can stop it early.

## Programmatic Acceptance

=== AC reduce-foreach-conformance ===
Intent: The corpus reduce and foreach cases that need only variables and operators pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(reduce (\.|\[\[)|\[-?reduce |\[ ?-?foreach -?\.\[\]|foreach \.\[\])"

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
=== END AC reduce-foreach-conformance ===

=== AC reduce-foreach-state ===
Intent: Reduce keeps the last update output, foreach emits every one, and both handle a long input without exhausting the stack.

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
    print(result.stdout[:2000])
    print(result.stderr[:2000])
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


items = [1, 2]
code, values = run("reduce .[] as $x (0; . + $x, . + $x * 10)", items)
assert code == 0, code
state = 0
for x in items:
    state = state + x * 10
assert values == [state], values

code, values = run("[foreach .[] as $x (0; . + $x, . + $x * 10)]", items)
assert code == 0, code
state = 0
emitted = []
for x in items:
    outputs = [state + x, state + x * 10]
    emitted.extend(outputs)
    state = outputs[-1]
assert values == [emitted], values

code, values = run("reduce .[] as $x (0; empty)", items)
assert code == 0, code
assert values == [None], values

starts = [0, 100]
code, values = run("reduce .[] as $x (0, 100; . + $x)", items)
assert code == 0, code
assert values == [start + sum(items) for start in starts], values

long_input = list(range(50000))
code, values = run("reduce .[] as $x (0; . + $x)", long_input)
assert code == 0, code
assert values == [sum(long_input)], values

code, values = run(
    "reduce foreach .[] as $x (0; . + $x) as $s (0; $s)", long_input
)
assert code == 0, code
assert values == [sum(long_input)], values
=== END AC reduce-foreach-state ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity and partial output.
