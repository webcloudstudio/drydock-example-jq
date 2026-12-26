---
drydock_blueprint_id: 7b3bb8ee-8ca2-422b-b221-e5e8d99e71de
drydock_core_id: 7b3bb8ee-8ca2-422b-b221-e5e8d99e71de
---
# FEATURE: String Interpolation

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | String interpolation expanding once per produced value. |
| Depends On  | FEATURE-Arithmetic.md |
| Provides    | string interpolation in jq -c |
| Phase       | 2 |

## Purpose

Evaluate `"...\(exp)..."` strings. Each interpolated expression receives the string's input.

## Conversion

- A string result is inserted unchanged.
- Any other value is inserted as compact JSON, with numbers in double form. This is the `tostring` rule.
- A zero-output expression makes the whole string produce no output.
- An error raised inside an interpolation propagates.

## Order

A string is the left fold of `+` over its literal and interpolated parts, as `QQString` in `sources/parser.y` builds it. The right operand is the outer loop, so the last interpolation varies slowest. `"\(1,2)x\(3,4)"` yields `1x3`, `2x3`, `1x4`, `2x4`.

## Format prefix

`@name "..."` applies the named format to each interpolated value only. Literal parts are never escaped. This story supports `@text`, and a string without a prefix behaves as `@text`. The formatting hook must accept further formats, which the format-strings story adds.

## Programmatic Acceptance

=== AC interpolation-corpus ===
Intent: The corpus case that interpolates a computed string passes.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^"inter'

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
=== END AC interpolation-corpus ===

=== AC interpolation-expansion ===
Intent: Interpolation passes strings through, encodes other values, and forms products in jq order.
Suite: scoped

import json
import subprocess


def run(program, payload):
    result = subprocess.run(
        ["./jq", "-c", program], input=payload, capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    return [json.loads(line) for line in result.stdout.splitlines()]


assert run(r'"\(1,2)x\(3,4)"', "null") == ["1x3", "2x3", "1x4", "2x4"]
assert run(r'"a\(empty)b"', "null") == []

text = "a b"
assert run(r'"\(.)"', json.dumps(text)) == [text]
assert run(r'@text "\(.)"', json.dumps(text)) == [text]

document = '[1,"a"]'
assert run(r'"\(.)"', document) == [document]

assert run(r'"\(.)"', "13911860366432393") == ["13911860366432392"]
=== END AC interpolation-expansion ===

## User Acceptance

- None.

## Guardrails

- Literal parts of a formatted string are never escaped.
- Do not modify anything under `sources/`.
