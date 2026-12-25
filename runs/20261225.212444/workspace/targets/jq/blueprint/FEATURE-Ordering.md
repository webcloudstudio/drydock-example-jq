# FEATURE: Ordering and Search

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Sort, group, deduplicate, select extremes and binary search using jq ordering. |
| Depends On  | FEATURE-Inspection.md |
| Provides    | ordering-builtins |
| Phase       | 2 |

## Purpose

Implement `sort`, `sort_by`, `group_by`, `unique`, `unique_by`, `min`, `max`, `min_by`, `max_by` and `bsearch` with the shared total order.

## Behavior

### Order

The order is null, false, true, numbers, strings by codepoint, arrays lexically, then objects. Objects compare their sorted key arrays first, then their values key by key. This is the same order the comparison operators use.

### Keyed operations

- `sort_by(f)`, `group_by(f)`, `unique_by(f)`, `min_by(f)` and `max_by(f)` use the key `[f]`, so multiple outputs compare in turn. The definitions are in `sources/builtin.jq`.
- Sorting is stable.
- `group_by` returns groups in key order, and each group keeps input order.
- `unique_by` keeps the first element of each group. `unique` returns sorted distinct values.
- Among equal keys `min` takes the first element and `max` takes the last.
- `min` and `max` of an empty array are null.
- A non-array input raises a runtime error.

### bsearch

- `bsearch(x)` runs once for each output of `x`.
- It returns the index of a match, or `-1 - insertion point` when the value is absent.
- A non-array input raises `<type> (<value>) cannot be searched from`.

The `Comparison too deep` limit belongs to the depth-limit story.

## Deferred Coverage

- `map(abs == length) | unique` and the `tojson | unique` number cases run with later numeric stories.
- Depth-limit sort and unique cases run with the depth-limit story.

## Programmatic Acceptance

=== AC order-corpus ===
Intent: The sort, group, unique, extreme and binary search cases of the supplied corpus pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(\(sort_by|sort$|unique$|\[min|bsearch|try \["OK", bsearch)'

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
=== END AC order-corpus ===

=== AC order-manual ===
Intent: Multi-key sorting, grouping, deduplication by key and insertion by binary search follow the manual examples.

import json
import subprocess
import sys

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value),
                            capture_output=True, text=True, timeout=30)
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]

rows = [{"foo": 4, "bar": 10}, {"foo": 3, "bar": 20}, {"foo": 2, "bar": 1}, {"foo": 3, "bar": 10}]
assert run("sort_by(.foo, .bar)", rows) == [sorted(rows, key=lambda r: (r["foo"], r["bar"]))]
grouped = [{"foo": 1, "bar": 10}, {"foo": 3, "bar": 100}, {"foo": 1, "bar": 1}]
assert run("group_by(.foo)", grouped) == [[[grouped[0], grouped[2]], [grouped[1]]]]
words = ["chunky", "bacon", "kitten", "cicada", "asparagus"]
assert run("unique_by(length)", words) == [[words[1], words[0], words[4]]]
items = [{"foo": 1, "bar": 14}, {"foo": 2, "bar": 3}]
assert run("max_by(.foo)", items) == [items[1]]
assert run("bsearch(4) as $ix | if $ix < 0 then .[-(1+$ix)] = 4 else . end", [1, 2, 3]) == [[1, 2, 3, 4]]
=== END AC order-manual ===

## User Acceptance

- None.

## Guardrails

- Use one shared total order; do not rely on Python's ordering of mixed types or booleans.
- Do not modify any file under `sources/`.
