# FEATURE: Collection Transforms

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Builtins that transform arrays and objects. |
| Depends On  | FEATURE-Assignment.md |
| Provides    | collection-builtins |
| Phase       | 2 |

## Purpose

Provide `add/0`, `add/1`, `map_values/1`, `flatten/0`, `flatten/1`, `reverse/0`, `transpose/0`, `combinations/0`, `combinations/1`, `to_entries/0`, `from_entries/0`, `with_entries/1` and `walk/1`. `map/1` and `recurse` already exist and are exercised here together with `walk`.

## Behavior

Define each builtin in the jq prelude with the definition in `sources/builtin.jq`. That file is the semantic authority. Do not re-implement these as eager Python functions that lose generator behavior.

- `add(f)` is `reduce f as $x (null; . + $x)`, and `add` is `add(.[])`. Empty input gives `null`.
- `map_values(f)` is `.[] |= f`. Only the first output of `f` is used. No output deletes that element or key.
- `flatten($x)` raises `flatten depth must not be negative` for a negative depth. `flatten` has no depth limit of its own. Each output of the depth argument produces its own result.
- `to_entries` follows `keys_unsorted` order.
- `from_entries` takes the key from `key`, `Key`, `name` or `Name`, and the value from `value` when present, otherwise `Value`. An empty input gives `{}`.
- `with_entries(f)` is `to_entries | map(f) | from_entries`.
- `reverse` and `transpose` follow the prelude definitions. `transpose` pads short rows with `null`.
- `combinations` yields one array per choice, with the last position varying fastest. An empty input array yields `[]`. `combinations(n)` repeats the input `n` times.
- `walk(f)` applies `f` bottom up, using `map_values(w)` for objects and `map(w)` for arrays.

## Programmatic Acceptance

=== AC collections-corpus ===
Intent: The corpus cases for add, map_values, flatten, transpose, entry conversion, walk and reverse pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(map\(add\)|map_values|flatten|transpose$|to_entries|from_entries|with_entries|walk\((\.|1)\)|\[walk\(\.,1\)\]|try flatten|\[add\(|add\(\{|\.sum = add|\(add / length\)|try \(def x: reverse)"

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
=== END AC collections-corpus ===

=== AC collections-manual ===
Intent: combinations, reverse, recurse, walk and map_values give the manual's results, which the corpus slice does not fully cover.
Suite: scoped

import itertools
import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


rows = [[1, 2], [3, 4]]
assert run("combinations", rows) == [list(c) for c in itertools.product(*rows)]
pair = [0, 1]
assert run("combinations(2)", pair) == [list(c) for c in itertools.product(pair, repeat=2)]
assert run("combinations", []) == [[]]

items = [1, 2, 3, 4]
assert run("reverse", items) == [list(reversed(items))]

tree = {"foo": [{"foo": []}, {"foo": [{"foo": []}]}]}
first, second = tree["foo"]
assert run("recurse(.foo[])", tree) == [tree, first, second, second["foo"][0]]
start = 2
assert run("recurse(. * .; . < 20)", start) == [start, start**2, start**4]

nested = [[1, 2], [3, 4]]
walked = run('walk(if type == "array" then reverse else . end)', nested)
assert walked == [[list(reversed(row)) for row in reversed(nested)]]

doubled = [1, 2]
assert run("map(., .)", doubled) == [[v for v in doubled for _ in range(2)]]
flags = {"a": None, "b": True, "c": False}
assert run("map_values(. // empty)", flags) == [{k: v for k, v in flags.items() if v}]
assert run("map_values(empty)", {"a": 1}) == [{}]
=== END AC collections-manual ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering and multiplicity in every builtin.
- Do not modify any file under `sources/`.
- Use only the Python standard library.
