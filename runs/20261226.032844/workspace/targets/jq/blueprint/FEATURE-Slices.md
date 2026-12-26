---
drydock_blueprint_id: a1ea6efe-eaa1-48c2-95e0-6015c1e3cab4
drydock_core_id: a1ea6efe-eaa1-48c2-95e0-6015c1e3cab4
---
# FEATURE: Slices

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Array and string slicing with negative, omitted, fractional and NaN bounds. |
| Depends On  | FEATURE-Arithmetic.md, FEATURE-Access.md |
| Provides    | jqlang.slices |
| Phase       | 1 |

## Purpose

Evaluate `.[a:b]`, `.[a:]` and `.[:b]` on arrays and strings, and settle non-integer array indexes.

## Behavior

### Forms

- The slice forms are those of `sources/parser.y`, including the `?` suffix and slices chained after any term, such as `.[3:3][1:]`.
- Bounds are filters evaluated against the input of the whole term. A multi-output bound yields one slice per combination, ordered as `sources/parser.y` lowers the key object: start outermost, end inner.
- A slice is an index by the key object `{"start": a, "end": b}`. An omitted bound is `null`.

### Bounds

For a sequence of length `n`:

1. A missing, `null` or NaN start means `0`. A missing, `null` or NaN end means `n`.
2. A negative bound has `n` added to it.
3. Both bounds are clamped to `0` through `n`.
4. The start rounds down and the end rounds up.
5. An end below the start gives an empty result.

### Inputs

- Arrays slice by element and return an array.
- Strings slice by Unicode codepoint and return a string.
- A slice of `null` is `null`.
- Any other input type, or a non-numeric bound, raises a runtime error.

### Non-integer indexes

- A fractional array index is truncated toward zero: indexes `1.1`, `1.5` and `1.7` all read element `1`.
- A NaN array index reads `null`.
- Indexing a string with a number raises, with the message form `Cannot index string with number (1.5)`.

## Deferred corpus coverage

These slice cases need capabilities this story does not depend on. They belong to later stories:

- Cases that build their input with `range`, or use `nan` or `try`.
- Cases that use `rindex` or `map`.
- Slice assignment and deletion, which belong to the path stories.

## Programmatic Acceptance

=== AC slices-forms ===
Intent: Omitted-bound slices, optional slices and slices of a long repeated string evaluate as declared.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value) + "\n", capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


assert run(".[3:2]", [0, 1, 2, 3, 4]) == [[]]
assert run("[.[] | .[1:3]?]", [[0, 1, 2, 3], 5]) == [[[1, 2]]]
assert run("(. * 100000) | .[199998:]", "ab") == ["ab"]
=== END AC slices-forms ===

=== AC slices-bounds ===
Intent: Fractional bounds round outward, strings slice by codepoint, null slices to null and a number input raises.
Encoding: utf-8

import json
import math
import subprocess

def run(program, value):
    return subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

items = list(range(10))
result = run(".[1.2:3.5]", items)
print(result.stdout, result.stderr)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == items[math.floor(1.2):math.ceil(3.5)]

text = "a\u00e9\u4e2dz"
result = run(".[1:-1]", text)
print(result.stdout, result.stderr)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == text[1:-1]

result = run(".[1:2]", None)
print(result.stdout, result.stderr)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) is None

result = run(".[1:2]", 5)
print(result.stdout, result.stderr)
assert result.returncode == 5, result.returncode
=== END AC slices-bounds ===

## User Acceptance

- None.

## Guardrails

- String positions are codepoints, never UTF-8 bytes.
- Preserve generator ordering and multiplicity for multi-output bounds.
- Do not modify any file under `sources/`.
