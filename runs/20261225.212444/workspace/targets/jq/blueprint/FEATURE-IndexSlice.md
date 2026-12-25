# FEATURE: Index and Slice

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Index and slice arrays and strings, including negative, fractional, out-of-range and multi-output indices. |

## Purpose

Implement `.[n]`, `.[a:b]` and `.[expr]` on the generator evaluator, including the forms with an explicit base term (`t[x]`, `t.[x]`) and the optional forms ending in `?`. The story provides `index-slice`. It builds on `generator-eval` and `value-operators` and is observed through `./jq -c`.

## Behavior

### Evaluation order

- Index expressions and slice bounds are evaluated against the input of the whole indexing expression, not against the base term. `.foo[.baz]` reads `.baz` from the original input.
- For `t[k]`, each output of `k` is the outer loop and each output of `t` is the inner loop.
- For `t[a:b]`, `a` is the outermost loop, then `b`, then `t`.
- An omitted slice bound is `null`.

### Indexing

| Base | Index | Result |
|---|---|---|
| array | number | The element. A negative index counts from the end. Out of range gives `null`. |
| array | array | The ascending start positions at which the index array occurs as a contiguous subsequence. An empty index array gives `[]`. |
| array or string | object with `start` and `end` | The same as the slice with those bounds. |
| object | string | The member, or `null`. |
| null | number, string or slice object | `null` |
| any other combination | any | Runtime error |

- A fractional array index is truncated toward zero.
- A NaN index gives `null`.
- Error messages follow the corpus form, for example `Cannot index string with number (1.5)` and `Cannot index object with number (0)`.

### Slicing

- A slice applies to arrays and strings. A slice of `null` is `null`.
- A `null` or NaN bound is open: the start is `0` and the end is the length.
- A negative bound has the length added to it first.
- The start is then rounded down and the end rounded up.
- Both bounds are clamped to the range `0` to the length. An end before the start gives an empty result.
- Very large bounds in either direction are clamped, not errors.
- String slices count Unicode codepoints.
- A bound that is neither a number nor `null` is a runtime error.

### Optional forms

For `t[k]?` and `t[a:b]?`, an error from the indexing or slicing step produces no output and evaluation continues. Errors raised while evaluating `t`, `k`, `a` or `b` are not suppressed.

## Programmatic Acceptance

=== AC index-slice-corpus ===
Intent: The index and slice corpus cases owned by this story pass, including negative indices, open and reversed bounds, strings and optional slices.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(\[\.\[(3:2|-4)|\.foo\[\.baz\]$|\[\]\[\.\]$|\[\.\[\]\|\.\[1:3\]\?)"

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
=== END AC index-slice-corpus ===

=== AC index-fractional-and-order ===
Intent: Fractional indices truncate, slice bounds round outward, and multi-output keys and bounds follow the grammar's loop order.

import json
import os
import subprocess


def run(program, value):
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


items = [10, 11, 12, 13, 14]
assert run(".[1.7]", items) == [items[1]]
assert run(".[1.2:3.5]", items) == [items[1:4]]
assert run(".[-6]", items) == [None]
assert run(".[5]", items) == [None]

keys = [3, 0]
assert run(".v[.i[]]", {"v": items, "i": keys}) == [items[k] for k in keys]

starts = [0, 1]
ends = [2, 3]
data = {"v": items, "s": starts, "e": ends}
assert run(".v[.s[]:.e[]]", data) == [items[s:e] for s in starts for e in ends]
=== END AC index-fractional-and-order ===

=== AC index-subsequence-and-null ===
Intent: Indexing an array with an array yields subsequence positions, and indexing or slicing null yields null.

import json
import os
import subprocess


def run(program, value):
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


hay = [0, 1, 2, 1, 2]
needle = [1, 2]
positions = [i for i in range(len(hay)) if hay[i:i + len(needle)] == needle]
assert run(".hay[.needle]", {"hay": hay, "needle": needle}) == [positions]
assert run(".[0]", None) == [None]
assert run(".[1:2]", None) == [None]
=== END AC index-subsequence-and-null ===

=== AC index-codepoints ===
Intent: String slices count codepoints, so characters outside ASCII and outside the BMP each count once.
Encoding: utf-8

import json
import os
import subprocess

text = "a\u00e9\U0001F600bc"
result = subprocess.run(
    [os.path.abspath("jq"), "-c", ".[1:3]"],
    input=json.dumps(text),
    capture_output=True,
    text=True,
    encoding="utf-8",
)
print(result.stdout, result.stderr)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == text[1:3]
=== END AC index-codepoints ===

=== AC index-type-errors ===
Intent: Indexing a value with an unsupported index type raises a runtime error with no output.

import json
import os
import subprocess

for program, value in ((".[0]", {"a": 1}), (".[1.5]", "foobar"), (".[0]", 5)):
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 5, result.returncode
    assert result.stdout == ""
=== END AC index-type-errors ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering and multiplicity; never collapse a multi-output key or bound to one value.
- Do not modify any file under `sources/`.
- Use only the Python standard library.
