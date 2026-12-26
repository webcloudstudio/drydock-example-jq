---
drydock_blueprint_id: eeac5c32-02ca-4937-8702-9cf905b651e1
drydock_core_id: eeac5c32-02ca-4937-8702-9cf905b651e1
---
# FEATURE: Arithmetic

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | The binary operators + - * / % and unary negation across jq types, with jq's run-time errors. |
| Depends On  | FEATURE-ErrorHandling.md |
| Provides    | arithmetic operators in jq -c |
| Phase       | 2 |

## Purpose

Evaluate `+`, `-`, `*`, `/`, `%` and unary `-` with the per-type rules of the manual. Failures are catchable jq errors. Uncaught, they exit `5`.

## Generator order

Both operands receive the same input. When both are generators, the right operand is the outer loop and the left operand is the inner loop, as `sources/parser.y` binary operators evaluate. `(10,20) + (1,2)` yields 11, 21, 12, 22.

Constant operands must not turn a run-time error into a compile error. `try (1/0) catch .` compiles and catches.

## Type rules

| Operator | Operands | Result |
|---|---|---|
| `+` | `null` and any value | the other value |
| `+` | numbers | double sum |
| `+` | strings, arrays | concatenation |
| `+` | objects | shallow merge, right value wins |
| `-` | numbers | double difference |
| `-` | arrays | left array without every element equal to any element of the right |
| `*` | numbers | double product |
| `*` | string and number, either order | the string repeated |
| `*` | objects | recursive merge: two object values merge, otherwise the right value wins |
| `/` | numbers | double quotient |
| `/` | strings | left split by the right; an empty left gives `[]`; an empty separator gives the codepoints |
| `%` | numbers | integer remainder |

Any other combination raises.

Element equality for array difference is jq structural equality. Booleans never equal numbers.

### String repetition

- A negative or NaN count gives `null`.
- Otherwise the count truncates to an integer. A count of zero, including 0.5, gives `""`.
- A result whose length would reach 2147483647 bytes raises `Repeat string result too long`. Check this before allocating.
- Repeating the empty string gives `""` for any non-negative count.

### Modulo

- If either operand is NaN the result is NaN.
- Each operand truncates toward zero and saturates to the signed 64-bit range, so infinities become the range limits.
- A truncated divisor of zero raises. A divisor of -1 gives 0.
- The remainder takes the sign of the dividend. Python's `%` takes the sign of the divisor and must not be used directly on signed operands.

### Negation

Unary `-` negates a number as a double. Any other type raises `<type> (<dump>) cannot be negated`.

## Error messages

A value is described as `<type> (<dump>)`.

| Failure | Message |
|---|---|
| `+` | `<a> and <b> cannot be added` |
| `-` | `<a> and <b> cannot be subtracted` |
| `*` | `<a> and <b> cannot be multiplied` |
| `/` type mismatch | `<a> and <b> cannot be divided` |
| `/` by zero | `<a> and <b> cannot be divided because the divisor is zero` |
| `%` type mismatch | `<a> and <b> cannot be divided (remainder)` |
| `%` by zero | `<a> and <b> cannot be divided (remainder) because the divisor is zero` |

### Dump truncation

The dump is the compact JSON text of the value, with numbers in double form. A dump of at most 29 UTF-8 bytes is used whole. A longer dump is cut on a UTF-8 character boundary and gets an ellipsis:

- A string keeps at most 25 bytes, then `..."`.
- An array keeps at most 25 bytes, then `...]`.
- An object keeps at most 25 bytes, then `...}`.
- Any other value keeps at most 26 bytes, then `...`.

This is one shared helper in the error layer, reused by later stories.

## Depth limit

Recursive object merge nested deeper than 10000 raises `Object merge too deep`. The error is catchable and never a Python traceback.

## Programmatic Acceptance

