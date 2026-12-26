---
drydock_blueprint_id: 61774f89-43fa-41f0-bdc7-e248804e76ce
drydock_core_id: 61774f89-43fa-41f0-bdc7-e248804e76ce
---
# FEATURE: Path Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide getpath, setpath, delpaths, del, pick, and paths over immutable values. |
| Depends On  | FEATURE-PathExpressions.md, FEATURE-Reduction.md |
| Provides    | jqlib.paths.update_ops, getpath/1, setpath/2, delpaths/1, del/1, pick/1, paths/0, paths/1 |
| Phase       | 2 |

## Purpose

Implement the value operations on paths in `jqlib.paths` and expose them as builtins. Update and plain assignment reuse these operations.

## Behavior

### getpath(p)

Follows each element of `p` with ordinary indexing rules. A missing key or index gives `null`. Each output of `p` gives one result. It works in path mode as described in FEATURE-PathExpressions.md.

### setpath(p; v)

Returns a copy of the input with `v` at `p`.

- A `null` or missing container becomes an object for a string element and an array for a number element.
- Arrays are padded with `null` up to the index. A fractional index is truncated toward zero.
- A negative index counts from the end.
- A slice element replaces that range of an array with the elements of an array value.

| Situation | Error message |
|---|---|
| Negative index before the start of the array | `Out of bounds negative array index` |
| Very large index, such as 999999999 | `Array index too large` |
| NaN index | `Cannot set array element at NaN index` |
| Slice element applied to a string | `Cannot update string slices` |
| Slice of an array set to a non-array | `A slice of an array can be assigned only another array` |
| Array used as an index of an array | `Cannot update field at array index of array` |
| Element type does not fit the container | `Cannot index T with K`, in the existing indexing error form |

### delpaths(ps)

- `ps` must be an array of paths, otherwise `Paths must be specified as an array`.
- All deletions refer to positions in the original input. Sort the paths and group them by prefix, so that one deletion never shifts the target of another.
- Slice elements delete the covered range. Negative indices count from the end of the original array.
- Missing keys, out of range indices, and NaN indices are ignored.
- An empty path in `ps` gives `null`.

### del, pick, paths

- `del(f)` is `delpaths([path(f)])`.
- `pick(f)` follows `sources/builtin.jq`: reduce over `path(f)`, starting from `null`, setting each path to the input's value there.
- `paths` emits every non-empty path in the input, in recursive descent order. `paths(f)` restricts this to values for which `f` is true. Define both using only capabilities available at this story, for example over `..`, without requiring `recurse` or `length`.

### Depth and immutability

A path with more than 10000 elements raises `Path too deep` in `getpath`, `setpath`, and `delpaths`. A path of exactly 10000 elements succeeds. Values are immutable: copy the containers along the changed path and share the rest.

The corpus cases `pick(first)`, `pick(first|first)`, `pick(last)`, and those that need `range` or `nan` run in later stories that provide those builtins.

## Programmatic Acceptance

=== AC path-builtins-corpus ===
Intent: The corpus getpath, setpath, delpaths, paths, and pick cases for this story pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^\["foo",1\] as|^\[paths\]$|^try delpaths\(0\)|^delpaths\(\[\[-200|^setpath\(\[-1\]|^pick\(\.a'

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
=== END AC path-builtins-corpus ===

=== AC path-builtins-del-corpus ===
Intent: The corpus del, mapped path builtin, and setpath type error cases pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^del\(\.(\[2|\[1\]|\),)|^map\((getpath|delpaths)|^try \["(ok|OK)", setpath\(\['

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
=== END AC path-builtins-del-corpus ===

=== AC path-builtins-values ===
Intent: Path operations build, delete against original positions, and leave the original value unchanged.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


data = {"a": {"b": 0}}
out = run('getpath(["a", "b"]), setpath(["c", 1]; 5), .', data)
assert out == [data["a"]["b"], {**data, "c": [None, 5]}, data], out

items = [10, 11, 12, 13]
assert run("delpaths([[0], [1]])", items) == [items[2:]]
assert run('delpaths([[{"start": 1, "end": 3}]])', items) == [items[:1] + items[3:]]
assert run("del(.a.b, .c[0])", {"a": {"b": 1, "k": 2}, "c": [1, 2]}) == [{"a": {"k": 2}, "c": [2]}]
assert run("[paths(. == 1)]", {"a": 1, "b": [2, 1]}) == [[["a"], ["b", 1]]]
assert run("pick(.a, .c[1])", {"a": 1, "b": 2, "c": [3, 4]}) == [{"a": 1, "c": [None, 4]}]

kept = [1, 2, 3]
assert run(". as $n | [1, 2, 3] | delpaths([[$n]])", float("nan")) == [kept]
=== END AC path-builtins-values ===

=== AC path-builtins-errors ===
Intent: Invalid path updates raise run-time errors with exit 5 and no output.

import json
import subprocess

cases = [
    ("setpath([-2]; 1)", [0]),
    ("setpath([999999999]; 0)", None),
    (". as $n | null | setpath([$n]; 0)", float("nan")),
    ('setpath([{"start": 0, "end": 1}]; "x")', "abc"),
    ('setpath(["a"]; 1)', [1]),
    ("delpaths(1)", {}),
]
for program, value in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 5, result.returncode
    assert result.stdout == ""
=== END AC path-builtins-errors ===

=== AC path-builtins-depth ===
Intent: Paths of 10000 elements work and paths of 10001 elements raise at run time.

import json
import subprocess


def run(program, length):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps([0] * length),
        capture_output=True,
        text=True,
        timeout=10,
    )
    print(program, length, result.returncode, result.stderr)
    return result


limit = 10000
result = run(". as $p | null | setpath($p; 0) | getpath($p)", limit)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == 0

for program in (
    ". as $p | null | setpath($p; 0) | 1",
    ". as $p | null | getpath($p)",
    ". as $p | null | delpaths([$p])",
):
    result = run(program, limit + 1)
    assert result.returncode == 5, result.returncode
=== END AC path-builtins-depth ===

## User Acceptance

- None.

## Guardrails

- Never mutate an input value in place.
- Deletions must be resolved against original positions.
- Do not rely on builtins scheduled after this story.
