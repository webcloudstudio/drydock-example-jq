---
drydock_blueprint_id: 63e9d0b1-2eac-418a-9405-43de2dcf5724
drydock_core_id: 63e9d0b1-2eac-418a-9405-43de2dcf5724
---
# FEATURE: Arithmetic

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Binary arithmetic operators and unary negation with jq's per-type rules and error messages. |
| Depends On  | FEATURE-ObjectConstruction.md |
| Provides    | jqi.ops.arithmetic, jqi.errors.describe |
| Phase       | 1 |

## Purpose

Evaluate `+`, `-`, `*`, `/`, `%` and unary `-` in module `jqi.ops.arithmetic`, and publish `jqi.errors.describe`, which renders an operand inside an error message. Numbers are computed as IEEE754 doubles.

## Operand Evaluation Order

For `L op R`, both operands receive the same input. The right generator `R` is the outer loop and the left generator `L` is the inner loop: for each output `b` of `R`, run `L` again and yield `a op b` for each output `a`. So `(10,20) - (1,2)` yields `9, 19, 8, 18`.

## Type Rules

| Operator | Operands | Result |
|---|---|---|
| `+` | either side `null` | the other value |
| `+` | numbers | sum |
| `+` | strings | concatenation |
| `+` | arrays | concatenation |
| `+` | objects | shallow merge; the right side wins on a shared key |
| `-` | numbers | difference |
| `-` | arrays | the left array without any element equal to an element of the right array, order kept |
| `*` | numbers | product |
| `*` | string and number, in either order | string repetition |
| `*` | objects | recursive merge: where both values for a key are objects, merge them; otherwise the right side wins |
| `/` | numbers | quotient; a zero divisor raises |
| `/` | strings | the left string split on the right string |
| `%` | numbers | integer remainder |
| unary `-` | number | negated value |

Every other combination raises.

- **String repetition.** A NaN or negative count yields `null`. Otherwise the count is truncated toward zero, so `0.5` yields `""`. If the UTF-8 byte length of the string times the count is 2147483647 or more, raise `Repeat string result too long` without allocating. An empty string repeated any number of times is `""`.
- **String division.** An empty left string yields `[]`. An empty separator splits the left string into its codepoints. Otherwise every occurrence separates, and empty fields are kept.
- **Remainder.** If either operand is NaN the result is NaN. Otherwise convert each operand to a signed 64-bit integer, truncating toward zero and saturating at the limits, so infinities become the limits. A converted divisor of `0` raises, a divisor of `-1` yields `0`, and otherwise the result takes the sign of the dividend, as in C.
- **Overflow.** A result too large for a double is an infinity, not an internal failure.

## Errors

All errors are `jqi.errors.JqError` carrying a string value. `X` and `Y` below are `describe` of the left and right operands.

| Condition | Message |
|---|---|
| unsupported `+` | `X and Y cannot be added` |
| unsupported `-` | `X and Y cannot be subtracted` |
| unsupported `*` | `X and Y cannot be multiplied` |
| unsupported `/` | `X and Y cannot be divided` |
| zero divisor in `/` | `X and Y cannot be divided because the divisor is zero` |
| unsupported `%` | `X and Y cannot be divided (remainder)` |
| zero divisor in `%` | `X and Y cannot be divided (remainder) because the divisor is zero` |
| unary `-` on a non-number | `X cannot be negated` |

## The `describe` Helper

`jqi.errors.describe(value) -> str` returns the jq type name, a space, and a parenthesized dump of the value, for example `number (0)`.

- The dump is compact JSON. Numbers use the double form that `tojson` uses, never the preserved source literal.
- A dump of at most 29 UTF-8 bytes is used whole.
- A longer dump is cut to the longest prefix of whole codepoints that fits the byte budget, followed by `...`. For a string, array or object the budget is 25 bytes and the closing `"`, `]` or `}` follows the `...`. For any other value the budget is 26 bytes.

Later stories use this helper for every message that embeds a value.

## Deferred Coverage

Corpus cases that need variables, `try`, `nan`, `infinite` or other builtins run in the stories that add them.

## Programmatic Acceptance

