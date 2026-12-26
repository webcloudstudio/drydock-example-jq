---
drydock_blueprint_id: 086ec8c8-5127-4770-a9e3-c37381cd2f82
drydock_core_id: 086ec8c8-5127-4770-a9e3-c37381cd2f82
---
# FEATURE: Limiting

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Implement label/break and the builtins that stop consuming a generator early. |

## Purpose

Provide `jqlang.limiting`: `label $name | body`, `break $name`, and `limit`, `skip`, `first`, `last`, `nth`, `isempty`, `any` and `all`.

## Trigger

Evaluation of a `label` or `break` node, or a call to one of the builtins above.

## Sequence

1. Entering `label $name` creates a new activation identity, unique to that entry.
2. The label body is evaluated and its outputs pass through unchanged.
3. `break $name` resolves lexically to the activation visible where the `break` is written, including from inside a closure or a function defined within the label.
4. The break unwinds to exactly that activation. The label produces no further output, and no generator inside it is pulled again.
5. Evaluation continues with whatever follows the label.

## Builtin Definitions

Define these in the jq prelude exactly as `sources/builtin.jq` does, so a satisfied consumer never pulls another value:

| Builtin | Behavior |
|---|---|
| `limit($n; expr)` | First `$n` outputs. `0` yields nothing. Negative raises `limit doesn't support negative count` |
| `skip($n; expr)` | Outputs after the first `$n`. Negative raises `skip doesn't support negative count` |
| `first(g)` | First output of `g`, or nothing |
| `isempty(g)` | `true` when `g` has no output |
| `nth($n; g)` | Output number `$n` from zero. Negative raises `nth doesn't support negative indices` |
| `first`, `last`, `nth($n)` | `.[0]`, `.[-1]`, `.[$n]` |
| `any`, `any(c)`, `any(g; c)` | Stop at the first truthy result |
| `all`, `all(c)`, `all(g; c)` | Stop at the first falsy result |

`last(g)` yields the final output of `g` and nothing when `g` is empty, as the manual states.

## Rules

- A break is control flow, not an error value. `try`, `catch` and `?` inside the label let it pass through.
- Recursive or repeated entry to the same label never confuses activations.
- A multi-output count argument runs the builtin once per count value.

## Reads

- The input value and the lexical scope.

## Writes

- None.

## Programmatic Acceptance

=== AC limiting-corpus ===
Intent: The limiting builtins and label/break produce the outputs stated in the Builtin Definitions table.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import subprocess
import sys

# Names the programs for the plan-time listing probe; the assertions below exercise them directly.
SELECT = r"^\[\(label \$here|^\[label \$out \| foreach|^\[limit\([013];|^try (?:limit|skip)\(|^\[skip\(|^nth\(1;|^first\(1,error|^first\(\.\?|^isempty\((?:empty|1)|^(?:any|all)\((?:true|false|not)|^\[any,all\]$|^\. as \$dot\|(?:any|all)\("


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


cases = [
    ("[label $out | foreach (1, 2, 3) as $i (0; . + $i; if . > 2 then break $out else . end)]", None, [[1]]),
    ("[limit(0; 1, 2)]", None, [[]]),
    ("[limit(2; 1, 2, 3)]", None, [[1, 2]]),
    ("[skip(1; 1, 2, 3)]", None, [[2, 3]]),
    ("try limit(-1; 1) catch .", None, ["limit doesn't support negative count"]),
    ("try skip(-1; 1) catch .", None, ["skip doesn't support negative count"]),
    ("try nth(-1; 1) catch .", None, ["nth doesn't support negative indices"]),
    ('[first(1, error("x"))]', None, [[1]]),
    ("[isempty(empty), isempty(1)]", None, [[True, False]]),
    ('[any(true, error("x"); .)]', None, [[True]]),
    ('[all(false, error("x"); .)]', None, [[False]]),
    ("[nth(1; 1, 2, 3)]", None, [[2]]),
    ("[last(1, 2, 3)]", None, [[3]]),
    ("[last(empty)]", None, [[]]),
]
for program, value, expected in cases:
    code, values = run(program, value)
    assert code == 0, (program, code)
    assert values == expected, (program, values)
=== END AC limiting-corpus ===

=== AC limiting-unwind ===
Intent: Break unwinds to exactly its own activation, and satisfied consumers stop pulling their source.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


cases = [
    ("[label $a | (label $b | 1, break $b, 2), 3]", None, [[1, 3]]),
    ("[(label $a | (label $b | 1, break $a, 2), 3), 4]", None, [[1, 4]]),
    ("def f($n): label $out | if $n == 0 then break $out else (f($n - 1), $n) end; [f(3)]", None, [[1, 2, 3]]),
    ("def g(x): label $l | x, 2; [label $out | g(1, break $out), 3]", None, [[1]]),
    ("[label $out | try (1, break $out) catch 2, 3]", None, [[1]]),
    ("[limit(3; def f: ., (. + 1 | f); f)]", 0, [[0, 1, 2]]),
    ('[limit(2; 1, 2, error("x"))]', None, [[1, 2]]),
    ("[last(.[])]", [1, 2, 3], [[3]]),
    ("[first(empty), last(empty), nth(5; empty)]", None, [[]]),
    ("[first, last, nth(1)]", [4, 5, 6], [[4, 6, 5]]),
]
for program, value, expected in cases:
    code, values = run(program, value)
    assert code == 0, (program, code)
    assert values == expected, (program, values)

code, values = run("nth(-1; 1)", None)
assert code == 5, code
assert values == [], values
=== END AC limiting-unwind ===

## User Acceptance

- None.

## Guardrails

- A satisfied consumer never pulls another value from its source.
- Preserve generator ordering, multiplicity and partial output before an error.
- Do not modify any file under `sources/`.
