---
drydock_blueprint_id: d03b5d6b-b117-4bbf-92c3-1e8afb553528
drydock_core_id: d03b5d6b-b117-4bbf-92c3-1e8afb553528
---
# FEATURE: Collections

| Field       | Value |
|-------------|-------|
| Version     | 20261224 V1 |
| Description | Builtins that transform arrays and objects. |
| Depends On  | FEATURE-Assignment.md, FEATURE-Sequences.md, FEATURE-Folds.md |
| Provides    | jq-collection-builtins |
| Phase       | 1 |

## Purpose

Provide the array and object transformation builtins with the semantics of their definitions in `sources/builtin.jq`, preferably as entries in the jq-source prelude.

## Behavior

| Builtin | Behavior |
|---|---|
| `add` | `reduce .[] as $x (null; . + $x)`; an empty input gives `null` |
| `add(f)` | The same fold over the outputs of `f` |
| `map_values(f)` | `.[] \|= f`: first output wins, and no output removes the element or key |
| `to_entries` | One `{key, value}` object per entry, in `keys_unsorted` order |
| `from_entries` | The key is `.key // .Key // .name // .Name`; the value is `.value` when the entry has `value`, otherwise `.Value`; an empty input gives `{}` |
| `with_entries(f)` | `to_entries \| map(f) \| from_entries` |
| `walk(f)` | Applies `f` bottom-up: object values through `map_values`, array elements through `map`, then `f` on the result |
| `flatten` | Flattens all nesting levels |
| `flatten(d)` | Flattens `d` levels for each output of `d`; a negative depth raises `flatten depth must not be negative` |
| `transpose` | Returns a rectangular matrix, padding short rows with `null`; an empty input gives `[]` |
| `reverse` | Returns the elements in reverse order |
| `combinations` | Emits each cartesian product of the input arrays with the last position varying fastest; an empty input emits `[]` once |
| `combinations(n)` | Combinations of `n` copies of the input |

- `walk(f)` keeps generator behavior. Inside an array, `map` collects every output of `f`. Inside an object, only the first output is kept. At the top level, every output is emitted.
- `transpose` computes the longest row length without `max`, which this story does not depend on.
- If `map` is not yet in the prelude, this story adds it with the `builtin.jq` definition.

## Interfaces

Provides `jq-collection-builtins`, registered in the prelude or through `jqi.builtins.register`. It consumes `jq-assignment`, `jq-sequences` and `jq-folds`.

## Programmatic Acceptance

=== AC bltn002-combinations-reverse ===
Intent: Combinations are emitted in cartesian product order and reverse inverts order. The corpus has no combinations case.

import itertools
import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 0
    return [json.loads(line) for line in result.stdout.split("\n") if line]


rows = [[1, 2], [3, 4, 5]]
assert run("combinations", rows) == [list(c) for c in itertools.product(*rows)]

pool, count = [0, 1], 3
assert run(f"combinations({count})", pool) == [
    list(c) for c in itertools.product(pool, repeat=count)
]

assert run("combinations", []) == [[]]

values = [1, 2, 3, 4]
assert run("reverse", values) == [values[::-1]]
=== END AC bltn002-combinations-reverse ===

=== AC bltn002-corpus ===
Intent: The collection cases of the corpus pass, together with the assignment cases that needed range or reverse.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^map\(add\)$|^\[add\(null\)|^\.sum\x20=\x20add\(|^add\(\{|^map_values\(|^to_entries$|^from_entries$|^with_entries\(|^flatten(\(|$)|^try\x20flatten\(|^transpose$|^walk\((\.|1)\)$|^\[walk\(|^try\x20\(def\x20x:\x20reverse|^reduce\x20range\(65540|^try\x20\(\[range\(10\)\]\x20\||^\[range\(5\)\]\x20\|\x20\.\[1\.1\]\x20=\x205$'

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": os.path.abspath("jq")},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
tally = json.loads(result.stdout)["summary"]
print(tally)
assert sum(tally.values()) > 0, SELECT
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC bltn002-corpus ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering and multiplicity.
- Object key order follows insertion order.
- Do not modify any file under `sources/`.
