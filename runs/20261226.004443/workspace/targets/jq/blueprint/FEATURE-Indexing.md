---
drydock_blueprint_id: 0e2b6400-18c9-4e91-9203-5c45d8318078
drydock_core_id: 0e2b6400-18c9-4e91-9203-5c45d8318078
---
# FEATURE: Indexing

| Field | Value |
|---|---|
| Version | 20261226 V1 |
| Description | Field, index, slice, iteration, optional and recursive descent access over jq values. |

## Purpose

Implement every access form of the jq language as a generator over the values built by earlier stories. Grammar follows `sources/parser.y`, and behavior follows `sources/jq-manual.txt` and `sources/jq.test`.

## Behavior

### Field and index access

- `.foo`, `."foo"`, `.["foo"]` and `E.foo` read an object key. A missing key yields `null`.
- `.[n]` reads an array element, counting from zero. A negative index counts from the end. An index outside the array yields `null`.
- Indexing `null` with a string, a number or a slice yields `null`.
- A fractional array index is truncated toward zero. A NaN index yields `null`.
- A unary minus applied to a number works inside an index or slice bound (`.[-2]`, `.[-2:]`). This story supplies that negation if no earlier story has.
- An index expression is evaluated against the input of the whole term, not against the container: `.a[.i]` reads `.i` from the original input.
- With generator keys, the key stream is the outer loop and the container stream is the inner loop, as in `gen_index`.

### Slices

- `E[a:b]`, `E[a:]` and `E[:b]` work on arrays and strings. String slices count Unicode codepoints.
- A negative bound has the length added to it. Bounds are then clamped to the length of the value.
- A fractional start rounds down and a fractional end rounds up.
- A NaN start means `0`, and a NaN end means the length.
- An end before the start gives an empty array or string. Slicing `null` yields `null`.

### Iteration

- `.[]` and `E[]` yield array elements in order, or object values in insertion order.
- An empty array or object yields nothing.

### Optional forms

- `.foo?`, `.[k]?`, `.[a:b]?` and `.[]?` produce no output where the access itself would raise.
- The suffix suppresses only the access error. It does not suppress errors raised while evaluating the container or the key.

### Recursive descent

- `..` yields the input, then every descendant in preorder, the same stream as `recurse(.[]?)`.
- Descent is iterative, so deeply nested input does not exhaust the Python stack.

### Errors

Access errors are jq run-time errors raised through `jqlib.errors`, with jq's messages:

- `Cannot index <type> with <type> (<key>)` for a string or number key, for example `Cannot index number with string ("a")` or `Cannot index string with number (1.5)`.
- `Cannot iterate over <type> (<value>)`, for example `Cannot iterate over number (123)`.

Long values in messages are truncated as the corpus shows. The message text is checked through `try`/`catch` by the error-handling story, which follows this one.

## Programmatic Acceptance

=== AC indexing-corpus ===
Intent: The corpus cases for field access, iteration, collection of iterated values and recursive descent pass.
Suite: scoped
Probe: the corpus must contain at least one program matching SELECT before the run
Probe Count: lines

import json
import os
import re
import subprocess
import sys

SELECT = r'^\.(foo|foo_bar|foo \| \.bar|foo\.bar|\["foo"\]\.bar|"foo"\."bar"|\[\])$|^\[\.\.\]$|^\[\.\[\]\]$'

sys.path.insert(0, "sources")
import run_conformance as harness

probe_cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
probe_matched = [case.program for case in probe_cases if re.search(SELECT, case.program)]
print(f"probe: {len(probe_matched)} corpus programs match {SELECT}")
assert len(probe_matched) > 0, f"probe: selector matched no corpus case: {SELECT}"


def run(program, value):
    proc = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=value,
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, proc.returncode, proc.stdout, proc.stderr[:500])
    assert proc.returncode == 0, (program, proc.returncode)
    return [json.loads(line) for line in proc.stdout.splitlines()]


assert run(".foo", '{"foo":42}') == [42]
assert run('.["foo"].bar', '{"foo":{"bar":1}}') == [1]
assert run('."foo"."bar"', '{"foo":{"bar":1}}') == [1]
assert run(".a.b", '{"a":null}') == [None]
assert run(".[]", "[1,2]") == [1, 2]
assert run("[..]", "[1,[2]]") == [[[1, [2]], 1, [2], 2]]
assert run(".[]?", "5") == []
assert run("try .[] catch .", "5") == ["Cannot iterate over number (5)"]
=== END AC indexing-corpus ===

=== AC indexing-access-forms ===
Intent: Negative, fractional and NaN indices, slices, optional access, null input and key ordering follow jq.
Suite: scoped

import json
import os
import subprocess


def run(program, value):
    proc = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, proc.returncode, proc.stdout, proc.stderr)
    assert proc.returncode == 0, proc.returncode
    return [json.loads(line) for line in proc.stdout.splitlines()]


items = list(range(10))
assert run(".[-2]", items) == [items[-2]]
assert run(".[1.5]", items) == [items[1]]
assert run(".[20]", items) == [None]
assert run(".[2:4]", items) == [items[2:4]]
assert run(".[:3]", items) == [items[:3]]
assert run(".[-2:]", items) == [items[-2:]]
assert run(".[1.7:3.5]", items) == [items[1:4]]
assert run(".[3:2]", items) == [items[3:2]]
word = "abcdefghi"
assert run(".[2:4]", word) == [word[2:4]]

nan_case = {"a": [0, 1, 2], "i": float("nan")}
assert run(".a[.i]", nan_case) == [None]
assert run(".a[.i:1]", nan_case) == [nan_case["a"][:1]]
assert run(".a[1:.i]", nan_case) == [nan_case["a"][1:]]

assert run(".foo", None) == [None]
assert run(".[0]", None) == [None]
assert run(".[1:2]", None) == [None]
assert run("[.[]?]", 5) == [[]]
assert run("[.a?]", [1, 2]) == [[]]
assert run("[..]", 5) == [[5]]

pair = {"a": [10, 20], "b": [30, 40]}
assert run("[(.a,.b)[0,1]]", pair) == [[pair["a"][0], pair["b"][0], pair["a"][1], pair["b"][1]]]
=== END AC indexing-access-forms ===

=== AC indexing-codepoints ===
Intent: String slices count Unicode codepoints rather than encoded bytes.
Encoding: utf-8
Suite: scoped

import json
import os
import subprocess

text = "a\u00e9\u6b63xyz"
proc = subprocess.run(
    [os.path.abspath("jq"), "-c", ".[1:3]"],
    input=json.dumps(text, ensure_ascii=False),
    capture_output=True,
    text=True,
    encoding="utf-8",
    timeout=30,
)
print(proc.returncode, ascii(proc.stdout), ascii(proc.stderr))
assert proc.returncode == 0, proc.returncode
assert json.loads(proc.stdout) == text[1:3]
=== END AC indexing-codepoints ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity and partial output.
- Do not modify any file under `sources/`.
- Use only the Python standard library. Do not shell out to a system `jq` or use a third-party jq implementation.
