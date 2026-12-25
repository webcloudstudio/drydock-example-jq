---
drydock_blueprint_id: 83699e86-4db7-44be-95ed-d897fd5e07ec
drydock_core_id: 83699e86-4db7-44be-95ed-d897fd5e07ec
---
# FEATURE: Comparison and Logic

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | jq's total order, equality, comparison, boolean and alternative operators. |
| Depends On  | FEATURE-Arithmetic.md |
| Provides    | jqi.ops.compare |
| Phase       | 1 |

## Purpose

Evaluate `==`, `!=`, `<`, `>`, `<=`, `>=`, `and`, `or`, `not` and `//` in module `jqi.ops.compare`. The same module publishes the ordering, equality and truthiness functions that later stories reuse.

## Total Order and Equality

The order is `null` < `false` < `true` < numbers < strings < arrays < objects.

- Numbers compare as doubles. NaN orders below every other number and is never equal to any value, including itself.
- Strings compare by codepoint.
- Arrays compare element by element; a proper prefix orders first.
- Objects compare first by their sorted key arrays, then by value, key by key in sorted key order.
- Equality is structural and ignores object key order. A boolean never equals a number, at any depth.

## Operators

- Comparison operators return booleans. Like arithmetic, the right operand generator is the outer loop.
- `and` and `or` treat `false` and `null` as false and every other value as true, and return only booleans. The left operand is the outer loop. The right operand is evaluated only when the left output does not decide the result.
- `not` is a zero-argument builtin that returns the boolean negation of its input's truthiness.
- `a // b` yields every output of `a` that is neither `false` nor `null`, as each is produced. Only when there were none does it yield all outputs of `b`. An error raised by `a` propagates.

## Large Numbers

This story also runs the large-number corpus cases of FEATURE-NumbersAndOutput.md, which need arithmetic and comparison. An unmodified literal is written in its source spelling; a compared or computed value is the double.

## Deferred Coverage

Corpus cases that need variables, functions, `if`, assignment or other builtins run in the stories that add them. The nesting-depth limits for equality and ordering belong to FEATURE-DepthLimits.md.

## Programmatic Acceptance

=== AC core-005-corpus ===
Intent: The corpus comparison, boolean, alternative and large-number cases produce the specified streams.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = (
    r"^(?:"
    r"\[\.\[\] \| not\]"
    r"|\.\[\] \| \[\.\[0\] and \.\[1\], \.\[0\] or \.\[1\]\]"
    r"|\[10 > 0, 10 > 10, 10 > 20, 10 < 0, 10 < 10, 10 < 20\]"
    r"|\[10 >= 0, 10 >= 10, 10 >= 20, 10 <= 0, 10 <= 10, 10 <= 20\]"
    r"|\[ 10 == 10, 10 != 10, 10 != 11, 10 == 11\]"
    r'|\["hello" == "hello", "hello" != "hello", "hello" == "world", "hello" != "world" \]'
    r"|\[\[1,2,3\] == \[1,2,3\], .*"
    r'|\[\{"foo":42\} == .*'
    r'|\[\{"foo":\[1,2,\{"bar":18\},"world"\]\} == .*'
    r"|\{x: 1 \+ 2, y: false or true, z: null // 3\}"
    r"|\[\.\[\] \| \[\.foo\[\] // \.bar\]\]"
    r"|9E999999999, .*|5E500000000 > .*|\(1e999999999, 10e999999999\) > .*"
    r"|1e-19 \+ 1e-20 - 5e-21|1 / 1e-17|\. - 10|\.\[0\] - 10|\.x - 10"
    r")$"
)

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
=== END AC core-005-corpus ===

=== AC core-005-order-and-streams ===
Intent: Mixed types follow the total order, booleans differ from numbers, and `//`, `and` and `or` yield the right streams.

import json
import subprocess


def run(program, value=None):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


ranked = [None, False, True, 0, "a", [], {}]
for index in range(len(ranked) - 1):
    observed = run(".[0] < .[1]", [ranked[index], ranked[index + 1]])
    assert observed == [True], (index, observed)

assert run(".[0] < .[1]", [{"a": 1}, {"b": 0}]) == [True]
assert run(".[0] > .[1]", [{"a": 2}, {"a": 1}]) == [True]
assert run(".[0] == .[1]", [[True], [1]]) == [False]
assert run("(false, null, 1) // 42") == [1]
assert run("(false, null, 1) | . // 42") == [42, 42, 1]
assert run("empty // 42") == [42]
assert run("(true, true) and (true, false)") == [True, False, True, False]
assert run("(true, false) or false") == [True, False]
assert run("false and (1 / 0)") == [False]
assert run("true or (1 / 0)") == [True]
=== END AC core-005-order-and-streams ===

## User Acceptance

- None.

## Guardrails

- Do not use Python `==` where it would equate a boolean with a number.
- Preserve output order and multiplicity; `//` must not buffer the whole left stream before yielding.
- Do not modify any file under `sources/`.
