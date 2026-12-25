# FEATURE: Path Queries

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Report, read, set and delete values by path. |
| Depends On  | FEATURE-Inspection.md |
| Provides    | path-builtins |
| Phase       | 2 |

## Purpose

Implement `path`, `paths`, `paths(f)`, `getpath`, `setpath`, `delpaths`, `del` and `pick` on the evaluator's path mode. Definitions follow `sources/builtin.jq` and `sources/jq-manual.txt`.

## Behavior

### Path expressions

- A path is an array of string keys, numeric indices and slice objects with `start` and `end`.
- `path(f)` outputs one path per output of `f`, in generator order.
- These are path transparent: `.`, field access, indexing, slicing, iteration, `|`, `,`, `empty`, `select`, `if`, `try`, `?`, `//`, variable binding, user functions, `recurse`, `..`, `first`, `last`, `limit`, `label`/`break` and `getpath`.
- A path argument such as `.a[path(.b)[0]]` is evaluated as an ordinary value.
- An exact path may name values that do not exist, when the value on the way is null, an array or an object.

### Invalid path errors

All are catchable runtime errors. Values are rendered as jq renders them in messages.

| Situation | Message |
|---|---|
| Access a field or index of a value that is not at the current path | `Invalid path expression near attempt to access element <key> of <value>` |
| Iterate such a value | `Invalid path expression near attempt to iterate through <value>` |
| The final result is not on a path | `Invalid path expression with result <value>` |

### getpath and setpath

- `getpath(p)` returns null for missing values. A non-array `p` raises an error.
- `setpath(p; v)` returns a new value and never mutates its input. It creates an object for a string key on null, and an array padded with nulls for an index on null.
- A fractional index is truncated.
- A negative index counts from the end.
- A slice path replaces that range and requires an array value.

| Situation | Message |
|---|---|
| Negative index before the start | `Out of bounds negative array index` |
| NaN index | `Cannot set array element at NaN index` |
| Oversized index | `Array index too large` |
| Array used as an array index | `Cannot update field at array index of array` |
| String slice update | `Cannot update string slices` |
| Wrong container type | `Cannot index <type> with <type> (<key>)` |

### delpaths, del and pick

- `delpaths(ps)` requires an array of path arrays, otherwise `Paths must be specified as an array`.
- Paths are sorted and grouped so that all indices and slices refer to the original value. Earlier deletions never shift later ones.
- Missing paths, NaN indices and out-of-range indices delete nothing.
- Deleting the empty path yields null.
- `del(f)` is `delpaths([path(f)])`.
- `pick(f)` follows `sources/builtin.jq`, so a negative index raises the `setpath` error.
- `paths` and `paths(f)` omit the empty path.

The `Path too deep` limit belongs to the depth-limit story.

## Deferred Coverage

- Cases that use `|=` or `=` run with the assignment story.
- Depth-limit cases run with the depth-limit story.

## Programmatic Acceptance

=== AC paths-corpus ===
Intent: The path, paths, getpath, setpath, delpaths, del and pick cases of the supplied corpus pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^((try )?path\(|\[paths\]|del\(|pick\(|try pick\(|delpaths\(\[\[-200|try delpaths\(0\)|map\(getpath|map\(delpaths|\["foo",1\] as \$p|setpath\(\[-1\]|try \["ok", setpath|try \["OK", setpath)'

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
=== END AC paths-corpus ===

=== AC paths-manual ===
Intent: Path reporting, filtered paths, intermediate container creation and projection follow the manual examples.

import json
import subprocess
import sys

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value),
                            capture_output=True, text=True, timeout=30)
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]

assert run("path(.a[0].b)", None) == [["a", 0, "b"]]
assert run("[path(..)]", {"a": [{"b": 1}]}) == [[[], ["a"], ["a", 0], ["a", 0, "b"]]]
assert run('[paths(type == "number")]', [1, [[], {"a": 2}]]) == [[[0], [1, 1, "a"]]]
assert run('setpath([0,"a"]; 1)', None) == [[{"a": 1}]]
assert run('delpaths([["a","b"]])', {"a": {"b": 1}, "x": {"y": 2}}) == [{"a": {}, "x": {"y": 2}}]
assert run("pick(.[2], .[0], .[0])", [1, 2, 3, 4]) == [[1, None, 3]]
=== END AC paths-manual ===

=== AC paths-invalid ===
Intent: An uncaught invalid path expression is a runtime failure with exit 5, not a compile failure.

import subprocess

result = subprocess.run(["./jq", "-c", "path(1)"], input="null",
                        capture_output=True, text=True, timeout=30)
print(result.stdout, result.stderr)
assert result.returncode == 5, result.returncode
=== END AC paths-invalid ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity and partial output before an error.
- Never mutate an input value shared with another output.
- Do not modify any file under `sources/`.
