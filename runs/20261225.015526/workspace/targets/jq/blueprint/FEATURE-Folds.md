---
drydock_blueprint_id: c35f3f50-3dde-4c40-bf74-db5d84ab34f4
drydock_core_id: c35f3f50-3dde-4c40-bf74-db5d84ab34f4
---
# FEATURE: Folds with reduce and foreach

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Fold streams with reduce and foreach, including destructuring patterns and path tracking. |
| Depends On  | FEATURE-Functions.md |
| Provides    | jq-folds |
| Phase       | 1 |

## Purpose

Story FLOW-003 compiles the `reduce` and `foreach` syntax forms into generator closures. It consumes the pattern binding of `jq-bindings` and the `jqi.prelude` loading.

## Behavior

### Common rules

- The forms are `reduce SRC as PAT (INIT; UPDATE)` and `foreach SRC as PAT (INIT; UPDATE; EXTRACT)`. An omitted `EXTRACT` is identity.
- `INIT` runs on the fold's input. Each `INIT` output starts an independent fold over a fresh run of `SRC`, in output order. No `INIT` output means no fold output.
- `SRC` runs on the fold's input, not on the state.
- For each `SRC` value, `PAT` binds its variables and `UPDATE` runs with the state as input. The bindings are visible in `UPDATE` and `EXTRACT`.

### reduce

- The state becomes the last output of `UPDATE`, or `null` when `UPDATE` yields nothing.
- When `SRC` is exhausted, the fold emits the state once. An empty `SRC` emits the initial value.

### foreach

- Each `UPDATE` output becomes the state in turn and is passed to `EXTRACT`. Every `EXTRACT` output is emitted immediately.
- When `UPDATE` yields nothing, nothing is emitted and the state is unchanged.
- Outputs are lazy, so a consumer that stops early never reaches later `SRC` values.

### Iteration and path mode

- Elements are consumed by a loop. Python stack depth does not grow with the number of `SRC` values.
- In path mode the state carries its path together with its value. `INIT`, `UPDATE` and `EXTRACT` are path-tracked, and `SRC` and pattern bindings are not. `FEATURE-Paths.md` verifies this behavior.
- Errors raised by `SRC`, `INIT`, `UPDATE` or `EXTRACT` propagate after the outputs already emitted.

## Programmatic Acceptance

=== AC flow003-corpus ===
Intent: The corpus reduce and foreach cases that need only earlier capabilities pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^reduce (\.|\[\[)|^foreach \.|^\[reduce |^\[-reduce |^\[-foreach |^\[foreach \.|^\[ foreach "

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
=== END AC flow003-corpus ===

=== AC flow003-state-rules ===
Intent: Multiple and empty init or update outputs drive the fold state as specified.
Requires: executable=python3; scope=test

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value),
        capture_output=True, text=True, timeout=60,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0
    return [json.loads(line) for line in result.stdout.split("\n") if line]


pair = [1, 2]
assert run("reduce .[] as $x (0, 10; . + $x)", pair) == [sum(pair), 10 + sum(pair)]
assert run("reduce .[] as $x (0; . + $x, . + 2 * $x)", pair) == [6]
assert run("reduce .[] as $x (0; empty)", pair) == [None]
assert run("reduce .[] as $x (7; . + $x)", []) == [7]
assert run("[reduce .[] as $x (empty; . + $x)]", pair) == [[]]
assert run("foreach .[] as $x (0; . + $x, . + 2 * $x)", pair) == [1, 2, 4, 6]
assert run("foreach .[] as $x (0; if $x == 2 then empty else . + $x end)", [1, 2, 3]) == [1, 4]
assert run("reduce .[] as [$i, $j] (0; . + $i * $j)", [[1, 2], [3, 4], [5, 6]]) == [44]
=== END AC flow003-state-rules ===

=== AC flow003-long-stream ===
Intent: A fold over a long stream completes without exhausting the Python stack.
Requires: executable=python3; scope=test

import json
import subprocess

values = list(range(100000))
for program, expected in [
    ("reduce .[] as $x (0; . + $x)", [sum(values)]),
    ("foreach .[] as $x (0; . + 1; if . == 100000 then . else empty end)", [len(values)]),
]:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(values),
        capture_output=True, text=True, timeout=60,
    )
    print(program, result.returncode, result.stdout[:200], result.stderr[-2000:])
    assert result.returncode == 0
    assert [json.loads(line) for line in result.stdout.split("\n") if line] == expected
=== END AC flow003-long-stream ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity, backtracking and partial output before an error.
- Do not materialize the whole `SRC` stream before folding.
- Do not edit any file under `sources/`.
