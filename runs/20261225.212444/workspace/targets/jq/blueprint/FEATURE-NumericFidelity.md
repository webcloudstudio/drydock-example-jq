# FEATURE: Numeric Fidelity

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Preserve unmodified number literals while computing in IEEE754 double precision. |
| Provides    | numeric-fidelity |

## Purpose

Keep the original text of a number for output while all computation uses doubles. Evidence: `sources/jq-manual.txt` entries "Identity" and "Types and Values"; the number cases in `sources/jq.test`; the number representation decision `double-with-literal`.

## Behavior

### Literal preservation

- A number read from stdin, from `input`/`inputs`, or written as a program literal keeps its literal text.
- While the value is not computed on, that text survives pipes, variables, function arguments, indexing, iteration, construction, sorting and assignment of other parts of the document. It is written to stdout with its original value and precision.
- Literals beyond the double range, such as `9E999999999` and `1E-999999999`, keep their magnitude in output.

### Double form

- Arithmetic produces a new double with no literal text.
- `tojson`, `tostring`, string interpolation, format strings, comparison, equality and error messages use the double form.
- A magnitude too large for a double is clamped to the largest finite double with its sign. A magnitude too small becomes zero.
- An integral double is written without a fraction part.

### length, abs and negation

- `length` of a number is the absolute value of its double.
- `abs` is `if . < 0 then - . else . end`, so a non-negative number passes through with its literal and a negative one is negated.
- Negation computes on the double.
- `abs` of a string returns the string unchanged.

### Feature flags

`have_decnum` is `false` and `have_literal_numbers` is `true`, so the corpus takes its non-decNumber branch.

## Programmatic Acceptance

=== AC num-corpus ===
Intent: The corpus number cases for literal survival, double computation and abs pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"have_decnum|^9E999|^5E500000000|^\(1e999999999|^\. - 10|^\.(\[0\]|x) - 10|^map\(abs|^abs$|\$n\+0|^map\(\. == 1\)"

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
print(tally)
assert sum(tally.values()) > 0, SELECT
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC num-corpus ===

=== AC num-literal-survival ===
Intent: Literal text survives indexing, collection, input handling and program constants.
Requires: executable=python3; scope=test

import json
import os
import subprocess

jq = os.path.abspath("jq")


def run(program, payload):
    result = subprocess.run(
        [jq, "-c", program], input=payload, capture_output=True, text=True, timeout=20
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return json.loads(result.stdout, parse_int=str, parse_float=str)


literals = ["13911860366432393", "1.000", "0.12345678901234567890123456789"]
array = "[" + ",".join(literals) + "]"
assert run(".a | [.[0], .[1], .[2]]", '{"a":' + array + "}\n") == literals
assert run(". as $x | def f(v): v; f($x)", array + "\n") == literals
assert run("[., inputs]", "\n".join(literals) + "\n") == literals
assert run(array, "null\n") == literals
=== END AC num-literal-survival ===

=== AC num-double-form ===
Intent: Text conversion, arithmetic and overflow use the double form of the supplied literal.
Requires: executable=python3; scope=test

import json
import os
import subprocess
import sys

jq = os.path.abspath("jq")


def run(program, payload):
    result = subprocess.run(
        [jq, "-c", program], input=payload, capture_output=True, text=True, timeout=20
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return json.loads(result.stdout)


big = "13911860366432393"
double = int(float(big))
assert run("[tostring, tojson]", big + "\n") == [str(double), str(double)]
assert run(". - 10", big + "\n") == double - 10
assert run('"\\(.)"', big + "\n") == str(double)
largest = repr(sys.float_info.max)
assert run("[1E+1000 | tojson, tostring]", "null\n") == [largest, largest]
assert run("[length, abs]", "-7\n") == [7, 7]
=== END AC num-double-form ===

## User Acceptance

- None.

## Guardrails

- Do not switch computation to decimal arithmetic.
- `have_decnum` must remain `false`.
