---
drydock_blueprint_id: f4adac1e-f7ab-42e9-8e4b-7d5b3903c8ba
drydock_core_id: f4adac1e-f7ab-42e9-8e4b-7d5b3903c8ba
---
# FEATURE: Paths

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Path expressions and the path, paths, getpath, setpath, delpaths, del and pick builtins. |
| Depends On  | FEATURE-GeneratorControl.md |
| Provides    | jq path builtins |
| Phase       | 1 |

## Purpose

Run filters in path mode and provide the builtins that read, write and delete by path. Assignment is built on this feature by a later story.

## Path mode

- A path is an array of object keys (strings), array indices (numbers) and slice objects with `start` and `end`.
- `path(f)` runs `f` in path mode against the input and yields one path per output of `f`, in order.
- These keep the path: identity, field and index access, slicing, iteration, recursive descent, `recurse`, `getpath`, pipe, comma, conditionals, `try` and `?`, `label`, variable binding, function calls and filter arguments.
- Index expressions, conditions, binding sources and error values are evaluated in value mode. `path` may be nested inside them.
- Any computed value is marked as not a path.

## Invalid path expressions

The errors are catchable. Values are rendered as compact JSON, truncated the same way as in operator error messages.

| Attempt on a non-path value | Message |
|---|---|
| Returned from `path` | `Invalid path expression with result <value>` |
| Indexed | `Invalid path expression near attempt to access element <key> of <value>` |
| Iterated | `Invalid path expression near attempt to iterate through <value>` |

## Builtins

| Builtin | Behavior |
|---|---|
| `path(f)` | As above. |
| `paths` | Every path in the input except the empty path, in recursive-descent order. |
| `paths(f)` | As `paths`, keeping paths whose value makes `f` truthy. |
| `getpath(p)` | Value at `p`, or `null` when absent. Works inside path mode. One result per output of `p`. |
| `setpath(p; v)` | Copy of the input with `v` at `p`. Creates missing objects and arrays and pads arrays with `null`. |
| `delpaths(ps)` | Copy of the input with every listed path removed. |
| `del(f)` | `delpaths([path(f)])`. |
| `pick(f)` | New value holding only the paths of `f`, per `sources/builtin.jq`. |

- `length` is delivered by a later story. `paths` must not depend on it: compare the path with `[]`, or implement it natively.
- `delpaths` resolves all paths against the original value, so an earlier deletion never shifts a later one. Duplicates delete once. The empty path yields `null`. Out-of-range paths are ignored.
- A non-array argument to `delpaths` raises `Paths must be specified as an array`.
- Values are immutable. No builtin changes its input in place.

## setpath errors

| Condition | Message |
|---|---|
| Negative index before the start of the array | `Out of bounds negative array index` |
| Oversized index | `Array index too large` |
| NaN index | `Cannot set array element at NaN index` |
| Slice update on a string | `Cannot update string slices` |
| Array used as an index into an array | `Cannot update field at array index of array` |
| Index type does not fit the container | `Cannot index <type> with <key>`, as in core indexing |

The NaN rule is implemented here and observed once `nan` exists.

## Corpus coverage

The scoped criterion covers the path builtin cases that need no later capability. `del(.[nan])` belongs to the math story, depth-limit cases to the depth-limit story, and path cases written with assignment to the assignment story.

## Programmatic Acceptance

Intent: Paths survive recursion, conditionals, bindings, getpath and functions, and the path builtins read and delete correctly.
Intent: The tree fixture nests an object inside an array so that recursive descent yields paths of differing depth, and the two-index delpaths fixture shows that deletions do not shift each other.

=== AC path001-path-mode ===
"""
Intent: Paths survive recursion, conditionals, bindings, getpath and functions, and the path builtins read and delete correctly.
Intent: The tree fixture nests an object inside an array so that recursive descent yields paths of differing depth, and the two-index delpaths fixture shows that deletions do not shift each other.
"""
# Deleting two indices together shows that deletions do not shift each other.

import json
import subprocess
import sys

