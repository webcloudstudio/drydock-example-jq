# FEATURE: Comparison and Boolean Operators

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | One total order and one structural equality over jq values, plus comparison, boolean and alternative operators. |

## Purpose

Implement `==`, `!=`, `<`, `<=`, `>`, `>=`, `and`, `or`, `not` and `//`. The story provides `value-order`: a single comparison function and a single equality function that every later sorting and searching feature calls. Any equality already used by the arithmetic operators, such as array subtraction, uses the same function.

## Behavior

### Total order

Values order as follows:

1. `null`
2. `false`
3. `true`
4. numbers
5. strings, by codepoint
6. arrays, lexically element by element, a prefix before the longer array
7. objects, first by their sorted key arrays, then by values taken in sorted key order

- Numbers compare as doubles. A retained literal does not change a comparison.
- NaN is never equal to anything, including itself, and orders below every other number.
- A boolean never equals a number. The Python rule that `True == 1` must not leak through, including inside arrays and objects.
- Object equality ignores key order.
- The comparison and equality functions are structured so the depth limit story can bound their recursion.

### Comparison operators

For `a op b`, both sides receive the same input. Each output of `b` is the outer loop and each output of `a` is the inner loop, as for arithmetic. The result is always a boolean.

### Truthiness, `and`, `or`, `not`

- `false` and `null` are the only false values. `0`, `""`, `[]` and `{}` are true.
- `a and b`: for each output of `a`, a false value yields `false` without evaluating `b`. A true value yields one boolean per output of `b`.
- `a or b`: for each output of `a`, a true value yields `true` without evaluating `b`. A false value yields one boolean per output of `b`.
- `not` is a builtin of arity 0 that negates the truthiness of its input.

### Alternative `//`

`a // b` yields, in order, every true output of `a` as it is produced. When `a` has finished and yielded none, it yields all outputs of `b`, unfiltered. Errors raised by `a` propagate and are not replaced by `b`.

## Programmatic Acceptance

=== AC comparison-corpus ===
Intent: The comparison, negation and alternative corpus cases owned by this story pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(\[10 >|\[ 10 ==|\["hello" ==|\[\[1,2,3\] ==|\[\.\[\] \| not\]|\[\.\[\] \| \[\.foo\[\] //)'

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
=== END AC comparison-corpus ===

=== AC comparison-total-order ===
Intent: Every comparison operator agrees with the jq total order on adjacent values spanning all types.

import json
import os
import subprocess

ordered = [
    None, False, True, -1, 2, "A", "a", "ab", [], [1], [1, 2], [2],
    {}, {"a": 1}, {"a": 2}, {"a": 1, "b": 1}, {"b": 0},
]
program = "[.a < .b, .a <= .b, .a > .b, .a >= .b, .a == .b, .a != .b]"
for low, high in zip(ordered, ordered[1:]):
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps({"a": low, "b": high}),
        capture_output=True,
        text=True,
    )
    print(low, high, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    assert json.loads(result.stdout) == [True, True, False, False, False, True]
=== END AC comparison-total-order ===

=== AC comparison-equality ===
Intent: Equality ignores object key order and numeric spelling, and never equates a boolean with a number.

import json
import os
import subprocess

pairs = [
    ('{"a":{"x":1,"y":2},"b":{"y":2.0,"x":1}}', True),
    ('{"a":true,"b":1}', False),
    ('{"a":[false],"b":[0]}', False),
    ('{"a":"1","b":1}', False),
]
for payload, same in pairs:
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", ".a == .b"],
        input=payload,
        capture_output=True,
        text=True,
    )
    print(payload, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    assert json.loads(result.stdout) is same
=== END AC comparison-equality ===

=== AC comparison-generators ===
Intent: Boolean, comparison and alternative operators follow jq loop order and keep every true left output.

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


left = [False, True]
right = [True, False]
data = {"l": left, "r": right}
both = [v for a in left for v in ([bool(b) for b in right] if a else [False])]
either = [v for a in left for v in ([True] if a else [bool(b) for b in right])]
assert run("[.l[] and .r[]]", data) == [both]
assert run("[.l[] or .r[]]", data) == [either]

low = [1, 2]
high = [2, 1]
assert run("[.l[] < .r[]]", {"l": low, "r": high}) == [[a < b for b in high for a in low]]

mixed = [False, None, 1, 2]
fallback = [False, 9]
assert run("[.l[] // .r[]]", {"l": mixed, "r": fallback}) == [[1, 2]]
assert run("[.l[] // .r[]]", {"l": [False, None], "r": fallback}) == [fallback]
assert run("[.l[] // .r[]]", {"l": [], "r": fallback}) == [fallback]
=== END AC comparison-generators ===

=== AC comparison-short-circuit ===
Intent: The right side of and/or is not evaluated when the left side already decides the result.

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
    return result


skipped_and = run(".a and (1 / .b)", {"a": False, "b": 0})
assert skipped_and.returncode == 0, skipped_and.returncode
assert json.loads(skipped_and.stdout) is False

skipped_or = run(".a or (1 / .b)", {"a": True, "b": 0})
assert skipped_or.returncode == 0, skipped_or.returncode
assert json.loads(skipped_or.stdout) is True

evaluated = run(".a and (1 / .b)", {"a": True, "b": 0})
assert evaluated.returncode == 5, evaluated.returncode
=== END AC comparison-short-circuit ===

## User Acceptance

- None.

## Guardrails

- There is exactly one total order and one structural equality in the product.
- Preserve generator ordering and multiplicity.
- Do not modify any file under `sources/`.
