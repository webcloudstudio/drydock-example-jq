# FEATURE: Math

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | C math functions and special number predicates. |
| Depends On  | FEATURE-GeneratorControl.md |
| Provides    | math-builtins |
| Phase       | 2 |

## Purpose

Provide every function listed in the manual's "Math" section, plus the special number builtins.

## Behavior

### Functions

- One input (arity 0, applied to `.`): `acos acosh asin asinh atan atanh cbrt ceil cos cosh erf erfc exp exp10 exp2 expm1 fabs floor gamma j0 j1 lgamma log log10 log1p log2 logb nearbyint rint round significand sin sinh sqrt tan tanh tgamma trunc y0 y1`.
- Two inputs (arity 2, ignoring `.`): `atan2 copysign drem fdim fmax fmin fmod frexp hypot jn ldexp modf nextafter nexttoward pow remainder scalb scalbln yn`.
- Three inputs (arity 3, ignoring `.`): `fma`.
- Multi-output arguments form cartesian products.
- A non-number operand raises a runtime error (exit `5`).

### C semantics

- Results are doubles. Domain errors yield NaN, and poles and overflow yield a signed infinity, as C does. No Python math exception escapes. For example, `-1 | sqrt` is NaN, `0 | log` is negative infinity and `1000 | exp` is infinity.
- `floor`, `ceil`, `trunc`, `round`, `rint` and `nearbyint` pass NaN and infinities through. `round` rounds halves away from zero. `rint` and `nearbyint` round halves to even.
- `gamma` behaves as glibc's `gamma`, which equals `lgamma`. `tgamma` is the true gamma function.
- `drem` equals `remainder`. `scalb` and `scalbln` scale by a power of two, like `ldexp`.
- `fma` computes the product and sum with a single rounding, on any Python 3.11 or newer.
- `j0 j1 y0 y1 jn yn` have no standard-library support. They are defined, so programs compile, and raise a runtime error when called.

### Special numbers

- `nan` and `infinite` produce NaN and positive infinity.
- `isnan`, `isinfinite` and `isnormal` return `false` for non-numbers. `isnormal` is also `false` for zero, subnormals, NaN and infinities.
- `isfinite` is true for a number that is not infinite, so it is true for NaN, as in `sources/builtin.jq`. It does not depend on a builtin from a later story.
- Modulo with a NaN operand yields NaN. An infinite modulo operand is clamped to the 64-bit integer range before the remainder, as the corpus case over `infinite` shows. A divisor of `-1` yields `0`.

## Programmatic Acceptance

=== AC math-conformance ===
Intent: The corpus math, rounding, trigonometry and NaN or infinity cases pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(\[\.\[\]\|(floor|sqrt)\]|atan|\[\(3\.141592|map\(fabs\)|\[\(infinite|\[nan % 1|\[\. \* \(nan|\[range\(3\)\] \| \.\[(1:)?nan|\[range\(-52;)"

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC math-conformance ===

=== AC math-all-defined ===
Intent: Every function the manual lists compiles, and one without library support raises only when called.

import subprocess

ONE = (
    "acos acosh asin asinh atan atanh cbrt ceil cos cosh erf erfc exp exp10 exp2 "
    "expm1 fabs floor gamma j0 j1 lgamma log log10 log1p log2 logb nearbyint rint "
    "round significand sin sinh sqrt tan tanh tgamma trunc y0 y1 frexp modf"
).split()
TWO = (
    "atan2 copysign drem fdim fmax fmin fmod frexp hypot jn ldexp modf nextafter "
    "nexttoward pow remainder scalb scalbln yn"
).split()

calls = ONE + [name + "(1;1)" for name in TWO] + ["fma(1;1;1)"]
program = "if false then [" + ",".join(calls) + "] else . end"


def run(source):
    result = subprocess.run(
        ["./jq", "-c", source],
        input="1\n",
        capture_output=True,
        text=True,
        timeout=10,
    )
    print(result.stdout)
    print(result.stderr)
    return result.returncode


assert run(program) == 0
assert run("j0") == 5
=== END AC math-all-defined ===

=== AC math-c-semantics ===
Intent: Domain, pole and overflow cases give NaN or infinity, and predicates and multi-argument functions agree with C.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value) + "\n",
        capture_output=True,
        text=True,
        timeout=10,
    )
    print(result.stdout)
    print(result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


code, values = run(
    "[(-1 | sqrt | isnan), (0 | log | isinfinite), (1000 | exp | isinfinite), (pow(0; -1) | isinfinite)]",
    None,
)
assert code == 0, code
assert values == [[True, True, True, True]], values

code, values = run("[infinite, nan, 1 | isfinite]", None)
assert code == 0, code
assert values == [[False, True, True]], values

code, values = run("[infinite, nan, 0, 1 | isnormal]", None)
assert code == 0, code
assert values == [[False, False, False, True]], values

base, exponent, addend = 2, 10, 4
code, values = run("[pow(2; 10), fma(2; 10; 4)]", None)
assert code == 0, code
assert values == [[base**exponent, base * exponent + addend]], values

code, values = run("[.[] | round]", [-2.5, 2.5])
assert code == 0, code
assert values == [[-3, 3]], values
=== END AC math-c-semantics ===

## User Acceptance

- None.

## Guardrails

- Use only the Python standard library.
- No Python exception or traceback from a math function reaches the user.