=== AC core-004-corpus ===
Intent: The corpus arithmetic cases that need only earlier constructs produce the specified streams.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(?:1\+1|2-1|2-\(-1\)|1e\+0\+0\.001e3|\.\+4|\.\+null|null\+\.|\.a\+\.b|\[1,2,3\]\x20\+\x20\[\.\]|\{"a":1\}\x20\+\x20\{"b":2\}\x20\+\x20\{"c":3\}|"asdf"\x20\+\x20"jkl\x3b"\x20\+\x20\.\x20\+\x20\.\x20\+\x20\.|"\\u0000\\u0020\\u0000"\x20\+\x20\.|42\x20-\x20\.|\[1,2,3,4,1\]\x20-\x20\[\.,3\]|\[10\x20\*\x2020,\x2020\x20/\x20\.\]|1\x20\+\x202\x20\*\x202\x20\+\x2010\x20/\x202|\[16\x20/\x204\x20/\x202,\x2016\x20/\x204\x20\*\x202,\x2016\x20-\x204\x20-\x202,\x2016\x20-\x204\x20\+\x202\]|1e-19\x20\+\x201e-20\x20-\x205e-21|1\x20/\x201e-17|25\x20%\x207|49732\x20%\x20472|\(\[1,2\]\x20\+\x20\[4,5\]\)|\[\.\[\]\x20%\x207\]|\{"k":\x20\{"a":\x201,\x20"b":\x202\}\}\x20\*\x20\.|\{"k":\x20\{"a":\x201,\x20"b":\x202\},\x20"hello":\x20\{"x":\x201\}\}\x20\*\x20\.|\{"k":\x20\{"a":\x201,\x20"b":\x202\},\x20"hello":\x201\}\x20\*\x20\.|\{"a":\x20\{"b":\x201\},\x20"c":\x20\{"d":\x202\},\x20"e":\x205\}\x20\*\x20\.|\[\.\[\]\x20\*\x203\]|\[\.\[\]\x20\*\x20"abc"\]|\.\x20\*\x20100000\x20\|\x20\[\.\[:10\],\.\[-10:\]\]|\.\x20\*\x201000000000|\[\.\[\]\x20/\x20","\]|\[\.\[\]\x20/\x20",\x20"\])$'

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
=== END AC core-004-corpus ===

=== AC core-004-order-and-types ===
Intent: The right operand is the outer loop, remainder follows the dividend's sign, and division and difference follow the per-type rules.

import json
import math
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return json.loads(result.stdout)


left, right = [10, 20], [1, 2]
observed = run("[(.[0][]) - (.[1][])]", [left, right])
assert observed == [a - b for b in right for a in left], observed

for a, b in [(-7, 3), (7, -3), (-7, -3)]:
    observed = run(".[0] % .[1]", [a, b])
    assert observed == int(math.fmod(a, b)), (a, b, observed)

text, separator = "a,b,,c", ","
observed = run(".[0] / .[1]", [text, separator])
assert observed == text.split(separator), observed
assert run(". / \",\"", "") == []

items, removed = [1, 2, 3, 2, 1], [2]
observed = run(".[0] - .[1]", [items, removed])
assert observed == [x for x in items if x not in removed], observed
=== END AC core-004-order-and-types ===

=== AC core-004-runtime-errors ===
Intent: Unsupported operands, zero divisors and oversized repetition exit 5, and earlier output stays written.

import json
import subprocess

cases = [
    ("1 / .", 0),
    ("1 % .", 0),
    ("{} - 1", None),
    (". * null", 1),
    ("-.", "a"),
    (". * 1000000000", "abc"),
]
for program, value in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout[:200], result.stderr)
    assert result.returncode == 5, (program, result.returncode)
    assert result.stdout == "", program

result = subprocess.run(
    ["./jq", "-c", "1, (1 / .)"], input="0", capture_output=True, text=True
)
print(result.returncode, result.stdout, result.stderr)
assert result.returncode == 5, result.returncode
assert [json.loads(line) for line in result.stdout.splitlines()] == [1]
=== END AC core-004-runtime-errors ===

=== AC core-004-describe ===
Intent: The operand dump is kept whole when short and cut on a UTF-8 byte budget at a codepoint boundary when long.

from jqi.errors import describe

short = "abc"
text = describe(short)
assert short in text and "..." not in text, ascii(text)

long_ascii = "a" * 40
text = describe(long_ascii)
assert "a" * 24 in text and "a" * 25 not in text, ascii(text)
assert "..." in text, ascii(text)

wide = "x" * 4 + "\u2606" * 8
text = describe(wide)
assert "x" * 4 + "\u2606" * 6 in text, ascii(text)
assert "\u2606" * 7 not in text, ascii(text)
=== END AC core-004-describe ===

## User Acceptance

- None.

## Guardrails

- Never convert between types implicitly.
- Keep compile failures at exit 3 and runtime errors at exit 5. A zero divisor in constant operands, such as `1/0`, is a runtime error.
- Do not modify any file under `sources/`.
