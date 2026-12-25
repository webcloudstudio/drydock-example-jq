---
drydock_blueprint_id: d4e658ab-713d-42b6-93f3-99d42aeddeb6
drydock_core_id: d4e658ab-713d-42b6-93f3-99d42aeddeb6
---
# FEATURE: Operators

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Arithmetic, comparison, boolean, negation and alternative operators with one total order and one equality. |
| Depends On  | FEATURE-EvalCore.md, FEATURE-Construction.md |
| Provides    | jqi.ops.compare, jqi.ops.equal, jqi.ops.binary |
| Phase       | 1 |

## Purpose

Give the jq operators their type-specific meanings.

## Interface (`jqi.ops`)

| Name | Contract |
|---|---|
| `binary(op, left, right)` | `op` is one of `+ - * / % == != < > <= >=`. Returns the value or raises `JqError`. |
| `compare(left, right)` | Negative, zero or positive by the jq total order. |
| `equal(left, right)` | Structural equality, returns `bool`. |

Later ordering, grouping and containment stories reuse `compare` and `equal`.

## Behavior

### Loop order

- Arithmetic and comparison: the right operand is the outer loop, so `(1,2)+(10,20)` yields `11,12,21,22`.
- `and` and `or`: the left operand is the outer loop. The right operand is evaluated only when the left output does not decide the result. Results are booleans.
- Both operands see the same input.

### Total order and equality

- Order: `null`, `false`, `true`, numbers, strings (by codepoint), arrays (lexicographic), objects.
- Objects compare their sorted key arrays first, then values in sorted key order.
- Equality ignores key order. A boolean never equals a number. `1` equals `1.0`.
- NaN equals nothing, including itself, and sorts below other numbers.
- Comparison of very deep values is bounded by FEATURE-DepthLimits.md; write both functions so that a depth counter can be added.

### Arithmetic

Results of arithmetic are IEEE754 doubles.

| Operator | Types | Result |
|---|---|---|
| `+` | `null` and anything | the other value |
| `+` | numbers, strings, arrays | sum or concatenation |
| `+` | objects | shallow merge, right side wins |
| `-` | numbers | difference |
| `-` | arrays | left without every element equal to one in the right |
| `*` | numbers | product |
| `*` | string and number, either order | string repeated `trunc(n)` times; negative or NaN `n` gives `null` |
| `*` | objects | recursive merge: two object values merge, otherwise the right side wins |
| `/` | numbers | quotient; a zero divisor is an error |
| `/` | strings | split on the separator; an empty separator splits into codepoints; an empty input gives `[]` |
| `%` | numbers | see below |

- A repetition whose result would reach 2147483647 bytes raises `Repeat string result too long`, checked before allocating. Repeating the empty string is always `""`.
- `%`: a NaN operand gives NaN. Otherwise both operands are truncated to integers and clamped to the signed 64-bit range. A zero divisor is an error; a divisor of `-1` gives `0`; the result takes the sign of the dividend.

### Error messages

`<a>` and `<b>` are `<type> (<value>)`, with the value truncated as jq does in messages: a dump longer than 29 bytes is cut on a codepoint boundary and ends with `..."` for strings (25 bytes kept) or `...` otherwise (26 bytes kept).

- `<a> and <b> cannot be added`, `cannot be subtracted`, `cannot be multiplied`, `cannot be divided`
- `<a> and <b> cannot be divided because the divisor is zero`
- `<a> and <b> cannot be divided (remainder) because the divisor is zero`
- `<a> cannot be negated`

### Negation, `not`, alternative

- `-X` negates a number and raises for every other type.
- `not` is a registered builtin of arity 0 returning the negated truth of its input. Only `false` and `null` are false.
- `A // B` yields every output of `A` that is not `false` or `null`. `B` is evaluated only when there were none. Errors from `A` propagate.

### Modes

Operators yield `path = None` in path mode. `A // B` keeps the paths of whichever side supplies the outputs.

## Programmatic Acceptance

=== AC operators-loop-order ===
Intent: Arithmetic takes the right operand as the outer loop, boolean operators the left, and the alternative operator falls back only when nothing truthy was produced.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0
    return [json.loads(line) for line in result.stdout.splitlines()]


doc = {"a": [1, 2], "b": [10, 20]}
assert run(".a[] + .b[]", doc) == [x + y for y in doc["b"] for x in doc["a"]]

flags = {"a": [True, False], "b": [True, False]}
expected = []
for left in flags["a"]:
    expected.extend([right for right in flags["b"]] if left else [False])
assert run(".a[] and .b[]", flags) == expected

