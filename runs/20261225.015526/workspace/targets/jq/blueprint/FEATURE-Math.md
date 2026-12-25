---
drydock_blueprint_id: ec605570-94f9-45f2-a5a7-7450f4381a27
drydock_core_id: ec605570-94f9-45f2-a5a7-7450f4381a27
---
# FEATURE: Math

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | jq math functions, special-number values and numeric predicates. |
| Depends On  | FEATURE-Conversions.md, FEATURE-Sequences.md |
| Provides    | jq-math-builtins |
| Phase       | 1 |

## Purpose

Provide the math functions of the manual's Math section and the special-number builtins. All arithmetic uses IEEE754 doubles.

## Behavior

Register the builtins through `jqi.builtins.register`. Builtins that `sources/builtin.jq` defines in jq go in the `jqi.prelude` source.

### One-input functions

Each takes its number from `.`: `acos acosh asin asinh atan atanh cbrt ceil cos cosh erf erfc exp exp10 exp2 expm1 fabs floor gamma j0 j1 lgamma log log10 log1p log2 logb nearbyint rint round significand sin sinh sqrt tan tanh tgamma trunc y0 y1`.

- `round` rounds halves away from zero. `rint` and `nearbyint` round halves to even.
- `gamma` is the C library `gamma`, which equals `lgamma`. `tgamma` is the true gamma function.
- `frexp` and `modf` take no argument and return `[mantissa, exponent]` and `[fraction, integral]`.
- A non-number input raises a runtime error.

### Two- and three-input functions

These ignore `.` and take their operands as arguments: `atan2 copysign drem fdim fmax fmin fmod hypot jn ldexp nextafter nexttoward pow remainder scalb scalbln yn`, and `fma`. Multi-output arguments produce every combination, in jq's argument order. `fma(a;b;c)` rounds once, computed exactly for finite operands.

### Unavailable functions

`j0`, `j1`, `jn`, `y0`, `y1` and `yn` exist with these arities and raise a catchable runtime error when called.

### Domain and range errors

A math builtin never lets `ValueError`, `OverflowError` or `ZeroDivisionError` escape. Results follow C: a domain error yields NaN, a pole or overflow yields a signed infinity, and NaN propagates.

### Special numbers and selectors

- `nan`, `infinite`, `isnan`, `isinfinite`.
- `isnormal` is true only for a finite, nonzero, non-subnormal number.
- `isfinite`, `abs`, `numbers`, `normals` and `finites` follow the definitions in `sources/builtin.jq`. `abs` therefore returns a string input unchanged and keeps the literal spelling of a number that is not negative.

## Tests

The project test suite covers every listed function name, including domain, overflow and non-number inputs.

## Programmatic Acceptance

=== AC math-corpus ===
Intent: The corpus cases for floor, sqrt, trigonometry, powers, logarithms, abs and special numbers pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\[\.\[\]\|(floor|sqrt)\]$|^atan |^\[\(3\.141592 / 2\)|^\[\(infinite, -infinite\) % |^\[nan % 1|^abs$|^map\(abs\)$|^map\(fabs\)$|^\[range\(-52;52;1\)\]|^\[range\(-99/2;99/2;1\)\]|^fromjson \| isnan$|^has\(nan\)$"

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
=== END AC math-corpus ===

=== AC math-arities ===
Intent: Multi-argument functions take their operands from arguments, and the two rounding rules differ on halves.

import json
import subprocess
import sys

program = "[pow(2;3), atan2(0;1), fmin(2;3), fmax(2;3), hypot(3;4), fma(2;3;4), copysign(2;-1), fmod(7;4), remainder(7;4), ldexp(1;3)], [-2.5, 2.5 | round], [-2.5, 2.5 | rint]"
result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
rows = [json.loads(line) for line in result.stdout.split("\n") if line]
assert rows == [[8, 0, 2, 3, 5, 10, -2, 3, -1, 8], [-3, 3], [-2, 2]], rows
=== END AC math-arities ===

=== AC math-domain-and-selectors ===
Intent: Domain and overflow errors give NaN or infinity without failing, and the numeric selectors keep the right values.

import json
import subprocess
import sys

program = '[(-1|sqrt|isnan), (-1|log|isnan), (2|acos|isnan), (0|log|isinfinite), (1000|exp|isinfinite), (pow(10;1000)|isinfinite)], [0, 1, nan, infinite | normals], ([1, nan, infinite, "a" | finites] | length), ["a", 1, null | numbers]'
result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
rows = [json.loads(line) for line in result.stdout.split("\n") if line]
assert rows == [[True] * 6, [1], 2, [1]], rows
=== END AC math-domain-and-selectors ===

=== AC math-unavailable ===
Intent: A function the standard library cannot supply raises a runtime error that try can catch.

import json
import subprocess
import sys

marker = "caught"
caught = subprocess.run(
    ["./jq", "-c", f'try j0 catch "{marker}"'], input="1", capture_output=True, text=True
)
print(caught.stdout)
print(caught.stderr, file=sys.stderr)
assert caught.returncode == 0
assert json.loads(caught.stdout) == marker

raised = subprocess.run(["./jq", "-c", "y0"], input="1", capture_output=True, text=True)
print(raised.stderr, file=sys.stderr)
assert raised.returncode == 5
=== END AC math-unavailable ===

## User Acceptance

- None.

## Guardrails

- Use only the Python standard library.
- No Python exception or traceback escapes a math builtin.
