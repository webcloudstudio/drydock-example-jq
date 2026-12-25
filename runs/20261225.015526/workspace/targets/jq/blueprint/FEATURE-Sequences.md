---
drydock_blueprint_id: 8ac74579-94f8-430c-a71a-d69406260376
drydock_core_id: 8ac74579-94f8-430c-a71a-d69406260376
---
# FEATURE: Sequence Generators

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Generate sequences with range, while, until, repeat and recurse following builtin.jq. |
| Depends On  | FEATURE-Functions.md |
| Provides    | jq-sequences |
| Phase       | 1 |

## Purpose

Story FLOW-005 provides the sequence generators. Their semantics are those of `sources/builtin.jq`. Each may be a `jqi.prelude` definition or a native generator registered through `jqi.builtins.register`.

## Behavior

| Builtin | Semantics |
|---|---|
| `range($upto)` | `range(0; $upto)` |
| `range($from; $upto)` | Counts from `$from` by 1 while below `$upto` |
| `range($from; $upto; $by)` | A positive `$by` counts while below `$upto`, a negative one while above it, and zero yields nothing |
| `while(cond; update)` | Emits `.` while `cond` holds, then applies `update` |
| `until(cond; next)` | Emits the first value for which `cond` holds, applying `next` otherwise |
| `repeat(exp)` | Emits the outputs of `exp` applied to `.`, again and again, until an error or a consumer stops it |
| `recurse` | `recurse(.[]?)` |
| `recurse(f)` | Emits `.`, then recurses into each output of `f` |
| `recurse(f; cond)` | Recurses only into outputs of `f` that satisfy `cond` |

- Range arguments that yield several values form a cartesian product. The first argument varies slowest and the last varies fastest.
- A non-numeric `range` bound raises a runtime error.
- Fractional bounds and steps are allowed.
- All generators are lazy and emit each value as it is produced.
- Single-output tail recursion in `range`, `while`, `until`, `repeat` and `recurse` runs in constant Python stack depth. A loop or an explicit work stack satisfies this. Raising the recursion limit does not.
- Branching outputs keep jq's depth-first order.

## Programmatic Acceptance

=== AC flow005-corpus ===
Intent: The corpus range, while and until cases pass, including cartesian products over range arguments.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\[range\([-0-9,;]+\)\]$|^\[while\(|\|until\("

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
=== END AC flow005-corpus ===

=== AC flow005-recurse-repeat ===
Intent: recurse visits values depth first, repeat ends on error, and a non-numeric range bound fails.
Requires: executable=python3; scope=test

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value),
        capture_output=True, text=True, timeout=60,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


leaf = {"foo": []}
middle = {"foo": [leaf]}
root = {"foo": [leaf, middle]}
assert run("recurse(.foo[])", root) == (0, [root, leaf, middle, leaf])

tree = {"a": 0, "b": [1]}
assert run("recurse", tree) == (0, [tree, 0, [1], 1])
assert run("recurse(. * .; . < 20)", 2) == (0, [2, 4, 16])
assert run("[repeat(. * 2, error)?]", 1) == (0, [[2]])
assert run("[range(0; 1; 0.25)]", None) == (0, [[0, 0.25, 0.5, 0.75]])
assert run("[range(0; 5; 0)]", None) == (0, [[]])
assert run("range(.; 3)", "a") == (5, [])
=== END AC flow005-recurse-repeat ===

=== AC flow005-constant-depth ===
Intent: One hundred thousand steps of each single-output generator complete without stack exhaustion.
Requires: executable=python3; scope=test

import json
import subprocess

count = 100000
sequence = list(range(count))
cases = [
    ("range(0; 100000)", sequence),
    ("range(0; 100000; 1)", sequence),
    ("while(. < 100000; . + 1)", sequence),
    ("recurse(. + 1; . < 100000)", sequence),
    ("until(. >= 100000; . + 1)", [count]),
]
for program, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input="0",
        capture_output=True, text=True, timeout=120,
    )
    print(program, result.returncode, result.stdout[-200:], result.stderr[-2000:])
    assert result.returncode == 0
    assert [json.loads(line) for line in result.stdout.split("\n") if line] == expected
=== END AC flow005-constant-depth ===

=== AC flow005-repeat-stream ===
Intent: repeat streams output incrementally and keeps running for many iterations.
Requires: executable=python3; scope=test

import json
import subprocess
import threading

value = 1
count = 100000
process = subprocess.Popen(
    ["./jq", "-c", "repeat(.)"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
)
timer = threading.Timer(60, process.kill)
timer.start()
try:
    process.stdin.write(json.dumps(value))
    process.stdin.close()
    lines = []
    for _ in range(count):
        line = process.stdout.readline()
        if not line:
            break
        lines.append(line)
finally:
    timer.cancel()
    process.kill()
    process.wait()
print(f"received {len(lines)} lines")
assert len(lines) == count
assert all(json.loads(line) == value for line in lines)
=== END AC flow005-repeat-stream ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity and backtracking.
- Never collect a whole sequence into a list before emitting it.
- Do not edit any file under `sources/`.
