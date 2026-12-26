---
drydock_blueprint_id: c32f4121-42e0-4224-b94b-c0d8ff1134e3
drydock_core_id: c32f4121-42e0-4224-b94b-c0d8ff1134e3
---
# FEATURE: Array and Object Construction

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Array collection, object construction with cartesian products, and recursive descent. |

## Purpose

Build arrays and objects from generator streams and walk a value with `..`.

## Status

Planned.

## Trigger

A program that uses `[...]`, `{...}` or `..`.

## Sequence

1. Compile the construction node over its sub-filters.
2. Evaluate the sub-filters on the node's input.
3. Yield each constructed value.

## Routes

- None.

## Reads

- The input value.

## Writes

- None.

## Behavior

### Arrays

`[f]` yields exactly one array holding every output of `f` in order. `[]` is the empty array. An error inside `f` propagates and no array is yielded.

### Objects

- Keys may be an identifier, a keyword, a string, or a parenthesized expression.
- `{a}` and `{"a"}` mean `{a: .a}`.
- Every key and value expression is evaluated on the object's input.
- Multi-output keys and values form a cartesian product. The first pair varies slowest, and within a pair the key varies slower than the value.
- A pair with no output yields no object.
- A later duplicate key replaces the earlier value.
- A key that is not a string raises `JqError` with `Cannot use <describe(key)> as object key`.

Variable and `$__loc__` shorthands are evaluated by the stories that provide bindings and location. Interpolated string keys arrive with string interpolation. Compile-time rejection of constant non-string keys belongs to static resolution.

### Recursive descent

`..` yields the input, then recursively every element or object value, in pre-order. Scalars yield only themselves. It uses an explicit stack.

## Programmatic Acceptance

=== AC construction-corpus ===
Intent: The interpreter evaluates the construction programs of this story that need only literals, access and construction.
Suite: scoped

import json
import subprocess

cases = [
    ("[1,2,3]", "null", [[1, 2, 3]]),
    ("[]", "null", [[]]),
    ("[{}]", "null", [[{}]]),
    ("{a: 1}", "null", [{"a": 1}]),
    ("{a, b}", '{"a":1,"b":2}', [{"a": 1, "b": 2}]),
    ("[..]", "[1]", [[[1], 1]]),
    ("[.[]]", "[1,2]", [[1, 2]]),
    ("{x: (1,2)}, {x: 3} | .x", "null", [1, 2, 3]),
]
for program, data, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=data, capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC construction-corpus ===

=== AC construction-product-order ===
Intent: Multi-output keys and values form products in jq order, and recursive descent is pre-order.

import json
import subprocess

tree = {"a": [1, {"b": 2}]}
cases = [
    (
        "{a: .x[], b: .y[]}",
        {"x": [1, 2], "y": [3, 4]},
        [{"a": 1, "b": 3}, {"a": 1, "b": 4}, {"a": 2, "b": 3}, {"a": 2, "b": 4}],
    ),
    (
        "{(.k[]): .v[]}",
        {"k": ["p", "q"], "v": [1, 2]},
        [{"p": 1}, {"p": 2}, {"q": 1}, {"q": 2}],
    ),
    ("{a: .x[]}", {"x": []}, []),
    ('{"a"}', {"a": 5, "b": 6}, [{"a": 5}]),
    ("..", tree, [tree, tree["a"], 1, tree["a"][1], 2]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC construction-product-order ===

=== AC construction-key-type ===
Intent: A computed key that is not a string raises at run time.

import json
import subprocess

result = subprocess.run(
    ["./jq", "-c", "{(.n): 1}"], input=json.dumps({"n": 5}), capture_output=True, text=True
)
print(result.returncode, result.stdout, result.stderr)
assert result.returncode == 5
assert result.stdout == ""
=== END AC construction-key-type ===

## User Acceptance

- None.

## Guardrails

- Keep object insertion order.
- Do not mutate a value that another output already holds.
