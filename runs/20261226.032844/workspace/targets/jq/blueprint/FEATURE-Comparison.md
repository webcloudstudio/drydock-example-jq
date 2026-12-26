---
drydock_blueprint_id: f2b431a6-764d-405a-a9ff-1e5f682d9165
drydock_core_id: f2b431a6-764d-405a-a9ff-1e5f682d9165
---
# FEATURE: Comparison

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Equality, total ordering and boolean logic with jq truthiness. |
| Depends On  | FEATURE-Arithmetic.md |
| Provides    | jqlang.ordering |
| Phase       | 1 |

## Purpose

Implement `== != < <= > >=`, `and`, `or` and `not` (story GEN-004). One comparison function and one equality function are published for sorting, grouping, search and containment to reuse.

## Total Order

Values order by kind first:

`null` < `false` < `true` < numbers < strings < arrays < objects

| Kind | Order within the kind |
|---|---|
| numbers | numeric value; `1` equals `1.0` |
| strings | Unicode codepoint order |
| arrays | element by element; a proper prefix is smaller |
| objects | first the sorted key arrays compared as arrays; if equal, the values compared in sorted key order |

A boolean never equals a number. Object equality ignores key order. NaN is not equal to anything, including itself, and orders before every number.

`==` and `!=` are exact negations of each other.

## Depth Limits

- Equality of structures nested more than 10000 levels raises `Equality check too deep`.
- Ordering of such structures raises `Comparison too deep`.

Both are catchable jq errors. Traversal does not depend on the default Python recursion limit. The corpus cases for these limits run with FEATURE-Robustness.md.

## Evaluation Order

- **Comparison operators:** as for arithmetic, the right operand is the outer loop and the left is the inner loop.
- **`and`:** the left operand is the outer loop. For each left output that is `false` or `null`, yield `false` without evaluating the right operand. Otherwise yield the truth of each right output.
- **`or`:** for each left output that is truthy, yield `true` without evaluating the right operand. Otherwise yield the truth of each right output.
- **`not`:** yields the boolean negation of its input's truthiness.

Only `false` and `null` are falsy. `0`, `""`, `[]` and `{}` are truthy.

## Programmatic Acceptance

=== AC gen-004-corpus ===
Intent: The interpreter evaluates the comparison, equality and boolean logic programs of this story.
Suite: scoped

import json
import subprocess

cases = [
    ("[10 >= 0]", "null", [[True]]),
    ("[10 == 10]", "null", [[True]]),
    ('["hello" == "hello"]', "null", [[True]]),
    ("[[1,2,3] == [1,2,3]]", "null", [[True]]),
    ('[{"foo":42} == {"foo":42}]', "null", [[True]]),
    ("[.[] | not]", "[false,null,1]", [[True, True, False]]),
]
for program, data, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=data, capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC gen-004-corpus ===

=== AC gen-004-total-order ===
Intent: Values order across and within kinds, and booleans never equal numbers.

import json
import subprocess

cases = [
    ("[null < false, false < true, true < 0, 0 < \"\", \"\" < [], [] < {}]", [True] * 6),
    ('["Z" < "a", [1] < [1,0], {"a":2} < {"b":1}, {"a":1,"b":1} > {"a":2}, {"a":1} < {"a":2}]', [True] * 5),
    ('[true == 1, false == 0, null == false, 1 == 1.0, {"a":1,"b":2} == {"b":2,"a":1}]', [False, False, False, True, True]),
]
for program, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True, timeout=10)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert json.loads(result.stdout) == expected, program
=== END AC gen-004-total-order ===

=== AC gen-004-logic-order ===
Intent: Boolean operators short-circuit, and multi-output operands produce results in jq order.

import json
import subprocess

cases = [
    ("[(true,true) and (true,false)]", [True, False, True, False]),
    ("[(true,false) and (true,false)]", [True, False, False]),
    ("[(true,false) or false]", [True, False]),
    ("[false and (1/0), true or (1/0)]", [False, True]),
    ("[(1,2) < (2,0)]", [True, False, False, False]),
]
for program, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True, timeout=10)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert json.loads(result.stdout) == expected, program
=== END AC gen-004-logic-order ===

## User Acceptance

- None.

## Guardrails

- Do not use Python `==` or `<` directly on jq values where it would equate booleans with numbers.
- Keep exactly one ordering implementation; later features reuse it.
