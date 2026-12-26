---
drydock_blueprint_id: 3ee978db-25a3-46ad-af6f-ff842a602c5c
drydock_core_id: 3ee978db-25a3-46ad-af6f-ff842a602c5c
---
# FEATURE: Ordering Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Sort, group, unique, minimum, maximum, and binary search over arrays using jq's total order. |
| Depends On  | FEATURE-ObjectBuiltins.md |
| Phase       | 2 |

## Purpose

Provide `sort`, `sort_by(f)`, `group_by(f)`, `unique`, `unique_by(f)`, `min`, `max`, `min_by(f)`, `max_by(f)`, and `bsearch(x)`. All of them use the shared value comparison that the comparison operators use. No second ordering is written.

## Behavior

- **Total order:** `null`, `false`, `true`, numbers, strings by codepoint, arrays lexically, then objects. Objects compare their sorted key arrays first, then their values key by key.
- **Keys for `_by` forms:** the key of an element is the array of all outputs of `f` on that element, as in `sources/builtin.jq` (`map([f])`). Several outputs act as primary key, secondary key, and so on.
- **Stability:** sorting is stable. Elements with equal keys keep their input order.
- `group_by(f)` returns arrays of elements with equal keys, ordered by key. Members of a group keep input order.
- `unique` returns the sorted distinct elements. `unique_by(f)` keeps the first element of each group.
- `min` and `min_by(f)` return the first of equal minima. `max` and `max_by(f)` return the last of equal maxima.
- `min`, `max`, `min_by`, and `max_by` on an empty array return `null`.
- `bsearch(x)` searches a sorted array. It returns the index of a match, or `-1 - insertion_point` when `x` is absent. A generator argument produces one result per value.
- `bsearch` on a non-array raises a run-time error whose message has the corpus form `<type> (<value>) cannot be searched from`.
- The other ordering builtins also raise a run-time error when the input is not an array.
- Comparison beyond the depth limit raises the shared comparison's "Comparison too deep" error.

## Programmatic Acceptance

=== AC ordering-corpus-slice ===
Intent: The corpus cases for sorting, grouping, uniqueness, extrema, and binary search pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^sort$|^\(sort_by|^unique|^\[min|bsearch"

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
=== END AC ordering-corpus-slice ===

=== AC ordering-stability-and-ties ===
Intent: Sorting is stable, min_by takes the first of equal minima, and max_by takes the last of equal maxima.
Intent: Two pairs of equal keys with distinct ids make each tie choice observable.
Requires: executable=python3; scope=test

import json
import subprocess

items = [{"k": 1, "id": 1}, {"k": 1, "id": 2}, {"k": 0, "id": 3}, {"k": 0, "id": 4}]
result = subprocess.run(
    ["./jq", "-c", "sort_by(.k), group_by(.k), unique_by(.k), min_by(.k), max_by(.k)"],
    input=json.dumps(items),
    capture_output=True,
    text=True,
    timeout=30,
)
print(result.stdout)
print(result.stderr)
assert result.returncode == 0, result.returncode
outputs = [json.loads(line) for line in result.stdout.splitlines()]
first, second, third, fourth = items
assert outputs == [
    [third, fourth, first, second],
    [[third, fourth], [first, second]],
    [third, first],
    third,
    second,
], outputs
=== END AC ordering-stability-and-ties ===

=== AC ordering-non-array-raises ===
Intent: Ordering builtins applied to a number fail at run time with exit 5.
Requires: executable=python3; scope=test

import subprocess

for program in ["sort", "unique", "group_by(.)", "bsearch(1)"]:
    result = subprocess.run(
        ["./jq", "-c", program], input="5", capture_output=True, text=True, timeout=30
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 5, (program, result.returncode)
    assert result.stdout == "", (program, result.stdout)
=== END AC ordering-non-array-raises ===

## User Acceptance

- None.

## Guardrails

- Use the shared comparison for every ordering decision.
- Preserve input order among elements with equal keys.
- Do not modify any file under `sources/`.
