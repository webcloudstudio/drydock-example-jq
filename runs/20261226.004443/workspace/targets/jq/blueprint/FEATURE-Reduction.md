---
drydock_blueprint_id: a0f1b744-501b-4001-b718-a92cb5a03a9a
drydock_core_id: a0f1b744-501b-4001-b718-a92cb5a03a9a
---
# FEATURE: Reduction

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Evaluate reduce and foreach as iterative generators with pattern bindings. |
| Depends On  | FEATURE-Functions.md, FEATURE-Variables.md |
| Provides    | reduce, foreach |
| Phase       | 2 |

## Purpose

Implement the evaluation of `reduce SOURCE as PATTERN (INIT; UPDATE)` and `foreach SOURCE as PATTERN (INIT; UPDATE; EXTRACT)` for the AST nodes the parser already produces.

## Behavior

### reduce

- `INIT` is evaluated against the input of the `reduce` expression. Each `INIT` output starts its own fold and produces exactly one result, in `INIT` output order.
- For each `SOURCE` output, bind `PATTERN`, then run `UPDATE` with the current state as its input.
- The new state is the last output of `UPDATE`. If `UPDATE` produces no output, the state is `null`.
- After `SOURCE` is exhausted, emit the state. An empty `SOURCE` emits the `INIT` value.

### foreach

- `INIT` outputs each start their own iteration, in order.
- For each `SOURCE` output, run `UPDATE` with the state held before this item. Every `UPDATE` output is passed to `EXTRACT`, and every `EXTRACT` output is emitted immediately. The last `UPDATE` output is carried to the next item.
- An omitted `EXTRACT` is the identity filter.
- If `UPDATE` produces no output for an item, nothing is emitted for that item and the carried state is `null`.

### Binding and control

- `SOURCE` is evaluated against the input of the whole expression.
- Variables bound by `PATTERN`, including array and object patterns, are visible to `UPDATE` and `EXTRACT`.
- Outputs already emitted by `foreach` stay emitted when a later item raises.
- `SOURCE` is consumed lazily, one item at a time.
- Both forms iterate over `SOURCE` with a loop. Stack depth does not grow with the number of items.

## Programmatic Acceptance

=== AC reduction-corpus ===
Intent: The corpus reduce and foreach cases that need only earlier capabilities pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^reduce (\.\[\]|\[\[|\. as)|^\[foreach \.\[\]|^foreach \.\[\]|^\[-?reduce|^\[-foreach"

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": os.path.abspath("jq")},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC reduction-corpus ===

=== AC reduction-state-rules ===
Intent: Multiple init and update outputs, empty updates, and partial output before an error follow the reduction rules.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


data = [1, 2, 3, 4]
total = sum(data)

code, out = run("reduce .[] as $x (0, 100; . + $x)", data)
assert code == 0
assert out == [total, 100 + total], out

code, out = run("reduce .[] as $x (0; . + $x, . + $x * 10)", data)
assert code == 0
assert out == [10 * total], out

code, out = run("reduce .[] as $x (0; empty)", data)
assert code == 0
assert out == [None], out

code, out = run("reduce empty as $x (7; . + 1)", data)
assert code == 0
assert out == [7], out

expected = []
state = 0
for x in data:
    expected.extend([state + x, state + 100])
    state = state + 100
code, out = run("[foreach .[] as $x (0; . + $x, . + 100; .)]", data)
assert code == 0
assert out == [expected], out

expected = []
state = 0
for x in data:
    state += x
    expected.extend([state * 10, x])
code, out = run("[foreach .[] as $x (0; . + $x; . * 10, $x)]", data)
assert code == 0
assert out == [expected], out

code, out = run('foreach .[] as $x (0; if $x > 2 then error("stop") else . + $x end)', data)
assert code == 5
assert out == [data[0], data[0] + data[1]], out

pairs = [[2, 3], [4, 5]]
code, out = run("reduce .[] as [$a, $b] (0; . + $a * $b)", pairs)
assert code == 0
assert out == [sum(a * b for a, b in pairs)], out
=== END AC reduction-state-rules ===

=== AC reduction-long-source ===
Intent: Reduce and foreach complete over twenty thousand items without exhausting the stack.

import json
import subprocess

data = list(range(20000))
cases = [
    ("reduce .[] as $x (0; . + $x)", sum(data)),
    ("reduce (foreach .[] as $x (0; . + 1)) as $n (0; $n)", len(data)),
]
for program, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(data),
        capture_output=True,
        text=True,
        timeout=10,
    )
    print(program, result.returncode, result.stderr)
    assert result.returncode == 0, result.returncode
    assert json.loads(result.stdout) == expected
=== END AC reduction-long-source ===

## User Acceptance

- None.

## Guardrails

- Do not implement `reduce` or `foreach` with per-item recursion.
- Do not collect the whole `SOURCE` stream before the first update.
- Preserve generator ordering, multiplicity, and partial output before a run-time error.
