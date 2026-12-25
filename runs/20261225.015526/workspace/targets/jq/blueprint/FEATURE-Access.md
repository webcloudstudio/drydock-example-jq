---
drydock_blueprint_id: 3f0753cc-ba84-466e-a302-061728c06094
drydock_core_id: 3f0753cc-ba84-466e-a302-061728c06094
---
# FEATURE: Access

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Access fields, indexes, slices, iteration and recursive descent. |
| Depends On  | ARCHITECTURE.md, FEATURE-EntryPoint.md |
| Provides    | jqi.ops.access |
| Phase       | 1 |

## Purpose

Implement the `Index`, `Slice`, `Iterate` nodes and `..` in `jqi.ops.access`. Every operation works in both value mode and the path mode of `ARCHITECTURE.md`.

## Index

| Input | Key | Result |
|---|---|---|
| object | string | the value, or `null` when missing |
| array | number | the element; negative counts from the end; out of range is `null` |
| array | NaN | `null` |
| array | array | the start positions where the key occurs as a contiguous subarray; an empty key gives `[]` |
| null | string, number or slice | `null` |
| anything else | any | runtime error |

- A fractional array index is truncated toward zero.
- The error message has the form `Cannot index <type> with <key type> (<key JSON>)`, for example as in the corpus: `Cannot index number with string ("a")`.
- For `T[k]`, the key filter is evaluated against the outer input, not against the output of `T`. Keys are the outer loop and targets the inner loop.

## Slice

- Applies to arrays and strings. `null` gives `null`. Other types raise.
- Strings are indexed by codepoint.
- A negative bound has the length added to it, and is then clamped to the valid range.
- The start rounds down and the end rounds up.
- A NaN or omitted start is 0. A NaN or omitted end is the length.
- An end before the start gives an empty result.
- The start filter is the outermost loop, then the end filter, then the target.

## Iteration and Recursion

- `.[]` yields array elements, or object values in insertion order. Other input, including `null`, raises `Cannot iterate over <type> (<JSON>)`.
- `..` is `recurse/0`. It yields the input, then recursively every child, in pre-order. Scalars have no children.

## Optional Forms

`?` on an index, slice or iteration suppresses the error of that access only. It does not suppress errors raised by the target or key filters.

## Deferred Corpus Cases

Corpus cases that combine these accesses with arithmetic, `try`, assignment or builtins such as `range` belong to the stories that provide those constructs, and to cross-construct conformance.

## Programmatic Acceptance

=== AC access-corpus-slice ===
Intent: The corpus access, iteration, slice and recursion cases that need only this and earlier stories pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^\.foo$|^\.foo\x20\|\x20\.bar$|^\.foo\.bar$|^\.foo_bar$|^\.\["foo"\]\.bar$|^\."foo"\."bar"$|^\[\.\[\]\|\.foo\?\]$|^\[\.\[\]\|\.foo\?\.bar\?\]$|^\[\.\.\]$|^\[\.\[\]\|\.\[\]\?\]$|^\[\.\[\]\|\.\[1:3\]\?\]$|^\.\[\]$|^\[\.\[\]\]$|^\[\(\.,1\),\(\(\.,\.\[\]\),\(2,3\)\)\]$|^\[\(\[5,5\]\[\]\),\.,\.\[\]\]$|^\[\.\[-4,-3,-2,-1,0,1,2,3\]\]$|^\[\.\[3:2\],\x20\.\[-5:4\],\x20\.\[:-2\],\x20\.\[-2:\],\x20\.\[3:3\]\[1:\],\x20\.\[10:\]\]$|^\.foo\[\.baz\]$|^\[\]\[\.\]$'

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
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC access-corpus-slice ===

=== AC access-index-and-slice ===
Intent: Index evaluation order, negative, fractional and NaN indexes, subarray search, slice rounding and codepoint slicing behave as specified.
Encoding: utf-8
Requires: executable=python3; scope=test

import json
import subprocess

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, encoding="utf-8", timeout=30)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0
    return [json.loads(line) for line in result.stdout.splitlines()]

rows = [["a", "b"], ["c", "d"]]
expected = [rows[r][k] for k in (0, 1) for r in (0, 1)]
assert run("[(.[0], .[1])[0, 1]]", rows) == [expected]

items = ["a", "b", "c", "d", "e"]
assert run(".items[.i, .j]", {"items": items, "i": 1, "j": 3}) == [items[1], items[3]]
assert run("[.[-1], .[1.7], .[10], .[-10]]", items) == [[items[-1], items[1], None, None]]
assert run(".a[.i]", {"a": items, "i": float("nan")}) == [None]
assert run(".[1.2:2.5]", items) == [items[1:3]]
assert run(".a, .[0], .[1:2]", None) == [None, None, None]

haystack = ["a", "b", "c", "b", "c"]
needle = ["b", "c"]
positions = [i for i in range(len(haystack)) if haystack[i:i + len(needle)] == needle]
assert run('.[["b","c"]]', haystack) == [positions]

text = "\u6b63xyz"
assert run(".[0:2]", text) == [text[0:2]]
=== END AC access-index-and-slice ===

=== AC access-errors ===
Intent: Accessing the wrong type exits 5, and the optional forms suppress that error.
Requires: executable=python3; scope=test

import json
import subprocess

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, result.stdout.splitlines()

cases = [(".a", 1), (".[]", 1), (".[]", None), (".[0]", {}), (".[0]", "ab"), (".[0:1]", 1)]
for program, value in cases:
    assert run(program, value) == (5, []), program

for program, value in ((".a?", 1), (".[]?", 1), (".[0]?", {}), (".[0:1]?", 1)):
    assert run(program, value) == (0, []), program
=== END AC access-errors ===

## User Acceptance

- None.

## Guardrails

- Preserve generator order for multi-output keys and bounds.
- Never mutate an input value.
- Do not modify any file under `sources/`.
