---
drydock_blueprint_id: 24e8846b-51da-44eb-a832-2faa89522c31
drydock_core_id: 24e8846b-51da-44eb-a832-2faa89522c31
---
# FEATURE: Math Nary

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide the two and three input C math functions. |
| Depends On  | FEATURE-MathUnary.md, FEATURE-ObjectBuiltins.md |
| Provides    | — |
| Phase       | 2 |

## Purpose

Define each two-input and three-input math function in the manual. They ignore the input and return doubles.

- Two arguments: `atan2 copysign drem fdim fmax fmin fmod frexp hypot jn ldexp modf nextafter nexttoward pow remainder scalb scalbln yn`
- Three arguments: `fma`

## Arguments and Order

Each argument is a filter run against the input, and every combination of outputs is applied. As with binary operators, the last argument is the outermost loop. For example, `pow(2,3; 1,2)` yields 2, 3, 4, 9. A non-number argument raises a catchable run-time error.

## Behavior

Domain and overflow conditions give NaN or signed infinity as in C, never a Python exception.

| Function | Behavior |
|---|---|
| `pow` | C `pow`: a negative base with a non-integer exponent gives NaN, zero to a negative power gives infinity, overflow gives signed infinity |
| `fmod` | remainder with the sign of the dividend; a zero divisor or infinite dividend gives NaN |
| `remainder`, `drem` | IEEE remainder; a zero divisor or infinite dividend gives NaN |
| `fdim` | `a - b` when positive, otherwise 0; NaN propagates |
| `fmax`, `fmin` | a single NaN argument is ignored |
| `ldexp`, `scalbln` | `a` times 2 to the integer part of `b` |
| `scalb` | `a` times 2 to the power `b` |
| `nextafter`, `nexttoward` | the next double from `a` toward `b` |
| `frexp` | `[mantissa, exponent]` of the first argument |
| `modf` | `[fractional part, integral part]` of the first argument |
| `fma` | `a * b + c` rounded once; compute exactly (for example with `fractions`) for finite values |
| `jn`, `yn` | unavailable; raise a run-time error when called |

## Programmatic Acceptance

=== AC math-nary-corpus ===
Intent: The pow corpus cases pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"pow\("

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
=== END AC math-nary-corpus ===

=== AC math-nary-semantics ===
Intent: Two and three input functions ignore the input, form products with the last argument outermost, and follow C results.

import json
import math
import subprocess
import sys

def run(program):
    result = subprocess.run(["./jq", "-c", program], input="null\n",
                            capture_output=True, text=True, timeout=30)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]

got = run("[pow(2,3; 1,2)]")
assert got == [[2, 3, 4, 9]], got
got = run("[fma(2,3; 4; 0,1)]")
assert got == [[8, 12, 9, 13]], got
got = run("[copysign(3; -1), hypot(3; 4), fmod(7; 3), remainder(7; 3), drem(7; 3)]")
assert got == [[-3, 5, 1, 1, 1]], got
got = run("[fdim(5; 3), fdim(3; 5), fmax(2; 9), fmin(2; 9)]")
assert got == [[2, 0, 9, 2]], got
got = run("[ldexp(3; 4), scalb(3; 4), scalbln(3; 4)]")
assert got == [[48, 48, 48]], got
assert math.isclose(run("atan2(1; 1)")[0], math.atan2(1, 1))
step = math.nextafter(1.0, 2.0)
assert run("[nextafter(1; 2), nexttoward(1; 2)]") == [[step, step]]
=== END AC math-nary-semantics ===

=== AC math-nary-errors ===
Intent: Non-number arguments and unavailable functions raise catchable errors, while domain errors give NaN.

import json
import subprocess
import sys

def run(program):
    result = subprocess.run(["./jq", "-c", program], input="null\n",
                            capture_output=True, text=True, timeout=30)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]

marker = "caught"
got = run('[(try pow("a"; 1) catch "caught"), (try jn(0; 1) catch "caught"), (try yn(0; 1) catch "caught")]')
assert got == [[marker, marker, marker]], got
assert run("[pow(-8; 0.5), fmod(1; 0)]") == [[None, None]]
=== END AC math-nary-errors ===

## User Acceptance

- None.

## Guardrails

- Use only the standard library; do not require `math.fma`, which Python 3.11 does not provide.
- The input value never affects the result.
- A domain or range condition never produces a traceback.