=== AC arithmetic-corpus-probe ===
Intent: The arithmetic corpus selector matches at least one staged case, proven in process without running any case.
Suite: scoped

import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"^(1\+1|2-1|2-\(-1\)|1 \+ 2 \* 2 \+ 10 / 2|25 % 7|49732 % 472)$|^try \(1[/%](\.|0)\) catch \.$|^try \(0/0\)"

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
selected = [case for case in cases if re.search(SELECT, case.program)]
print(f"{len(selected)} of {len(cases)} cases selected")
assert len(selected) > 0, f"selector matched no case: {SELECT}"
=== END AC arithmetic-corpus-probe ===

=== AC arithmetic-type-rules ===
Intent: Operators follow generator order and per-type rules for numbers, strings, arrays, objects and null.
Suite: scoped

import json
import subprocess

merge_input = {"a": {"k": {"x": 1, "y": 2}}, "b": {"k": {"y": 0, "z": 3}}}
cases = [
    ("[(10,20) + (1,2)]", None, [11, 21, 12, 22]),
    ("[(10,20) - (1,2)]", None, [9, 19, 8, 18]),
    ("[-(1,2)]", None, [-1, -2]),
    ("[-.]", 5, [-5]),
    ("[-7 % 3, 7 % -3, 7.9 % 3]", None, [-1, 1, 1]),
    ("[null + 1, 2 + null]", None, [1, 2]),
    (".[0] - .[1]", [[1, 2, 1, 3, 2], [1, 2]], [3]),
    (".a * .b", merge_input, {"k": {"x": 1, "y": 0, "z": 3}}),
    (".a + .b", merge_input, {"k": {"y": 0, "z": 3}}),
    ('[. * 3, 3 * ., . * 1.5, . * 0, . * -1]', "ab", ["ababab", "ababab", "ab", "", None]),
    ('. / ","', "a,b,,c", ["a", "b", "", "c"]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == [expected], program
=== END AC arithmetic-type-rules ===

=== AC arithmetic-errors ===
Intent: Invalid operand types and oversized repetition raise at run time, after earlier outputs.
Suite: scoped

import json
import subprocess

cases = [
    ('1 + "a"', None),
    ("{} - 1", None),
    ("[1] * 2", None),
    ("true % 1", None),
    ("-.", "foo"),
    (". * 1000000000", "abc"),
]
for program, value in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stderr)
    assert result.returncode == 5, program
    assert result.stdout == "", program

partial = subprocess.run(
    ["./jq", "-c", "1, (1/0)"], input="null", capture_output=True, text=True
)
print(partial.returncode, partial.stdout, partial.stderr)
assert partial.returncode == 5
assert [json.loads(line) for line in partial.stdout.splitlines()] == [1]
=== END AC arithmetic-errors ===

=== AC arithmetic-merge-depth ===
Intent: Merging objects within the depth limit succeeds, and merging beyond it raises a run-time error.
Suite: scoped

import json
import subprocess

levels = 9997
deep = '{"a":' * levels + "{}" + "}" * levels
payload = "[" + deep + "," + deep + "]"

shallow = subprocess.run(
    ["./jq", "-c", "(.[0] * .[1]) | .b"], input=payload, capture_output=True, text=True
)
print(shallow.returncode, shallow.stderr[:500])
assert shallow.returncode == 0
assert [json.loads(line) for line in shallow.stdout.splitlines()] == [None]

program = "({a:{a:{a:{a:{a:.[0]}}}}} * {a:{a:{a:{a:{a:.[1]}}}}}) | .b"
over = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True)
print(over.returncode, over.stderr[:500])
assert over.returncode == 5
assert over.stdout == ""
=== END AC arithmetic-merge-depth ===

## User Acceptance

- None.

## Guardrails

- Never emit a Python traceback for a type mismatch, zero divisor, or depth failure.
- Arithmetic results are doubles and do not retain any source literal.
- Do not modify anything under `sources/`.
