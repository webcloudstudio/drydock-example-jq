---
drydock_blueprint_id: 34ce5cef-fe09-4c41-b437-951858f17e45
drydock_core_id: 34ce5cef-fe09-4c41-b437-951858f17e45
---
# FEATURE: Path Expressions and Streaming

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Path-tracking evaluation, path access builtins and the streaming builtins. |
| Depends On  | FEATURE-Inspection.md, FEATURE-Loops.md |
| Provides    | jqlang.paths |
| Phase       | 1 |

## Purpose

Add a path-tracking evaluation mode and the builtins `path`, `getpath`, `setpath`, `paths`, `paths(f)`, `tostream`, `fromstream` and `truncate_stream`. Deletion and assignment build on this mode.

## Path-tracking mode

- The evaluator in the `jqlang/` package gains a mode in which each value travels with its path, as `(value, path)`.
- The mode passes through identity, field and index access, slices, iteration, `..` and `recurse`, pipe, comma, conditionals, `select`, `empty`, `//`, variable bindings and destructuring, `reduce`, `foreach`, `try`/`catch` and `?`, `label`/`break`, the limiting builtins and calls of user-defined and prelude functions, including their filter arguments.
- Subexpressions that are not the path itself (index keys, slice bounds, conditions, binding sources) are evaluated normally against their own input. An inner `path(...)` call starts its own tracking.
- `getpath(p)` used inside a path expression extends the current path by `p`.
- An index step appends the string or number key. A slice step appends an object `{"start": s, "end": e}`.

### Invalid path expressions

A result derives from the input path only if it is the identical value found at that path, not merely an equal one. `null` and booleans count as identical by kind. Otherwise these errors are raised, where `<v>` is the compact JSON of the value, truncated the same way as in other jq error messages:

| Situation | Message |
|---|---|
| `path(f)` receives a result that did not derive from the input | `Invalid path expression with result <v>` |
| Key access on such a value inside a path expression | `Invalid path expression near attempt to access element <key> of <v>` |
| Iteration over such a value inside a path expression | `Invalid path expression near attempt to iterate through <v>` |

All are ordinary catchable runtime errors.

## Builtins

- `path(f)` yields one path array per result of `f`. A field path is produced even when the field is absent, provided the value along the way is `null`, an object or an array.
- `getpath(p)` yields the value at `p`, and `null` for an absent key or index. A type mismatch raises the normal indexing error, such as `Cannot index number with number (0)`. A non-array `p` raises an error.
- `setpath(p; v)` returns a new value and never mutates the input:
  - On `null`, a string key creates an object and a number key creates an array.
  - Arrays are padded with `null` up to the index. A fractional index is truncated toward zero.
  - A negative index counts from the end. Beyond the start it raises `Out of bounds negative array index`.
  - A NaN index raises `Cannot set array element at NaN index`.
  - An index above 536870911 raises `Array index too large` before any allocation.
  - A slice key replaces that range with the elements of an array value. A string slice raises `Cannot update string slices`.
  - An array used as a key on an array raises `Cannot update field at array index of array`.
  - A key of the wrong type raises the indexing error, such as `Cannot index object with number (1)`.
- A path longer than 10000 elements raises `Path too deep` in `getpath` and `setpath`. A path of exactly 10000 is accepted. Traversal is iterative.
- `paths`, `paths(node_filter)`, `tostream`, `fromstream(i)` and `truncate_stream(stream)` follow their definitions in `sources/builtin.jq`.

## Programmatic Acceptance

=== AC paths-streaming ===
Intent: The streaming builtins produce the manual's streamed forms and rebuild a value from its own stream.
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


assert run("tostream", ["a", ["b"]]) == [[[0], "a"], [[1, 0], "b"], [[1, 0]], [[1]]]
truncated = run('truncate_stream([[0],"a"],[[1,0],"b"],[[1,0]],[[1]])', 1)
assert truncated == [[[0], "b"], [[0]]]
rebuilt = run('fromstream(1|truncate_stream([[0],"a"],[[1,0],"b"],[[1,0]],[[1]]))', None)
assert rebuilt == [["b"]]
value = {"a": [0, [1, {"b": 2}]], "c": [], "d": {}, "e": None}
assert run("fromstream(tostream)", value) == [value]
=== END AC paths-streaming ===

=== AC paths-invalid-exit ===
Intent: A path expression whose result does not come from the input fails at run time with exit status 5.
Suite: scoped

import subprocess
import sys

result = subprocess.run(["./jq", "-c", "path(1)"], input="{}", capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 5, result.returncode
=== END AC paths-invalid-exit ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity, backtracking and partial output in path mode.
- `setpath` and `getpath` never mutate a value visible to another reference.
- Do not modify any file under `sources/`.
