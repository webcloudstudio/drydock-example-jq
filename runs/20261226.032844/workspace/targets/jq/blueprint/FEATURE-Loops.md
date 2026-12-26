---
drydock_blueprint_id: 9df10499-e416-4d90-b45d-d583fca4269a
drydock_core_id: 9df10499-e416-4d90-b45d-d583fca4269a
---
# FEATURE: Loops

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Implement range, while, until, repeat and recurse without stack growth on long chains. |

## Purpose

Provide `jqlang.loops`: the looping generators of `sources/builtin.jq`, built on limiting and slices.

## Trigger

A call to `range/1,2,3`, `while/2`, `until/2`, `repeat/1`, or `recurse/0,1,2`.

## Sequence

1. `range` evaluates its arguments against the input and runs once per combination of their outputs, with the first argument varying slowest.
2. `range($x)` is `range(0; $x)`. `range($from; $upto)` steps by one and excludes `$upto`.
3. `range($init; $upto; $by)` counts up while below `$upto` for a positive step, down while above it for a negative step, and yields nothing for a zero step.
4. `while(cond; update)` emits `.` and continues with each `update` output while `cond` is truthy.
5. `until(cond; next)` emits `.` when `cond` is truthy and otherwise applies `next` and repeats.
6. `repeat(exp)` yields every output of `exp` on the same input, then repeats until an error or an outer consumer stops it.
7. `recurse(f)` emits `.`, then recurses into each output of `f`. `recurse(f; cond)` recurses only into outputs satisfying `cond`. `recurse` is `recurse(.[]?)`.

## Rules

- Semantics match `sources/builtin.jq`. The implementation runs long single-output chains iteratively, for example with an explicit stack of live generators, so loop length never grows the Python stack.
- Branching updates keep depth-first, left-to-right order.
- `multi-output` conditions branch per value, as the jq definitions do.
- `nan` is resolvable for the NaN slice programs. Define it here if no earlier block has.

## Reads

- The input value and the lexical scope.

## Writes

- None.

## Programmatic Acceptance

=== AC loops-order ===
Intent: Loop builtins keep jq stream order, including branching updates and a zero range step.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.split("\n") if line]


tree = {"a": 0, "b": [1]}
cases = [
    ("[range(0; 10; 0)]", None, [[]]),
    ("[while(. < 3; . + 1, . + 2)]", 0, [[0, 1, 2, 2]]),
    ("[recurse(. * .; . < 20)]", 2, [[2, 4, 16]]),
    ("[recurse]", tree, [[tree, tree["a"], tree["b"], tree["b"][0]]]),
    ("[repeat(. * 2, error)?]", 1, [[2]]),
    ("[limit(3; repeat(. * 2))]", 1, [[2, 2, 2]]),
    ("[.,1] | until(.[0] < 1; [.[0] - 1, .[1] * .[0]]) | .[1]", 4, [24]),
]
for program, value, expected in cases:
    values = run(program, value)
    assert values == expected, (program, values)
=== END AC loops-order ===

=== AC loops-long-chains ===
Intent: Chains of one hundred thousand steps complete without exhausting the stack.

import json
import subprocess
import sys

steps = 100000


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=60,
    )
    print(program, result.returncode, result.stdout[:2000])
    print(result.stderr[:2000], file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return json.loads(result.stdout)


assert run(f"reduce range({steps}) as $x (0; . + 1)", None) == steps
assert run(f"reduce while(. < {steps}; . + 1) as $x (0; . + 1)", 0) == steps
assert run(f"until(. >= {steps}; . + 1)", 0) == steps
chain = f"reduce recurse(if . < {steps} then . + 1 else empty end) as $x (0; . + 1)"
assert run(chain, 0) == steps + 1
seed = 7
assert run(f"last(limit({steps}; repeat(.)))", seed) == seed
=== END AC loops-long-chains ===

## User Acceptance

- None.

## Guardrails

- Loop length never grows the stack for single-output chains.
- Preserve generator ordering, multiplicity and partial output.
- Do not modify any file under `sources/`.
