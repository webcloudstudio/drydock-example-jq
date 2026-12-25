---
drydock_blueprint_id: 32a92ef7-3158-49ee-9ab9-2188781fa84b
drydock_core_id: 32a92ef7-3158-49ee-9ab9-2188781fa84b
---
# FEATURE: Ordering

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Sorting, grouping, uniqueness, extrema and binary search over jq's total order. |
| Depends On  | FEATURE-CollectionBuiltins.md |
| Provides    | jq ordering builtins |
| Phase       | 1 |

## Purpose

Story BLT-002 adds `sort`, `sort_by`, `group_by`, `unique`, `unique_by`, `min`, `max`, `min_by`, `max_by` and `bsearch`. All comparisons use `jqi.ops.compare`.

## Behavior

- The order is null, false, true, numbers, strings by code point, arrays lexically, then objects by sorted key array and then by value in key order.
- Sorting is stable.
- The key of a `_by` form is the array of all outputs of the filter for that element, so `sort_by(.a, .b)` orders by `.a` then `.b`.
- `group_by` returns groups in key order; elements keep their input order within a group.
- `unique` and `unique_by` keep the first element of each equal-key group, in key order.
- `min` and `min_by` return the first of equal minima. `max` and `max_by` return the last of equal maxima. An empty array gives `null`.
- `bsearch(x)` returns an index of `x` in a sorted array, or `-1 - insertion_point`. It runs once per output of `x`. A non-array input raises `<type> (<value>) cannot be searched from`.
- Non-array input to the other builtins is a runtime error.

## Programmatic Acceptance

=== AC blt002-corpus ===
Intent: The corpus sort, group, unique, extrema and binary search programs produce the upstream outputs.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = (
    r"^(?:"
    r"sort"
    r"|\(sort_by\(\.b\) \| sort_by\(\.a\)\), sort_by\(\.a, \.b\), sort_by\(\.b, \.c\), group_by\(\.b\), group_by\(\.a \+ \.b - \.c == 2\)"
    r"|unique"
    r"|\[min, max, min_by\(\.\[1\]\), max_by\(\.\[1\]\), min_by\(\.\[2\]\), max_by\(\.\[2\]\)\]"
    r"|\[min,max,min_by\(\.\),max_by\(\.\)\]"
    r"|bsearch\(0,1,2,3,4\)"
    r"|bsearch\(\{x:1\}\)"
    r'|try \["OK", bsearch\(0\)\] catch \["KO",\.\]'
    r"|map\(abs == length\) \| unique"
    r")$"
)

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
assert sum(tally.values()) > 0, "selector matched no case"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC blt002-corpus ===

=== AC blt002-ties ===
Intent: Equal keys expose the tie rule: min_by takes the first and max_by the last, and unique_by keeps the first of each length in key order, per the manual example.

import json
import subprocess

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]

rows = [{"k": 1, "n": 0}, {"k": 1, "n": 1}]
code, out = run("min_by(.k), max_by(.k)", rows)
assert code == 0
assert out == [rows[0], rows[-1]]

words = ["chunky", "bacon", "kitten", "cicada", "asparagus"]
code, out = run("unique_by(length)", words)
assert code == 0
assert out == [[words[1], words[0], words[4]]]
=== END AC blt002-ties ===

## User Acceptance

- None.

## Guardrails

- Use the shared total order; do not rely on Python's native comparison of mixed values.
- Do not modify any file under `sources/`.