tree = {"a": [{"b": 1}]}
cases = [
    ("[path(..)]", tree, [[[], ["a"], ["a", 0], ["a", 0, "b"]]]),
    ('[path(if .a then .b else .c end, (.d as $x | .e), getpath(["f", 0]))]', None, [[["c"], ["e"], ["f", 0]]]),
    ("def f: .g; [path(f)]", None, [[["g"]]]),
    ("[paths(. == 1)]", [1, [[], {"a": 2}, 1]], [[[0], [1, 2]]]),
    ("delpaths([[0], [1]])", [10, 20, 30], [[30]]),
    ('setpath(["a", 1]; 7)', None, [{"a": [None, 7]}]),
]
for program, value, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    observed = [json.loads(line) for line in result.stdout.split("\n") if line]
    assert observed == expected, (program, observed)
=== END AC path001-path-mode ===

Intent: A computed value is not a path, and impossible setpath requests are run-time errors rather than crashes.
Intent: Each fixture is a distinct failure route: a literal passed to path, a negative index before the start, an oversized index, and a slice written onto a string, so each must exit 5 and none may leak a traceback.

=== AC path001-errors ===
"""
Intent: A computed value is not a path, and impossible setpath requests are run-time errors rather than crashes.
Intent: Each fixture is a distinct failure route (a literal passed to path, a negative index, an oversized index, a slice on a string), and each must exit 5 without leaking a traceback.
"""

import json
import subprocess
import sys

cases = [
    ("path(1)", None),
    ("setpath([-2]; 0)", [0]),
    ("setpath([999999999]; 0)", None),
    ('setpath([{"start": 1, "end": 2}]; "z")', "foobar"),
]
for program, value in cases:
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 5, (program, result.returncode)
=== END AC path001-errors ===

Intent: Path builtins behave as this story declares for the constructs it owns, covering a path through null, a recursive listing, a middle-index deletion, pick dropping a key, and a negative setpath index on an empty array that must exit 5.
Intent: The null path, the nested paths listing, the middle deletion, the pick that drops a key and the negative setpath on an empty array each isolate one builtin rule.

=== AC path001-corpus-paths ===
"""
Intent: Path builtins behave as this story declares for the constructs it owns; the fixtures cover a path through null, a recursive listing, a middle-index deletion, pick dropping a key, and a negative setpath index on an empty array that must exit 5.
Intent: Each fixture isolates one builtin rule, so a wrong rule changes its single expected output or its exit code.
Probe: the corpus selector matches at least one case in sources/jq.test. It is read in process through the harness parser before any build runs, and the harness is not launched.
"""

import json
import re
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r'^path\(|^try path\(|^\[paths\]$|^\["foo",1\] as \$p|^map\((getpath|delpaths)\(|^delpaths\(\[\[-200\]\]\)$|^try delpaths\(0\)|^del\(\.\)|^del\(\.\[1\]|^del\(\.\[2:4\]|^setpath\(\[-1\]; 1\)$|^pick\(|^try pick\(last\)|^try \["ok", setpath\(\[1\]; 1\)\]|^try \["OK", setpath\(\[\[1\]\]; 1\)\]'

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
matched = [case for case in cases if re.search(SELECT, case.program)]
print(f"selector matched {len(matched)} corpus cases")
assert len(matched) > 0, SELECT


def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


def outputs(result):
    return [json.loads(line) for line in result.stdout.split("\n") if line]


checks = [
    ("path(.a[0].b)", None, [["a", 0, "b"]]),
    ("[paths]", {"a": [1]}, [[["a"], ["a", 0]]]),
    ("del(.[1])", [1, 2, 3], [[1, 3]]),
    ("pick(.a)", {"a": 1, "b": 2}, [{"a": 1}]),
]
for program, value, expected in checks:
    result = run(program, value)
    assert result.returncode == 0, (program, result.returncode)
    assert outputs(result) == expected, (program, outputs(result))

result = run("setpath([-1]; 1)", [])
assert result.returncode == 5, result.returncode
=== END AC path001-corpus-paths ===

## User Acceptance

- None.

## Guardrails

- Never mutate an input value in place.
- Never delete listed paths one at a time against a shifting value.
- Never treat a computed value as a path.
- Path errors are catchable run-time errors, not compile errors.
