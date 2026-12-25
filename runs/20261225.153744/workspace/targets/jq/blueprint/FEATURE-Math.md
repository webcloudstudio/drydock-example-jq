---
drydock_blueprint_id: f66cbf55-61b4-44da-b41c-8f7a47e2cfaa
drydock_core_id: f66cbf55-61b4-44da-b41c-8f7a47e2cfaa
---
# FEATURE: Math and Numeric Behavior

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Math functions, number predicates and IEEE double behavior. |
| Depends On  | FEATURE-CollectionBuiltins.md, FEATURE-Conversion.md |
| Provides    | jq math builtins |
| Phase       | 1 |

## Purpose

Add `infinite`, `nan`, `isinfinite`, `isnan`, `isnormal`, `isfinite`, the `normals` and `finites` selectors, and the math functions named in the manual. Verify that numbers behave as IEEE 754 doubles, with `have_decnum` false.

## Predicates

- `isinfinite` and `isnan` are `false` for non-numbers.
- `isnormal` is `true` only for a finite, non-zero, non-subnormal number.
- `isfinite` is `type == "number" and (isinfinite | not)`, as in `sources/builtin.jq`.

## Math functions

| Arity | Functions |
|---|---|
| Zero arguments, operating on `.` | `acos acosh asin asinh atan atanh cbrt ceil cos cosh erf erfc exp exp10 exp2 expm1 fabs floor gamma j0 j1 lgamma log log10 log1p log2 logb nearbyint rint round significand sin sinh sqrt tan tanh tgamma trunc y0 y1 frexp modf` |
| Two arguments, ignoring `.` | `atan2 copysign drem fdim fmax fmin fmod frexp hypot jn ldexp modf nextafter nexttoward pow remainder scalb scalbln yn` |
| Three arguments, ignoring `.` | `fma` |

- A non-number operand raises a catchable error such as `string ("a") number required`.
- Results follow C, never a Python exception:
  - A domain error yields NaN.
  - A pole or overflow yields a signed infinity.
  - NaN and infinity pass through `floor`, `ceil`, `round`, `trunc` and `rint`.
- `round` rounds halves away from zero. `rint` and `nearbyint` round halves to even.
- `gamma` is the log-gamma function, as in the C library. `tgamma` is the true gamma function.
- `fmin` and `fmax` ignore a NaN operand.
- `fma` uses `math.fma` when present, and otherwise computes with exact rational arithmetic and rounds once.
- `frexp/0` yields `[mantissa, exponent]`. `modf/0` yields `[fraction, integral]`.
- `j0 j1 y0 y1 jn yn`, `frexp/2` and `modf/2` are defined and raise a catchable error saying the function is not available.
- Generator arguments yield cartesian products in jq's argument order.

## Numeric behavior

- Arithmetic and comparison use doubles. An unmodified input or program literal keeps its literal text on output, as `FEATURE-JsonValues.md` provides.
- `tostring` and `tojson` use the double value. A literal beyond double range gives the signed maximum-double text.
- Computed NaN is written as `null`. Computed infinity is written as the signed maximum double.
- Integer-valued doubles within exact range print without `.0`.
- A NaN index behaves as the corpus states:
  - `.[nan]` yields `null`.
  - A NaN slice bound is treated as omitted.
  - `has(nan)` is `false`.
  - `del(.[nan])` changes nothing.
  - Assigning at a NaN index raises `Cannot set array element at NaN index`.

## Programmatic Acceptance

=== AC math-functions-corpus ===
Intent: The corpus cases using floor, sqrt, trigonometry and powers of two pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"floor|sqrt|pow\("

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
=== END AC math-functions-corpus ===

=== AC nan-infinity-corpus ===
Intent: The corpus cases using nan and infinite pass, including NaN as an index and NaN read from JSON.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"infinite|nan"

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
=== END AC nan-infinity-corpus ===

=== AC number-behavior-corpus ===
Intent: The corpus cases for absolute value, double arithmetic, large literals and large-integer conversion pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^abs$|^map\(f?abs\)$|-\.\|abs|^\.(\[0\]|x)? - 10$|\$n\+0|1e-19|1 / 1e-17|E999999999|E500000000|e999999999"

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
=== END AC number-behavior-corpus ===

