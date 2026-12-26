---
drydock_blueprint_id: 555b6ffa-28e6-4246-baed-b71090bd8f94
drydock_core_id: 555b6ffa-28e6-4246-baed-b71090bd8f94
---
# FEATURE: Math Unary

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide the one-input C math functions with C domain and overflow semantics. |
| Depends On  | FEATURE-IterationBuiltins.md, FEATURE-ArrayBuiltins.md |
| Provides    | — |
| Phase       | 2 |

## Purpose

Define each one-input math function in the manual as a zero-argument filter on a number, returning a double.

`acos acosh asin asinh atan atanh cbrt ceil cos cosh erf erfc exp exp10 exp2 expm1 fabs floor gamma j0 j1 lgamma log log10 log1p log2 logb nearbyint rint round significand sin sinh sqrt tan tanh tgamma trunc y0 y1`

## Behavior

- `gamma` is the C `gamma`, which equals `lgamma`. `tgamma` is the true gamma function.
- `round` rounds halves away from zero. `rint` and `nearbyint` round halves to even.
- `logb(x)` is the unbiased binary exponent of `x`, and `logb(0)` is negative infinity.
- `significand(x)` is `x` scaled into the range [1, 2) in magnitude. Zero stays zero.
- `j0`, `j1`, `y0`, and `y1` are not in the standard library. They are defined, so programs compile, and raise a run-time error when called.

## Domain and Overflow

No Python exception reaches the user. Follow C library results:

| Case | Result |
|---|---|
| Domain error, such as `sqrt(-1)`, `log(-1)`, `acos(2)`, or `sin` of infinity | NaN |
| Pole, such as `log(0)` or `log1p(-1)` | negative infinity |
| `atanh(1)` and `atanh(-1)` | positive and negative infinity |
| Overflow, such as `exp(1000)` | infinity with the correct sign |
| `tgamma` of a signed zero | infinity with that sign |
| `tgamma` of a negative integer | NaN |
| `lgamma` of a non-positive integer | positive infinity |
| NaN or infinite input to `floor`, `ceil`, `round`, `trunc`, `rint`, `nearbyint` | the input |

A non-number input raises a catchable run-time error.

## Programmatic Acceptance

=== AC math-unary-corpus ===
Intent: The floor, sqrt, atan, cos, and sin corpus cases pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"floor|sqrt|^atan |\|(cos|sin)"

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
=== END AC math-unary-corpus ===

=== AC math-unary-semantics ===
Intent: Rounding modes, exponent functions, and gamma variants follow C semantics.

import json
import math
import subprocess
import sys

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value) + "\n",
                            capture_output=True, text=True, timeout=30)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]

got = run("[floor, ceil, round, trunc, rint, nearbyint, fabs]", -2.5)
assert got == [[-3, -2, -3, -2, -2, -2, 2.5]], got
assert run("[exp2, exp10]", 2) == [[4, 100]]
assert run("cbrt", 27) == [3]
assert run("logb", 8) == [3]
assert run("significand", 12) == [1.5]
pair = run("[gamma, tgamma]", 5)[0]
assert math.isclose(pair[0], math.lgamma(5)), pair
assert math.isclose(pair[1], math.gamma(5)), pair
=== END AC math-unary-semantics ===

=== AC math-unary-domain-errors ===
Intent: Domain errors and overflow give NaN or infinity, while non-numbers and unavailable functions raise.

import json
import subprocess
import sys

def run(program, value, status=0):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value) + "\n",
                            capture_output=True, text=True, timeout=30)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == status, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]

largest = sys.float_info.max
assert run("sqrt", -1) == [None]
assert run("log", -1) == [None]
assert run("log", 0) == [-largest]
assert run("exp", 1000) == [largest]
marker = "caught"
assert run('try sqrt catch "caught"', "a") == [marker]
assert run('[(try j0 catch "caught"), (try y1 catch "caught")]', 1) == [[marker, marker]]
assert run("j1", 1, status=5) == []
=== END AC math-unary-domain-errors ===

## User Acceptance

- None.

## Guardrails

- Use only the standard library.
- A domain or range condition never raises a Python exception or a jq error.
- Unavailable functions stay defined; calling one is a run-time error, not a compile error.
