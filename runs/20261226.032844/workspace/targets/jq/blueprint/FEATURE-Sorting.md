---
drydock_blueprint_id: 1e206ab0-d6dd-45a3-b49c-b5f0662d4f46
drydock_core_id: 1e206ab0-d6dd-45a3-b49c-b5f0662d4f46
---
# FEATURE: Sorting, Grouping, Extrema and Binary Search

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Ordering-based array builtins using the shared jq comparison. |
| Depends On  | FEATURE-Inspection.md |
| Provides    | jqlang.sorting |
| Phase       | 1 |

## Purpose

Add `sort`, `sort_by`, `group_by`, `unique`, `unique_by`, `min`, `max`, `min_by`, `max_by` and `bsearch`.

## Semantics

- All ordering uses the shared jq total order and its depth limit, which raises `Comparison too deep`.
- Sorting is stable.
- The `_by` forms take keys as `map([f])`, so all outputs of `f` are compared as an array.
- `sort` and `sort_by` return the sorted array.
- `group_by(f)` returns arrays of elements with equal keys, ordered by key. Elements keep their input order within a group.
- `unique` and `unique_by(f)` keep the first element of each group in key order.
- `min` and `min_by` take the first of equal minima. `max` and `max_by` take the last of equal maxima. An empty array gives `null`.
- `bsearch(x)` yields, for each output of `x`, an index of `x` in the sorted array, or `-1 - insertion_point` when absent. A non-array input raises `<type> (<value>) cannot be searched from`.
- A non-array input to any of these builtins raises a catchable runtime error.

## Programmatic Acceptance

=== AC sorting-corpus ===
Intent: The interpreter evaluates the corpus programs for sorting, grouping, uniqueness, extrema and binary search.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^sort$|^\(sort_by|^unique$|^\[min, ?max|^bsearch\(|^try \["OK", bsearch'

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
assert tally["pass"] > 0, tally
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC sorting-corpus ===

=== AC sorting-ties ===
Intent: Sorting is stable, groups and unique keys follow key order, and tied extrema pick the first minimum and last maximum.
Suite: scoped

import bisect
import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


rows = [{"k": 2, "id": 0}, {"k": 1, "id": 1}, {"k": 2, "id": 2}, {"k": 1, "id": 3}]
keys = sorted({row["k"] for row in rows})
groups = [[row for row in rows if row["k"] == key] for key in keys]
assert run("sort_by(.k)", rows) == [sorted(rows, key=lambda row: row["k"])]
assert run("group_by(.k)", rows) == [groups]
assert run("unique_by(.k)", rows) == [[group[0] for group in groups]]
assert run("min_by(.k), max_by(.k)", rows) == [groups[0][0], groups[-1][-1]]
haystack = [1, 3, 5]
missing = [0, 4, 6]
expected = [-1 - bisect.bisect_left(haystack, needle) for needle in missing]
assert run("bsearch(0, 4, 6)", haystack) == expected
assert run("bsearch(3)", haystack) == [haystack.index(3)]
=== END AC sorting-ties ===

=== AC sorting-non-array ===
Intent: Sorting a value that is not an array fails at run time with exit status 5.
Suite: scoped

import subprocess
import sys

result = subprocess.run(["./jq", "-c", "sort"], input="1", capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 5, result.returncode
=== END AC sorting-non-array ===

## User Acceptance

- None.

## Guardrails

- Use the single shared jq comparison; do not rely on Python's native ordering of mixed values.
- Do not modify any file under `sources/`.
