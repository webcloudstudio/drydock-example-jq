---
drydock_blueprint_id: e6b1de8b-7156-4eb6-9749-6b257e97224f
drydock_core_id: e6b1de8b-7156-4eb6-9749-6b257e97224f
---
# FEATURE: Plain Assignment

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Implement = over path expressions, including array slice assignment. |
| Depends On  | FEATURE-UpdateAssignment.md |
| Provides    | = |
| Phase       | 2 |

## Purpose

Implement plain assignment on the path operations in `jqlib.paths`, following `_assign` in `sources/builtin.jq`.

## Behavior

### a = b

- `b` is evaluated against the original input of the whole expression.
- For each output `$v` of `b`, in order, set `$v` at every path of `a`, one path after another, and emit that one result.
- Each result starts from the original input.
- If `b` produces no output, the expression produces no output.
- If `a` selects no path, the input is emitted unchanged, once per output of `b`.
- Missing containers are created as `setpath` defines.

### Slices and errors

- Assigning an array to an array slice splices it in place of the covered elements.
- Assigning to a string slice raises `Cannot update string slices`.
- Index errors, type errors, and invalid path expressions are the catchable run-time errors of the path operations.
- Results already emitted stay on stdout when a later value raises.

The corpus cases that need `range`, `nan`, or `reverse` run in later stories that provide those builtins.

## Programmatic Acceptance

=== AC plain-assignment-corpus ===
Intent: The core corpus cases for plain assignment pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\.message = |^\.foo = \.bar$|^\.\[2\]\[3\] = 1$"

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
=== END AC plain-assignment-corpus ===

=== AC plain-assignment-edge-corpus ===
Intent: The corpus assignment cases with slices, negative indices, and path errors pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^\.\[-[12]\] = 5$|^try \(\.(foo)?\[|^\.\[2:4\] = |^\.foo\[2\]\.bar = |^def x: \.\[1,2\]|^try \(\(map\(select\(\.a == 1\)\)\[\]\.b\)|^\.\[\] = 1$|^\(\.\[\{\}\] = 0\)\?|^\(\.a as \$x \| \.b\) = |^\.\[\] \| \.error = |\| \.a=999$|^try \("foobar" \| \.\[1\.5:3\.5\]'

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
=== END AC plain-assignment-edge-corpus ===

=== AC plain-assignment-semantics ===
Intent: Each right-hand value from the original input gives one result, and array slices splice.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


assert run(".a = (1, 2)", {}) == [{"a": 1}, {"a": 2}]

value = 7
assert run("(.a, .b) = .c", {"c": value}) == [{"a": value, "b": value, "c": value}]
assert run(".a.x = .y", {"y": value}) == [{"a": {"x": value}, "y": value}]

items = [1, 2, 3, 4]
assert run('.[1:3] = ["p"]', items) == [items[:1] + ["p"] + items[3:]]
assert run(".a = empty", {"a": 1}) == []

original = {"a": 1}
assert run("(.a = 2), .", original) == [{"a": 2}, original]
=== END AC plain-assignment-semantics ===

=== AC plain-assignment-errors ===
Intent: Invalid slice and index assignments exit 5 with no output.

import json
import subprocess

cases = [
    ('.[0:1] = "z"', "abc"),
    (".[1:3] = 5", [1, 2, 3]),
    (".a = 1", [1]),
]
for program, value in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 5, result.returncode
    assert result.stdout == ""
=== END AC plain-assignment-errors ===

## User Acceptance

- None.

## Guardrails

- Evaluate the right side against the original input, never against the value at a left path.
- Emit one result for each right-hand value, in order.
- Never mutate the original input value.
