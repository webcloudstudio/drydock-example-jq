---
drydock_blueprint_id: cf442125-7867-4d8b-8070-7162c34529cf
drydock_core_id: cf442125-7867-4d8b-8070-7162c34529cf
---
# FEATURE: Deletion and Projection

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Simultaneous deletion by path and projection with pick. |
| Depends On  | FEATURE-Paths.md, FEATURE-Slices.md, FEATURE-Limiting.md |
| Provides    | jqlang.deletion |
| Phase       | 1 |

## Purpose

Add `delpaths(paths)`, `del(f)` and `pick(pathexps)`.

## delpaths

- The argument must be an array of paths, otherwise `Paths must be specified as an array` is raised. Each path must itself be an array.
- All paths are resolved against the original value and deleted together, so an earlier deletion never shifts a later one.
- Negative indices count from the original length. A fractional index is truncated toward zero.
- A slice key `{"start": s, "end": e}` deletes the range it selects in the original array, using the slice bound rules.
- A NaN index, an out-of-range index, an absent key and a path through `null` delete nothing.
- Duplicate and overlapping paths delete once. A deleted ancestor covers its descendants.
- The empty path deletes the whole value, giving `null`.
- A key that does not fit the container type raises a runtime error.
- A path longer than 10000 elements raises `Path too deep`. Traversal is iterative.
- The input is never mutated.

## del and pick

- `del(f)` is `delpaths([path(f)])`, collecting every output of `path(f)`.
- `pick(pathexps)` follows `sources/builtin.jq`: `. as $in | reduce path(pathexps) as $a (null; setpath($a; $in|getpath($a)))`. A negative index therefore raises `Out of bounds negative array index`.

## Programmatic Acceptance

=== AC deletion-corpus ===
Intent: delpaths, del and pick delete against the original value and reject the documented invalid forms.

import json
import subprocess
import sys


def run(program, text):
    result = subprocess.run(
        ["./jq", "-c", program], input=text, capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


result = run("del(.[1])", json.dumps([1, 2, 3]) + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == [1, 3], result.stdout

result = run("pick(.a)", json.dumps({"a": 1, "b": 2}) + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == {"a": 1}, result.stdout

result = run("pick(.[-1])", json.dumps([1, 2]) + "\n")
assert result.returncode == 5, result.returncode

result = run("try delpaths(1) catch .", "null\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == "Paths must be specified as an array", result.stdout

result = run('delpaths([["a"]])', json.dumps([1]) + "\n")
assert result.returncode == 5, result.returncode
=== END AC deletion-corpus ===

=== AC deletion-simultaneous ===
Intent: Deletions resolve against the original array, so duplicates and negative indices do not shift other deletions.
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


values = [10, 20, 30, 40, 50]
assert run("delpaths([[0],[1],[0]])", values) == [values[2:]]
assert run("delpaths([[-1],[0]])", values) == [values[1:-1]]
assert run("del(.[1:3], .[2])", values) == [values[:1] + values[3:]]
assert run("delpaths([[]])", values) == [None]
=== END AC deletion-simultaneous ===

## User Acceptance

- None.

## Guardrails

- Never delete sequentially in a way that changes the meaning of later paths.
- Do not mutate values visible to other references.
- Do not modify any file under `sources/`.
