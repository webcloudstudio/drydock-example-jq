---
drydock_blueprint_id: cd98b915-fe67-416e-88a7-9d8e34ebeb9c
drydock_core_id: cd98b915-fe67-416e-88a7-9d8e34ebeb9c
---
# FEATURE: Ordering

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Sort, group, deduplicate, take extremes and binary-search arrays using jq's total order. |
| Depends On  | FEATURE-Inspection.md |
| Provides    | jq-ordering-builtins |
| Phase       | 1 |

## Purpose

Provide the builtins that depend on the total order of jq values.

## Behavior

The order is that of `jqi.ops.compare`: `null`, `false`, `true`, numbers, strings by codepoint, arrays lexically, then objects by sorted key list and then by values in key order.

The key of an element under `_by(f)` is the array of all outputs of `f` for that element.

| Builtin | Result |
|---|---|
| `sort`, `sort_by(f)` | elements in ascending key order; equal keys keep input order |
| `group_by(f)` | arrays of elements with equal keys, groups in key order, elements in input order |
| `unique`, `unique_by(f)` | the first element of each group, in key order |
| `min`, `min_by(f)` | the smallest element; the first of equals; `null` for an empty array |
| `max`, `max_by(f)` | the largest element; the last of equals; `null` for an empty array |
| `bsearch(x)` | an index of `x` in a sorted array, otherwise `-1 - insertion_point` |

- `bsearch` probes the midpoint `(low + high) // 2` of the remaining range and returns the first equal element it probes.
- `bsearch` gives one result per output of its argument, in order.
- A non-array input is a runtime error. For `bsearch` the message has the form `string ("aa") cannot be searched from`.

## Interfaces

- Comparison comes from `jqi.ops.compare`; this story adds no second ordering.
- Builtins register through `jqi.builtins.register` or the prelude.

## Programmatic Acceptance

=== AC ordering-corpus ===
Intent: The corpus cases for sorting, grouping, uniqueness, extremes and binary search pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^sort$|^unique$|^\[min, ?max|^bsearch\(|^\(sort_by|^try \["OK", bsearch'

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
=== END AC ordering-corpus ===

=== AC ordering-by-keys ===
Intent: `_by` builtins use all outputs of `f` as the key, keep input order among equals, and pick the first minimum and the last maximum.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


rows = [
    {"g": 2, "n": 1, "id": 0},
    {"g": 1, "n": 2, "id": 1},
    {"g": 1, "n": 1, "id": 2},
    {"g": 1, "n": 1, "id": 3},
    {"g": 2, "n": 0, "id": 4},
]
ordered = sorted(rows, key=lambda row: (row["g"], row["n"]))
groups = [[row for row in rows if row["g"] == g] for g in sorted({row["g"] for row in rows})]

code, out = run("sort_by(.g, .n)", rows)
assert code == 0
assert out == [ordered]

code, out = run("group_by(.g), unique_by(.g), min_by(.g), max_by(.g)", rows)
assert code == 0
assert out == [groups, [group[0] for group in groups], groups[0][0], groups[-1][-1]]
=== END AC ordering-by-keys ===

=== AC ordering-search-and-edges ===
Intent: `bsearch` encodes insertion points for absent values, empty arrays give empty or null results, and non-arrays are runtime errors.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


haystack = [10, 20, 30]
code, out = run("bsearch(5, 25, 35, 20)", haystack)
assert code == 0
absent = [-1 - sum(item < needle for item in haystack) for needle in (5, 25, 35)]
assert out == absent + [haystack.index(20)]

code, out = run("sort, unique, min, max", [])
assert code == 0
assert out == [[], [], None, None]

for program, value in [("sort", 5), ("min", 5), ("sort_by(.)", 5), ("bsearch(1)", "aa")]:
    code, out = run(program, value)
    assert code == 5, (program, code)
    assert out == [], program
=== END AC ordering-search-and-edges ===

## User Acceptance

- None.

## Guardrails

- Sorting is stable and uses one total order for every ordering builtin.
- Preserve the order and multiplicity of generated results.
