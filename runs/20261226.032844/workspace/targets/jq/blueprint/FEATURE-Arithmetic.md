---
drydock_blueprint_id: 93ad7ef0-6986-41b6-980f-191f2eb238b2
drydock_core_id: 93ad7ef0-6986-41b6-980f-191f2eb238b2
---
# FEATURE: Arithmetic

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Arithmetic, negation and type-dependent operators with jq error behavior. |
| Depends On  | FEATURE-Construction.md |
| Provides    | jqlang.arithmetic |
| Phase       | 1 |

## Purpose

Evaluate `+ - * / %` and unary minus over the value model (story GEN-003). Numbers compute as IEEE754 doubles. Results keep jq's generator order, and failures are jq runtime errors (exit `5` when uncaught).

Precedence and associativity follow `sources/parser.y`: `*`, `/` and `%` bind tighter than `+` and `-`, and all are left-associative.

## Operand Evaluation Order

Both operands receive the same input. The **right** operand is the outer loop and the **left** operand is the inner loop. `(1,2) + (10,20)` yields `11, 12, 21, 22`. Either operand yielding nothing yields no result. Values yielded before an error stay on stdout.

## Operator Table

| Operator | Operand types | Result |
|---|---|---|
| `+` | `null` and any | the other operand |
| `+` | number, number | sum |
| `+` | string, string | concatenation |
| `+` | array, array | concatenation |
| `+` | object, object | shallow merge; the right value wins |
| `-` | number, number | difference |
| `-` | array, array | left array without every element structurally equal to any element of the right array |
| `*` | number, number | product |
| `*` | string, number (either order) | string repetition |
| `*` | object, object | recursive merge: where both values for a key are objects, merge them; otherwise the right value wins |
| `/` | number, number | quotient |
| `/` | string, string | split the left string by the right |
| `%` | number, number | integer remainder |
| unary `-` | number | negation |

Every other combination raises a type error.

- **Repetition.** A negative or NaN count yields `null`. Otherwise the count truncates toward zero, so `0` and `0.5` yield `""` and `3.7` repeats three times. An empty string yields `""` for any count without looping over it. A result of 2147483647 bytes or more raises `Repeat string result too long`, checked before allocating.
- **Split.** An empty left string yields `[]`. An empty separator splits into single characters.
- **Remainder.** NaN in either operand yields NaN. Otherwise both operands truncate toward zero to signed 64-bit integers, saturating at the limits (so infinities become the limits). A divisor that truncates to `0` raises. A divisor of `-1` yields `0`. The remainder takes the sign of the dividend.
- **Division.** A divisor equal to `0` raises, including `0/0`.
- **Merge depth.** A recursive object merge deeper than 10000 levels raises `Object merge too deep`. The traversal does not depend on the default Python recursion limit.

Array difference compares structurally: a boolean never equals a number, and object key order is irrelevant.

## Error Values

An arithmetic error is a catchable jq error whose value is a string:

| Failure | Message form |
|---|---|
| type mismatch | `TYPE (DUMP) and TYPE (DUMP) cannot be added` (`subtracted`, `multiplied`, `divided`, `divided (remainder)`) |
| zero divisor | `number (A) and number (B) cannot be divided because the divisor is zero` |
| zero remainder divisor | `number (A) and number (B) cannot be divided (remainder) because the divisor is zero` |
| negation | `TYPE (DUMP) cannot be negated` |

`TYPE` is `null`, `boolean`, `number`, `string`, `array` or `object`.

`DUMP` is the compact JSON text of the value, limited to 29 UTF-8 bytes. A longer dump is cut as follows:

1. The closing delimiter is `"` for a string, `]` for an array, `}` for an object, and nothing otherwise.
2. Keep the first 25 bytes when there is a delimiter, or 26 when there is none.
3. Back off to a whole-character boundary.
4. Append `...` and the delimiter.

This helper is shared: later builtins that report values in errors reuse it.

Corpus cases that read these messages through `try`/`catch` run with FEATURE-Errors.md. Deep-merge cases run with FEATURE-Robustness.md. Large-literal, NaN and infinity cases run with FEATURE-Math.md.

## Programmatic Acceptance

=== AC gen-003-corpus ===
Intent: The interpreter evaluates the arithmetic and construction programs of the story on their declared inputs.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import subprocess

SELECT = r'^(?:1\+1|2-1|2-\(-1\)|1e\+0\+0\.001e3|\.\+4|\.\+null|null\+\.|\.a\+\.b|\[1,2,3\] \+ \[\.\]|\{"a":1\} \+ \{"b":2\} \+ \{"c":3\}|"asdf" \+ "jkl;" \+ \. \+ \. \+ \.|42 - \.|\[1,2,3,4,1\] - \[\.,3\]|\[10 \* 20, 20 / \.\]|1 \+ 2 \* 2 \+ 10 / 2|\[16 / 4 / 2, .*|1e-19 \+ 1e-20 - 5e-21|1 / 1e-17|25 % 7|49732 % 472|\[\.\[\] \* 3\]|\[\.\[\] \* "abc"\]|\. \* 1000000000|\[\.\[\] / ","\]|\[\.\[\] / ", "\]|\{.*\} \* \.|\[\.\[\] % 7\]|\(\[1,2\] \+ \[4,5\]\))$'

cases = [
    ("1+1", None, [2]),
    ("2-1", None, [1]),
    ("1 + 2 * 2 + 10 / 2", None, [10]),
    ('{"a":1} + {"b":2} + {"c":3}', None, [{"a": 1, "b": 2, "c": 3}]),
    ("25 % 7", None, [4]),
    ("[1,2,3,4,1] - [.,3]", 1, [[2, 4]]),
    ("[1,2,3] + [.]", 9, [[1, 2, 3, 9]]),
    ('"asdf" + "jkl;" + . + . + .', "x", ["asdfjkl;xxx"]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC gen-003-corpus ===

=== AC gen-003-order ===
Intent: Multi-output operands iterate the right side in the outer loop, shown by subtraction where the order is visible.

import json
import subprocess

left = [1, 2]
right = [10, 20]
program = "[(1,2) - (10,20)]"
result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True, timeout=10)
print(result.stdout)
print(result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == [a - b for b in right for a in left]
=== END AC gen-003-order ===

=== AC gen-003-errors ===
Intent: Zero divisors, type mismatches and oversize repetition exit 5 and keep the output produced before the error.

import json
import subprocess

programs = [
    "1, (1 / 0)",
    "1, (1 % 0)",
    "1, ({} + 1)",
    "1, ([1] * 2)",
    '1, -"a"',
    '1, ("abc" * 1000000000)',
]
for program in programs:
    result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True, timeout=10)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 5, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == [1], program
=== END AC gen-003-errors ===

## User Acceptance

- None.

## Guardrails

- Compute with IEEE754 doubles; do not introduce decimal arithmetic.
- Booleans are not numbers for any operator, even though Python treats `bool` as `int`.
- Never mutate an operand value in place.
- No program or input may produce a Python traceback or exit `1`.
