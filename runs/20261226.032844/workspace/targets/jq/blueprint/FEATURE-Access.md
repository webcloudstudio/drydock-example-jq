---
drydock_blueprint_id: f9d210eb-a058-43ef-a5c2-95a7bb9d94b0
drydock_core_id: f9d210eb-a058-43ef-a5c2-95a7bb9d94b0
---
# FEATURE: Access, Iteration, Pipe and Comma

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Field access, indexing, iteration, optional forms, pipe and comma as ordered streams. |

## Purpose

Provide the core generator operations on which every later feature builds.

## Status

Planned.

## Trigger

A program that uses `.foo`, `."foo"`, `.[...]`, `.[]`, `?`, `|` or `,`.

## Sequence

1. The parser supplies the syntax tree.
2. Each node compiles to a generator filter.
3. Outputs stream to stdout in order.

## Routes

- None.

## Reads

- The input value of each filter.

## Writes

- None.

## Behavior

### Pipe and comma

- `a | b` runs `b` once for each output of `a`, in order.
- `a, b` yields all outputs of `a`, then all outputs of `b`, on the same input.

### Field and index

- `.foo`, `."foo"` and `.["foo"]` are equivalent on objects. A missing key yields `null`. A constant string without interpolation is evaluated here.
- `.[n]` indexes arrays from zero. Negative `n` counts from the end. Out of range yields `null`.
- A fractional array index is truncated toward zero. A NaN index yields `null`.
- A field or index on `null` yields `null`.
- In `E[K]`, `K` is evaluated against the input of the whole expression, not against the output of `E`.
- A generator key yields one result per key value. `K` is the outer loop and `E` the inner one, so `(.a,.b)[0,1]` yields `.a[0]`, `.b[0]`, `.a[1]`, `.b[1]`.

### Iteration

`.[]` yields array elements in order, or object values in insertion order. An empty container yields nothing. Iterating any other value, including `null`, raises.

### Errors

Invalid access raises `JqError` with jq's message form. Outputs produced before the raise are kept and the program exits 5.

| Situation | Message |
|---|---|
| String key on a non-object | `Cannot index <type> with string ("<key>")` |
| Number key on a value that is not an array or null | `Cannot index <type> with number (<n>)` |
| Iteration of a non-container | `Cannot iterate over <describe(value)>` |

Key text is truncated by the same rule as `describe`.

### Optional forms

`?` after a field, index or iteration suppresses that operation's error and yields nothing for it. It does not suppress errors raised inside the expression that produced the target or the key.

## Programmatic Acceptance

=== AC access-corpus ===
Intent: The interpreter evaluates the field, iteration, pipe and comma forms of the access story on their declared inputs.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import subprocess

SELECT = r'^(?:\.foo(?: \| \.bar|\.bar|_bar)?|\.\["foo"\]\.bar|\."foo"\."bar"|\.\[\]|1,1|1,\.)$'

cases = [
    (".foo", {"foo": 42}, [42]),
    (".foo | .bar", {"foo": {"bar": 42}}, [42]),
    ('.["foo"].bar', {"foo": {"bar": 42}}, [42]),
    ('."foo"."bar"', {"foo": {"bar": 42}}, [42]),
    (".[]", [1, 2], [1, 2]),
    ("1,1", None, [1, 1]),
    ("1,.", None, [1, None]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC access-corpus ===

=== AC access-streams ===
Intent: Indexing and iteration keep jq's order and multiplicity, including generator keys, null input and optional forms.

import json
import subprocess

cases = [
    (".[4,2]", ["a", "b", "c", "d", "e"], ["e", "c"]),
    (".[-2]", [1, 2, 3], [2]),
    ("(.a,.b)[0,1]", {"a": [1, 2], "b": [3, 4]}, [1, 3, 2, 4]),
    (".foo[.baz]", {"foo": {"bar": 4}, "baz": "bar"}, [4]),
    (".[]", {"z": 1, "a": 2}, [1, 2]),
    (".a, .[0]", None, [None, None]),
    (".[5], .[-5]", [1], [None, None]),
    (".[]?, .a?", 5, []),
    (".[] | .a", [{"a": 1}, {"a": 2}], [1, 2]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC access-streams ===

=== AC access-errors ===
Intent: Invalid access exits 5, keeps the outputs produced before it, and names the offending type and key.

import json
import os
import subprocess
import sys

def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    return result

partial = run(".[] | .a", [{"a": 1}, 2, {"a": 3}])
assert partial.returncode == 5
assert [json.loads(line) for line in partial.stdout.splitlines()] == [1]

for program, value in ((".[]", None), (".a", 1), (".[0]", {})):
    result = run(program, value)
    assert result.returncode == 5, program
    assert result.stdout == "", program

sys.path.insert(0, os.getcwd())
from jqlang.errors import JqError
from jqlang.evaluator import compile_program

key = "zzz"
message = None
try:
    list(compile_program("." + key).run(1))
except JqError as error:
    message = error.value
print(message)
assert message is not None
assert key in message
assert "number" in message.split()
=== END AC access-errors ===

## User Acceptance

- None.

## Guardrails

- Never collect a stream where it can be yielded lazily.
- Preserve output order, multiplicity and partial output before an error.
