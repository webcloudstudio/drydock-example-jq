---
drydock_blueprint_id: b44a835b-7d67-4cfc-aae5-57cabd61d55a
drydock_core_id: b44a835b-7d67-4cfc-aae5-57cabd61d55a
---
# FEATURE: Path Expressions

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Produce paths with path(f) and reject expressions that are not path expressions. |
| Depends On  | FEATURE-Functions.md, FEATURE-Variables.md |
| Provides    | jqlib.paths, path/1 |
| Phase       | 2 |

## Purpose

Add a path mode to the evaluator, owned by `jqlib.paths`, so that `path(f)` emits one array for each location that `f` selects. Path builtins and assignment build on this mode.

## Behavior

### Path mode

Path mode evaluates a filter over pairs of value and path. The path is an array of object keys (strings), array indices (numbers), and slice elements `{"start": s, "end": e}`, with `null` for an omitted bound. `path(f)` starts with the input and the empty path and emits the path of each output of `f`, in generator order.

These forms carry the pair through:

- identity, pipe, comma, and parentheses
- field access, indexing, slicing, iteration, their `?` forms, and `..`
- `if`, `elif`, `else`, `try`/`catch`, `?`, and `as` bindings
- user function calls, filter parameters, and closures, including the jq-defined builtins such as `select` and `empty`
- `getpath(p)`, which appends the elements of `p` to the current path

These subexpressions are evaluated as ordinary values and do not extend the path: index keys, slice bounds, `if` conditions, the source of `as`, and value arguments. A `path(g)` inside one of them is an independent path evaluation.

`getpath/1` is registered by this story in both value mode and path mode. If `select` or `map` is not yet in the prelude, this story adds it from the definition in `sources/builtin.jq`.

A missing location still has a path: `path(.a[0].b)` on `null` gives `["a",0,"b"]`.

### Invalid path expressions

A filter may produce a value that is not the value at the tracked path, such as a literal or a constructed array. Track this by identity of the value, not by equality. All messages are catchable run-time errors.

| Situation | Message |
|---|---|
| Field, index, or slice access on an untracked value | `Invalid path expression near attempt to access element K of V` |
| Iteration of an untracked value | `Invalid path expression near attempt to iterate through V` |
| A final output of `f` that is untracked | `Invalid path expression with result V` |

`K` and `V` are compact JSON dumps, truncated the same way the existing type errors truncate values. Paths emitted before the error remain on stdout. Type errors, such as indexing a number with a string, keep their ordinary messages.

## Programmatic Acceptance

=== AC path-expressions-corpus ===
Intent: The corpus path() cases, including every invalid path message, pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(try )?path\("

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
=== END AC path-expressions-corpus ===

=== AC path-mode-forms ===
Intent: Paths are carried through iteration, slicing, recursion, functions, conditionals, bindings, and getpath.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


data = {"a": [{"b": 1}, {"b": 2}]}
assert run("path(.a[] | .b)", data) == [["a", i, "b"] for i in range(len(data["a"]))]
assert run("path(.a[1:])", data) == [["a", {"start": 1, "end": None}]]
assert run("[path(..)]", {"a": [{"b": 1}]}) == [[[], ["a"], ["a", 0], ["a", 0, "b"]]]
assert run("def f: .a; path(f[0])", data) == [["a", 0]]
assert run("def g(x): x | .b; path(g(.a[1]))", data) == [["a", 1, "b"]]
assert run("path(if .a then .a else .z end)", data) == [["a"]]
assert run("path(.a as $x | .c)", data) == [["c"]]
assert run('path(getpath(["a", 0]) | .b)', data) == [["a", 0, "b"]]
assert run("path(.x.y)", None) == [["x", "y"]]
=== END AC path-mode-forms ===

=== AC path-invalid-exit ===
Intent: An uncaught invalid path expression exits 5 after keeping the paths already produced.

import json
import subprocess

data = {"a": 1}
cases = [
    ("path(1)", []),
    ("path(.a | [.])", []),
    ("path(.a, 1)", [["a"]]),
]
for program, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(data), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 5, result.returncode
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected
=== END AC path-invalid-exit ===

## User Acceptance

- None.

## Guardrails

- A computed value must never be reported as a path.
- Path mode must preserve generator ordering, multiplicity, and backtracking.
- Path evaluation must not mutate any input value.
