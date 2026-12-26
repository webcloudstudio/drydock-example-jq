---
drydock_blueprint_id: d97e70cb-9c4c-4d36-892b-78c02162478b
drydock_core_id: d97e70cb-9c4c-4d36-892b-78c02162478b
---
# FEATURE: Mapping, Entries, Aggregation and Type Selectors

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | map_values, entry conversion, add and the type selector builtins. |
| Depends On  | FEATURE-Assignment.md, FEATURE-Inspection.md |
| Provides    | jqlang.collections |
| Phase       | 1 |

## Purpose

Define the collection builtins in the jq-source prelude, matching `sources/builtin.jq`.

## Builtins

| Builtin | Behavior |
|---|---|
| `map_values(f)` | `.[] \|= f`: uses the first output per value and drops the entry when there is none |
| `to_entries` | Array of `{"key": k, "value": v}` in `keys_unsorted` order |
| `from_entries` | Takes the key from `.key`, `.Key`, `.name` or `.Name`, and the value from `value` if present, else `Value`. An empty array gives `{}` |
| `with_entries(f)` | `to_entries \| map(f) \| from_entries` |
| `add`, `add(f)` | `reduce f as $x (null; . + $x)`, with `add` using `.[]`. No values gives `null` |
| `arrays`, `objects`, `iterables` | Select by array, object, either |
| `booleans`, `numbers`, `strings`, `nulls` | Select by type |
| `values`, `scalars` | Select non-null values, and non-array non-object values |

`map(f)` stays `[.[] | f]`. Type errors come from the underlying operators and exit `5` when uncaught.

## Programmatic Acceptance

=== AC collections-corpus ===
Intent: The interpreter evaluates the map_values, entry conversion, add and type selector programs of this story.
Suite: scoped

import json
import subprocess

cases = [
    ("to_entries", '{"a":1}', [[{"key": "a", "value": 1}]]),
    ("from_entries", '[{"key":"a","value":1}]', [{"a": 1}]),
    ("from_entries", "[]", [{}]),
    ("with_entries(.)", '{"a":1}', [{"a": 1}]),
    ("add", "[1,2,3]", [6]),
    ("add", "[]", [None]),
    ("map_values(. + 1)", "[1,2]", [[2, 3]]),
    ("[.[] | objects]", '[1,{"a":2}]', [[{"a": 2}]]),
]
for program, data, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=data, capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC collections-corpus ===

=== AC collections-selectors ===
Intent: map_values uses only the first output and drops empty ones, and the number and string selectors filter by type.
Suite: scoped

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


mixed = [1, "a", None, True, [], {}, 2]
assert run("[.[] | numbers]", mixed) == [[mixed[0], mixed[6]]]
assert run("[.[] | strings]", mixed) == [[mixed[1]]]
assert run("map_values(., . + 1)", [1]) == [[1]]
assert run("map_values(empty)", [1]) == [[]]
assert run("map_values(. // empty)", {"a": None, "b": True, "c": False}) == [{"b": True}]
assert run("add", []) == [None]
=== END AC collections-selectors ===

## User Acceptance

- None.

## Guardrails

- Follow the definitions in `sources/builtin.jq`; do not diverge in ordering or multiplicity.
- Do not modify any file under `sources/`.
