---
drydock_blueprint_id: b51e7684-2634-4bfa-84d2-00f4024e887f
drydock_core_id: b51e7684-2634-4bfa-84d2-00f4024e887f
---
# FEATURE: Comparisons

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Equality, total ordering, boolean operators, not, and the alternative operator. |
| Depends On  | FEATURE-Arithmetic.md |
| Provides    | comparison and boolean operators in jq -c |
| Phase       | 2 |

## Purpose

Provide `==`, `!=`, `<`, `<=`, `>`, `>=`, `and`, `or`, `not` and `//` as the manual states.

## Equality

- Values are equal when they are the same JSON value. Object key order is irrelevant.
- Booleans never equal numbers. In Python `True == 1`, so compare kinds first.
- `1` and `1.0` are equal. Numbers compare as doubles.
- NaN is not equal to itself.

## Total order

`null` < `false` < `true` < numbers < strings < arrays < objects.

- Strings order by codepoint.
- Arrays order lexically, and a proper prefix is smaller.
- Objects compare first by their sorted key arrays. If the key arrays are equal, values are compared key by key in sorted key order.
- NaN orders before other numbers.

Expose one shared three-way compare function and one shared equality function in the values layer. Ordering operators, later sorting builtins, and array difference use them. No second ordering exists.

## Generators

Comparison operators follow the binary operator order: the right operand is the outer loop.

## Boolean operators

`false` and `null` are false. Every other value is true.

- `a and b`: for each output of `a`, if it is false, yield `false` without evaluating `b`. Otherwise yield the truth of each output of `b`.
- `a or b`: for each output of `a`, if it is true, yield `true` without evaluating `b`. Otherwise yield the truth of each output of `b`.
- `not` is a zero-argument builtin that yields the negated truth of its input.

## Alternative

`a // b` yields every truthy output of `a` as it is produced. If `a` finishes without a truthy output, it yields all outputs of `b`. An error raised by `a` propagates and is not replaced by `b`.

## Depth limit

Comparing structures nested deeper than 10000 raises a catchable error: `Equality check too deep` for `==` and `!=`, and `Comparison too deep` for ordering.

## Programmatic Acceptance

=== AC comparisons-corpus-probe ===
Intent: The comparison corpus selector matches at least one staged case, proven in process without running any case.
Suite: scoped

import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r'^\[ ?10 (>|>=|==) |^\["hello" == |^\[\.\[\] \| not\]$|^\.\[\] \| \[\.\[0\] and'

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
selected = [case for case in cases if re.search(SELECT, case.program)]
print(f"{len(selected)} of {len(cases)} cases selected")
assert len(selected) > 0, f"selector matched no case: {SELECT}"
=== END AC comparisons-corpus-probe ===

=== AC comparisons-order-and-logic ===
Intent: Values follow jq's total order, booleans differ from numbers, and logic and alternative keep generator order.
Suite: scoped

import json
import subprocess

ascending = [
    [None, False],
    [False, True],
    [True, 0],
    [5, "a"],
    ["B", "a"],
    ["z", []],
    [[1, 2], [1, 3]],
    [[1], [1, 0]],
    [[9], {}],
    [{"a": 2}, {"b": 1}],
    [{"a": 1}, {"a": 2}],
]
cases = [
    ("[.[] | .[0] < .[1]]", ascending, [True] * len(ascending)),
    ("[.[] | .[0] >= .[1]]", ascending, [False] * len(ascending)),
    ("[1 == true, 0 == false, 1 == 1.0, {a:1,b:2} == {b:2,a:1}]", None, [False, False, True, True]),
    ("[(1,2) < (2,1)]", None, [True, False, False, False]),
    ("[(true,true) and (true,false)]", None, [True, False, True, False]),
    ("[(true,false) or false]", None, [True, False]),
    ("[false and error, true or error]", None, [False, True]),
    ("[(false,null,1) // 42]", None, [1]),
    ("[(false,null) // (2,3)]", None, [2, 3]),
    ("[empty // 42]", None, [42]),
    ("[(false,null,1) | . // 42]", None, [42, 42, 1]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == [expected], program
=== END AC comparisons-order-and-logic ===

=== AC comparisons-depth ===
Intent: Deep structures compare within the limit, and equality and ordering beyond it raise run-time errors.
Suite: scoped

import json
import subprocess

levels = 9998
deep = "[" * levels + "]" * levels
payload = "[" + deep + "," + deep + "]"

within = subprocess.run(
    ["./jq", "-c", ".[0] == .[1], .[0] < .[1]"], input=payload, capture_output=True, text=True
)
print(within.returncode, within.stdout, within.stderr[:500])
assert within.returncode == 0
assert [json.loads(line) for line in within.stdout.splitlines()] == [True, False]

for operator in ("==", "<"):
    program = f"[[[[.[0]]]]] {operator} [[[[.[1]]]]]"
    over = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True)
    print(program, over.returncode, over.stderr[:500])
    assert over.returncode == 5, program
    assert over.stdout == "", program
=== END AC comparisons-depth ===

## User Acceptance

- None.

## Guardrails

- Do not rely on Python's native `==` or ordering across jq kinds.
- Keep `and` and `or` short-circuiting for each left output.
- Do not modify anything under `sources/`.