assert run("(false, null, 1) // 42", None) == [1]
assert run("empty // 42", None) == [42]
assert run(".[] // 42", [False, None]) == [42]
assert run(".[] | not", [True, None, 0]) == [False, True, False]
=== END AC operators-loop-order ===

=== AC operators-type-semantics ===
Intent: The binary helper applies the type-specific meanings of the arithmetic operators.

import json
import math
import sys

sys.path.insert(0, ".")
from jqi.jsonio import dumps, parse_stream
from jqi.ops import binary


def apply(op, left, right):
    a, b = next(iter(parse_stream(json.dumps([left, right]))))
    out = json.loads(dumps(binary(op, a, b)))
    print(left, op, right, "->", out)
    return out


assert apply("+", None, 3) == 3
assert apply("+", {"a": 1, "b": 1}, {"b": 2}) == {"a": 1, "b": 2}
assert apply("-", [1, 2, 3, 2], [2]) == [1, 3]
assert apply("*", "ab", 3) == "ababab"
assert apply("*", "ab", -1) is None
assert apply("*", {"k": {"a": 1, "b": 2}}, {"k": {"a": 0, "c": 3}}) == {
    "k": {"a": 0, "b": 2, "c": 3}
}
assert apply("/", "x,y,z", ",") == ["x", "y", "z"]
for left, right in ((-7, 3), (7, -3), (25, 7)):
    assert apply("%", left, right) == math.fmod(left, right)
=== END AC operators-type-semantics ===

=== AC operators-order-equality ===
Intent: One total order places the types and containers as jq sorts them, and equality is structural.

import functools
import json
import sys

sys.path.insert(0, ".")
from jqi.jsonio import dumps, parse_stream
from jqi.ops import compare, equal

ordered = [None, False, True, 1, 2.5, "a", "ab", [1], [1, 0], [2], {"a": 2}, {"a": 1, "b": 0}, {"b": 0}]
values = next(iter(parse_stream(json.dumps(list(reversed(ordered))))))
result = sorted(values, key=functools.cmp_to_key(compare))
observed = [json.loads(dumps(v)) for v in result]
print(observed)
assert observed == ordered


def pair(left, right):
    a, b = next(iter(parse_stream(json.dumps([left, right]))))
    return equal(a, b)


assert pair(1, 1.0) is True
assert pair(True, 1) is False
assert pair({"a": 1, "b": [2]}, {"b": [2], "a": 1}) is True
assert pair([1, 2], [2, 1]) is False
=== END AC operators-order-equality ===

=== AC operators-runtime-errors ===
Intent: Invalid operand types, zero divisors and oversized repetition exit with the runtime status.

import json
import subprocess

cases = [
    ("1 / .", 0),
    ("1 % .", 0),
    (". + 1", "text"),
    ("-.", "text"),
    (". * 1000000000", "abc"),
]
for program, value in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stderr)
    assert result.returncode == 5
    assert result.stdout == ""
=== END AC operators-runtime-errors ===

=== AC operators-conformance-slice ===
Intent: Corpus operator cases that need no later feature pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = (
    r'^(-1|1\+1|2-1|2-\(-1\)|\.\+4|\.\+null|null\+\.|\.a\+\.b|25 % 7|49732 % 472|1 / 1e-17|\. \* 1000000000|\[\.\[\] % 7\]|\[\.\[\] \| not\])$'
    r'|^1e\+0\+|^1e-19 \+|^\.e0, \.E1|^\[1,2,3\] \+ \[\.\]|^\{"a":1\} \+|^"asdf" \+|^"\\u0000\\u0020|^42 - \.|^\[1,2,3,4,1\] - '
    r'|^\[10 \* 20|^1 \+ 2 \* 2|^\[16 / 4|^\(\[1,2\] \+ \[4,5\]\)|^\[10 >=? 0|^\[ 10 == 10|^\["hello" == |^\[\[1,2,3\] == '
    r'|^\[\{"foo":(42\} ==|\[1,2)|^\.\[\] \| \[\.\[0\] and|^\[\.\[\] \| \[\.foo\[\] // \.bar\]\]|^\{x: 1 \+ 2, y:'
    r'|^"inter\\\(|^\{"a",b,|^\[\.\[\] \* (3|"abc")\]|^\. \* 100000 |^\[\.\[\] / ", ?"\]|^\{"k": \{"a": 1|^\{"a": \{"b": 1\}, "c"'
)

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": f"{os.getcwd()}/jq"},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC operators-conformance-slice ===

## User Acceptance

- None.

## Guardrails

- There is exactly one total order and one structural equality in the interpreter.
- Python's `True == 1` must not leak into jq equality or ordering.
- Do not modify any file under `sources/`.