=== AC math-library-values ===
Intent: Math functions of each arity agree with the C library, and the rounding functions treat halves as C does.

import json
import math
import subprocess
import sys


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(payload), capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return json.loads(result.stdout)


def close(actual, expected):
    assert len(actual) == len(expected), (actual, expected)
    for got, want in zip(actual, expected):
        assert math.isclose(got, want, rel_tol=1e-12, abs_tol=1e-12), (actual, expected)


v = 0.5
names = ["acos", "asin", "atan", "cos", "sin", "tan", "cosh", "sinh", "tanh", "asinh", "atanh",
         "exp", "expm1", "exp2", "log", "log2", "log10", "log1p", "cbrt", "erf", "erfc", "lgamma"]
close(run("[" + ",".join(names) + "]", v), [getattr(math, name)(v) for name in names])
close(run("[acosh, tgamma, gamma, exp10]", 3), [math.acosh(3), math.gamma(3), math.lgamma(3), 10.0 ** 3])

close(run("[atan2(1;2), hypot(3;4), copysign(2;-1), fmin(1;2), fmax(1;2), fma(2;3;4), ldexp(3;2)]", None),
      [math.atan2(1, 2), math.hypot(3, 4), math.copysign(2, -1), 1, 2, 2 * 3 + 4, math.ldexp(3, 2)])

half = -2.5
close(run("[floor, ceil, round, trunc, rint, nearbyint]", half),
      [math.floor(half), math.ceil(half), -math.floor(abs(half) + 0.5), math.trunc(half), round(half), round(half)])
=== END AC math-library-values ===

=== AC predicates-and-domain-edges ===
Intent: Predicates and selectors classify special numbers, and domain or overflow cases give NaN or infinity instead of failing.

import json
import subprocess
import sys


def run(program):
    result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return json.loads(result.stdout)


assert run('[0, 1, infinite, nan, "a" | isnormal]') == [False, True, False, False, False]
assert run('[0, 1, infinite, nan, "a" | isfinite]') == [True, True, False, True, False]
assert run("[0, 1, infinite | normals]") == [1]
assert run("[0, 1, infinite | finites]") == [0, 1]
assert run("[(-1 | sqrt | isnan), (0 | log | isinfinite), (1000 | exp | isinfinite), (2 | acos | isnan)]") == [True] * 4
=== END AC predicates-and-domain-edges ===

=== AC unavailable-functions ===
Intent: Functions the standard library cannot provide are defined and raise a catchable error.

import json
import subprocess
import sys

for call in ["j0", "j1", "y0", "y1", "jn(0;1)", "yn(0;1)"]:
    uncaught = subprocess.run(["./jq", "-c", call], input="1", capture_output=True, text=True)
    print(uncaught.stdout)
    print(uncaught.stderr, file=sys.stderr)
    assert uncaught.returncode == 5, (call, uncaught.returncode)
    caught = subprocess.run(["./jq", "-c", f"try {call} catch 0"], input="1", capture_output=True, text=True)
    print(caught.stdout)
    print(caught.stderr, file=sys.stderr)
    assert caught.returncode == 0, (call, caught.returncode)
    assert json.loads(caught.stdout) == 0, call
=== END AC unavailable-functions ===

=== AC double-conversion ===
Intent: Conversion to text uses double precision, and literals beyond double range become the maximum double.

import json
import subprocess
import sys


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return json.loads(result.stdout)


large = 13911860366432393
assert run("tostring", str(large)) == str(int(float(large)))
decimal_text = "0.12345678901234567890123456789"
assert run("-. | -. | tojson", decimal_text) == repr(float(decimal_text))
top = sys.float_info.max
assert run("[1E+1000, -1E+1000 | tojson]", "null") == [repr(top), repr(-top)]
assert run("[1E+1000, -1E+1000 | abs, length | tojson]", "null") == [repr(top)] * 4
=== END AC double-conversion ===

## User Acceptance

- None.

## Guardrails

- No math function may surface a Python exception or traceback.
- Do not introduce decimal arithmetic for jq operations; `have_decnum` behavior is false.
- Do not modify any file under `sources/`.
