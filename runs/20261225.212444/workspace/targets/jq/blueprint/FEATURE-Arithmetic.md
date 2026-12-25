# FEATURE: Arithmetic and Interpolation

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Arithmetic operators, unary negation and string interpolation across jq value types. |
| Depends On  | FEATURE-CliErrors.md |
| Provides    | value-operators |
| Phase       | 1 |

## Purpose

Implement `+ - * / %`, unary minus and `"\(exp)"` interpolation as the manual and the corpus define them.

## Operators

Numbers compute in IEEE754 double precision.

| Operator | Operands | Result |
|---|---|---|
| `+` | `null` and any value | The other value |
| `+` | numbers | Sum |
| `+` | strings | Concatenation |
| `+` | arrays | Concatenation |
| `+` | objects | Shallow merge. The right value wins on a shared key. |
| `-` | numbers | Difference |
| `-` | arrays | The left array without every element equal to any element of the right |
| `*` | numbers | Product |
| `*` | string and number, in either order | The string repeated |
| `*` | objects | Recursive merge. Shared keys whose two values are objects merge again. Otherwise the right wins. |
| `/` | numbers | Quotient |
| `/` | strings | The left split on the right. An empty separator splits into codepoints. An empty left string gives `[]`. |
| `%` | numbers | Integer remainder |

### String repetition

- A negative count or NaN gives `null`.
- The count is truncated toward zero, so a count in `[0, 1)` gives `""`.
- A result of 2147483647 UTF-8 bytes or more raises `Repeat string result too long`. The size is checked before the string is built.
- Repeating an empty string gives an empty string for any non-negative count.

### Remainder

- If either operand is NaN, the result is NaN.
- Each operand is truncated toward zero to a signed 64-bit integer. Infinities and out-of-range values saturate at the range limits.
- A zero divisor raises. A divisor of `-1` gives `0`.
- Otherwise the result takes the sign of the dividend.

### Unary minus

`-f` negates each number that `f` produces. Any other type raises `<type> (<dump>) cannot be negated`.

## Errors

All messages use the formatter of FEATURE-CliErrors.md.

| Case | Message |
|---|---|
| Unsupported `+` | `<type> (<dump>) and <type> (<dump>) cannot be added` |
| Unsupported `-` | `... cannot be subtracted` |
| Unsupported `*` | `... cannot be multiplied` |
| Unsupported `/` | `... cannot be divided` |
| Unsupported `%` | `... cannot be divided (remainder)` |
| Zero divisor for `/` | `... cannot be divided because the divisor is zero` |
| Zero divisor for `%` | `... cannot be divided (remainder) because the divisor is zero` |

Constant folding may evaluate literal operands early, but an error it finds is still raised at run time.

## Generator operands

For a binary arithmetic operator, the right operand is the outer loop and the left operand is the inner loop. Both see the same input.

## String interpolation

- A string result is inserted as is. Any other value is inserted as compact JSON.
- Interpolation concatenates from left to right, so the rightmost interpolation is the outermost loop.
- An interpolation that produces no value makes the whole string produce no value.

## Programmatic Acceptance

=== AC eval-operators-corpus ===
Intent: The corpus arithmetic, negation, splitting, repetition and interpolation cases that need only core evaluation pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(1\+1$|2-1$|2-\(-1\)$|25 % 7$|49732 % 472$|1 \+ 2 \* 2|\[16 / 4|\.a\+\.b$|"asdf" \+|"inter|1e\+0\+|\.\+4$|\.\+null$|null\+\.$|\[1,2,3\] \+ \[\.\]$|"\\u0000\\u0020|42 - \.$|\[1,2,3,4,1\] - |\[10 \* 20,|1e-19 \+|1 / 1e-17$|\[\.\[\] % 7\]$|\[\.\[\] \* |\. \* 1000000000$|\[\.\[\] / "|\.e0,|-1$)'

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
=== END AC eval-operators-corpus ===

=== AC eval-operators-products ===
Intent: Generator operands iterate with the right side outermost, interpolation follows the same order, and objects merge recursively.

import json
import subprocess


def run(program, document):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(document),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


numbers = {"a": [1, 2], "b": [10, 20]}
assert run(".a[] + .b[]", numbers) == [x + y for y in numbers["b"] for x in numbers["a"]]

words = {"a": ["p", "q"], "b": ["r", "s"]}
lines = run(r'"\(.a[])-\(.b[])"', words)
assert [line.split("-") for line in lines] == [[x, y] for y in words["b"] for x in words["a"]]

nested = {"k": [1, {"m": None}]}
encoded = run(r'"\(.)"', nested)
assert [json.loads(text) for text in encoded] == [nested]

pair = {"l": {"k": {"a": 1, "b": 2}}, "r": {"k": {"a": 0, "c": 3}}}
merged = {"k": {**pair["l"]["k"], **pair["r"]["k"]}}
assert run(".l * .r", pair) == [merged]
assert run(".l + .r", pair) == [{**pair["l"], **pair["r"]}]
=== END AC eval-operators-products ===

=== AC eval-operators-errors ===
Intent: Unsupported operand types and zero divisors raise at run time, including when both operands are literals.

import json
import subprocess

for program, document in (
    (".a + .b", {"a": 1, "b": "x"}),
    ("1 / .", 0),
    ("1 % .", 0),
    ("1 / 0", None),
    ("-.", "x"),
):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(document),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 5, (program, result.returncode)
    assert result.stdout.splitlines() == []
=== END AC eval-operators-errors ===

## User Acceptance

- None.

## Guardrails

- Do not convert types implicitly beyond the `null` identity of `+`.
- Preserve the operand iteration order of the generator product.
- Do not modify any file under `sources/`.
