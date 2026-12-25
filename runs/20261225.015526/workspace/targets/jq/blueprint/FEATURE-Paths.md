---
drydock_blueprint_id: 2dfd0391-a14e-4cde-bf4b-844fca2fc457
drydock_core_id: 2dfd0391-a14e-4cde-bf4b-844fca2fc457
---
# FEATURE: Path Expressions

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Evaluate path expressions and the path, paths, getpath, setpath, delpaths, del and pick builtins. |
| Depends On  | FEATURE-Inspection.md, FEATURE-Folds.md |
| Provides    | jq-paths |
| Phase       | 1 |

## Purpose

Story PATH-001 adds path mode to the evaluator and the builtins built on it. It extends `jqi.ops.access` and uses `jq-folds` and `jq-inspection-builtins`. Assignment operators build on this story.

## Behavior

### Path mode

- `path(f)` emits one array for each output of `f`, listing the keys and indices followed from the input.
- Field access, indexing, iteration, slicing and `..` extend the path. Negative indices are reported as written.
- A slice path component is an object with `start` and `end`.
- Path tracking passes through pipe, comma, parentheses, conditionals, `as` bindings, function definitions and calls, filter parameters, `try` and `?`, `reduce`, `foreach`, `getpath` and `select`.
- Conditions, binding sources, index expressions and value arguments are evaluated normally, not as paths.
- An exact path through missing keys or `null` is still reported.

### Invalid path expressions

A path expression that accesses or returns a computed value raises a catchable runtime error. `<value>` and `<key>` are compact JSON, truncated as in other jq error messages.

| Case | Message |
|---|---|
| The result is computed | `Invalid path expression with result <value>` |
| Indexing a computed value | `Invalid path expression near attempt to access element <key> of <value>` |
| Iterating a computed value | `Invalid path expression near attempt to iterate through <value>` |

### Builtins

| Builtin | Semantics |
|---|---|
| `getpath(p)` | The value at path `p`, or `null` when absent. In path mode it extends the path by `p`. |
| `setpath(p; v)` | A copy of the input with `v` at `p`. Missing objects and arrays are created and arrays are padded with `null`. |
| `delpaths(ps)` | A copy of the input without the listed paths |
| `del(f)` | `delpaths([path(f)])` |
| `paths` | Every path below the root, in recursive-descent order |
| `paths(f)` | The paths of the values for which `f` is truthy |
| `pick(f)` | Builds a new value from `null` with `setpath` for each path of `f` |

- `getpath`, `setpath` and `delpaths` evaluate every output of their arguments.
- `delpaths` sorts and groups all paths and resolves them against the original value, so an earlier deletion does not shift a later index. The empty path yields `null`. A path to a missing element changes nothing.
- A non-array argument to `delpaths` raises `Paths must be specified as an array`.
- A negative array index before the start in `setpath` raises `Out of bounds negative array index`.
- Indexing an incompatible type raises the same message as ordinary access. An array used as an array index in `setpath` raises `Cannot update field at array index of array`.
- A path longer than 10000 components raises `Path too deep` in `getpath`, `setpath` and `delpaths`.
- Updates never mutate a value that another output or binding can still see.

## Programmatic Acceptance

=== AC path001-corpus ===
Intent: The corpus path, getpath, setpath, delpaths, del and pick cases that need only earlier capabilities pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^path\(|^try path\(|^\[paths\]$|^\[\"foo\",1\] as \$p|^map\(getpath|^map\(delpaths|^delpaths\(\[\[-200|^try delpaths\(0\)|^del\(\.\), |^del\(\.\[2:4\]|^del\(\.\[1\], |^setpath\(\[-1\]|^pick\(\.a|^try \[\"(ok|OK)\", setpath\("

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
=== END AC path001-corpus ===

=== AC path001-path-mode ===
Intent: Paths are tracked through composite constructs, and computed values are rejected with exit 5.
Requires: executable=python3; scope=test

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value),
        capture_output=True, text=True, timeout=60,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


assert run("path(.a, .b)", None) == (0, [["a"], ["b"]])
assert run("def f: .a; path(f)", None) == (0, [["a"]])
assert run("path(.b as $x | .a)", {"b": 1}) == (0, [["a"]])
assert run("path(if .x then .a else .b end)", {"x": True}) == (0, [["a"]])
assert run("path(try .a catch .)", None) == (0, [["a"]])
assert run("path(.[1:3])", [0, 1, 2, 3]) == (0, [[{"start": 1, "end": 3}]])
assert run("path(foreach 1 as $x (.; .a))", None) == (0, [["a"]])
assert run("path(reduce empty as $x (.a; .))", None) == (0, [["a"]])
assert run("path(.a + 1)", {"a": 1}) == (5, [])
assert run("path(length)", [1]) == (5, [])
=== END AC path001-path-mode ===

=== AC path001-builtins ===
Intent: The path builtins read, write and delete without index shifting, using the manual's examples.
Requires: executable=python3; scope=test

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value),
        capture_output=True, text=True, timeout=60,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0
    return [json.loads(line) for line in result.stdout.split("\n") if line]


nested = [1, [[], {"a": 2}]]
assert run('[paths(type == "number")]', nested) == [[[0], [1, 1, "a"]]]
assert run('[getpath(["a","b"], ["a","c"])]', {"a": {"b": 0, "c": 1}}) == [[0, 1]]
assert run('setpath([0,"a"]; 1)', None) == [[{"a": 1}]]
assert run('delpaths([["a","b"]])', {"a": {"b": 1}, "x": {"y": 2}}) == [{"a": {}, "x": {"y": 2}}]
assert run("del(.[0], .[2])", [0, 1, 2, 3]) == [[1, 3]]
assert run("pick(.a, .b.c, .x)", {"a": 1, "b": {"c": 2, "d": 3}, "e": 4}) == [
    {"a": 1, "b": {"c": 2}, "x": None}
]
assert run("pick(.[2], .[0], .[0])", [1, 2, 3, 4]) == [[1, None, 3]]
assert run("., del(.a)", {"a": 1}) == [{"a": 1}, {}]
=== END AC path001-builtins ===

=== AC path001-depth-limit ===
Intent: A path of 10000 components is accepted and one of 10001 is rejected with exit 5.
Requires: executable=python3; scope=test

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value),
        capture_output=True, text=True, timeout=60,
    )
    print(program, len(value), result.returncode, result.stdout[:200], result.stderr[-2000:])
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


limit = [0] * 10000
over = [0] * 10001
assert run(". as $p | null | getpath($p)", limit) == (0, [None])
assert run(". as $p | null | delpaths([$p])", limit) == (0, [None])
for program in [
    ". as $p | null | getpath($p)",
    ". as $p | null | setpath($p; 0)",
    ". as $p | null | delpaths([$p])",
]:
    assert run(program, over) == (5, [])
=== END AC path001-depth-limit ===

## User Acceptance

- None.

## Guardrails

- Keep normal evaluation results unchanged by the addition of path mode.
- Never mutate shared JSON values in place.
- Path walking over long paths must not surface Python's `RecursionError`.
- Do not edit any file under `sources/`.
