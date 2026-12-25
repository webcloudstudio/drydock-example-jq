---
drydock_blueprint_id: 841acf7b-eb58-4d7f-aed8-03d7d69c6816
drydock_core_id: 841acf7b-eb58-4d7f-aed8-03d7d69c6816
---
# FEATURE: Array Shaping, Containment and Index Search

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Array shaping builtins, recursive containment and index search. |
| Depends On  | FEATURE-Ordering.md |
| Provides    | jq array and search builtins |
| Phase       | 1 |

## Purpose

Add `flatten`, `reverse`, `transpose`, `combinations`, `contains`, `inside`, `indices`, `index`, `rindex` and `_strindices`. Builtins that `sources/builtin.jq` defines in jq go into the `jqi.builtins` prelude with the same definitions. Native primitives are registered through `jqi.interp.register_builtin`.

## Array shaping

- `flatten`, `flatten($x)`, `_flatten($x)`, `reverse`, `transpose`, `combinations` and `combinations(n)` follow `sources/builtin.jq` exactly.
- `flatten` with a negative depth raises `flatten depth must not be negative`.
- A generator depth argument yields one result per depth, in order.
- `combinations` yields its results in lexicographic order of element positions. An empty input array yields one `[]`.
- `transpose` pads short rows with `null`. An empty input yields `[]`.

## Containment

`contains(b)` is native. `inside(xs)` is the jq definition over it.

- The input and `b` must be the same jq kind. `true` and `false` count as different kinds. A mismatch raises a catchable error of the form `string ("a") and number (1) cannot have their containment checked`.
- A string contains another when the second is a substring of it. The empty string and embedded `\u0000` characters behave as ordinary text.
- An array contains another when every element of `b` is contained in some element of the input.
- An object contains another when, for every key of `b`, the input's value at that key contains `b`'s value.
- Other kinds are compared by equality.
- Inside a nested comparison, a kind mismatch is `false`, not an error.

## Index search

- `indices($i)`, `index($i)` and `rindex($i)` follow `sources/builtin.jq`.
- Indexing an array with an array (`.[[1,2]]`) returns every start offset at which the needle occurs, including overlapping ones. An empty needle returns `[]`.
- `_strindices($s)` returns every start offset of `$s` in the input string, counted in Unicode code points and including overlaps. An empty needle returns `[]`.
- `_strindices` raises `number (123) cannot be searched, as it is not a string` for a non-string input, and `number (123) is not a string` for a non-string needle. The type and value shown are those of the offending operand.
- `index` and `rindex` yield `null` when there is no occurrence.

## Programmatic Acceptance

=== AC array-shaping-corpus ===
Intent: The corpus cases for flatten, transpose and reverse pass. The reverse case also checks its use inside an invalid path expression.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(try )?flatten|^transpose$|reverse"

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
=== END AC array-shaping-corpus ===

=== AC containment-corpus ===
Intent: The shallow corpus cases for contains pass across strings, arrays and objects.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(\[|map\(|\{).*contains\("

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
=== END AC containment-corpus ===

=== AC index-search-corpus ===
Intent: The corpus cases for indices, index, rindex and _strindices pass, including overlaps and code point offsets.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"indices|index\("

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
=== END AC index-search-corpus ===

=== AC combinations-inside ===
Intent: combinations with and without a count yields the cartesian product in order, and inside is the inverse of contains.

import itertools
import json
import subprocess
import sys


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(payload), capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.split("\n") if line]


rows = [[1, 2], [3, 4]]
assert run("combinations", rows) == [list(item) for item in itertools.product(*rows)]
values = [0, 1]
assert run("combinations(2)", values) == [list(item) for item in itertools.product(values, repeat=2)]
assert run("inside([1,2,3])", [3, 1]) == [True]
assert run("inside([1,2,3])", [4]) == [False]
=== END AC combinations-inside ===

=== AC containment-type-error ===
Intent: Containment between different kinds is a runtime error that try can catch.

import json
import subprocess
import sys

payload = json.dumps("abc")

uncaught = subprocess.run(["./jq", "-c", "contains(1)"], input=payload, capture_output=True, text=True)
print(uncaught.stdout)
print(uncaught.stderr, file=sys.stderr)
assert uncaught.returncode == 5, uncaught.returncode

caught = subprocess.run(["./jq", "-c", "try contains(1) catch 0"], input=payload, capture_output=True, text=True)
print(caught.stdout)
print(caught.stderr, file=sys.stderr)
assert caught.returncode == 0, caught.returncode
assert json.loads(caught.stdout) == 0
=== END AC containment-type-error ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering and multiplicity for generator arguments.
- Index offsets count code points, never bytes.
- Do not modify any file under `sources/`.
