---
drydock_blueprint_id: d398a687-1191-42c5-996d-8134bd7c70e4
drydock_core_id: d398a687-1191-42c5-996d-8134bd7c70e4
---
# FEATURE: Type and JSON Text Conversions

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Convert between strings, numbers, booleans and JSON text with tostring, tonumber, toboolean, tojson and fromjson. |
| Depends On  | FEATURE-Inspection.md |
| Provides    | jq-conversion-builtins |
| Phase       | 1 |

## Purpose

Story BLTN-006 adds the five conversion builtins. They are zero-argument filters, registered through `jqi.builtins.register` or defined in the `jqi.prelude` source.

## Behavior

### tostring and tojson

- `tostring` returns a string input unchanged. Any other value is returned as its JSON text.
- `tojson` returns the JSON text of any value, including strings.
- Both produce compact text through `jqi.encoder.dumps`, using the IEEE754 double value of every number.
- A NaN is written as `null`. An infinity is written as the largest finite double with its sign.

### tonumber

- A number input is returned unchanged.
- A string input is parsed as one complete number. Forms such as `.89`, `+5.43`, `-876` and `1e3` are accepted.
- Surrounding whitespace, trailing text and embedded NUL characters are rejected. The parser must inspect the whole string.
- A rejected string or a value of another type raises `<type> (<value>) cannot be parsed as a number`. The `<type> (<value>)` part comes from `jqi.errors.describe`.

### toboolean

- A boolean input is returned unchanged.
- The exact strings `true` and `false` convert to the matching boolean.
- Every other input, including a string with an embedded NUL, raises `<type> (<value>) cannot be parsed as a boolean`.

### fromjson

- `fromjson` decodes its string input with the decoder behind `jqi.decoder.read_values`, so NaN, Infinity and the depth limit behave as they do for standard input.
- The string must hold exactly one JSON value. An empty string, several values or malformed text raises a catchable runtime error.
- The error text is the decoder's message, ending with `(while parsing '<input>')`. The corpus fixes the wording and column for a single-quoted key.
- A non-string input raises a runtime error.
- Text nested deeper than the decoder limit raises an error that contains `Exceeds depth limit for parsing`.

## Programmatic Acceptance

=== AC bltn006-corpus ===
Intent: The corpus conversion cases that need only earlier capabilities pass, including their error messages.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^1 \+ tonumber|\| try tonumber catch|^map\(toboolean\)$|try toboolean catch|^\[\.\[\]\|tojson\|fromjson\]$|^tojson \| fromjson$|^try fromjson catch \.$|^\.\[\] as \$n \| \$n\+0"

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
=== END AC bltn006-corpus ===

=== AC bltn006-round-trip ===
Intent: tojson encodes every value so that it decodes back to the input, and tostring leaves strings unchanged.
Requires: executable=python3; scope=test

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value),
        capture_output=True, text=True, timeout=60,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0
    return [json.loads(line) for line in result.stdout.split("\n") if line]


values = [1, "foo", ["foo"], {"a": None}, True]
texts = run(".[] | tojson", values)
assert [json.loads(text) for text in texts] == values

plain = "two words"
assert run("tostring", plain) == [plain]

nested = [1, "a b", [2]]
assert json.loads(run("tostring", nested)[0]) == nested
assert run("tojson | fromjson", nested) == [nested]
=== END AC bltn006-round-trip ===

=== AC bltn006-parsing ===
Intent: tonumber accepts the relaxed number forms and rejects padding, trailing text and wrong types with exit 5.
Requires: executable=python3; scope=test

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value),
        capture_output=True, text=True, timeout=60,
    )
    print(program, repr(value), result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


for text in ["1", ".89", "+5.43", "-876", "1e3"]:
    assert run("tonumber", text) == (0, [float(text)])

for bad in [" 4", "5 ", "2a", "", "1\u00002", None, [], {}]:
    assert run("tonumber", bad) == (5, [])

for bad in ["tru", " true", None, 0]:
    assert run("toboolean", bad) == (5, [])

for bad in ["", "1 2", "{", 5]:
    assert run("fromjson", bad) == (5, [])
=== END AC bltn006-parsing ===

## User Acceptance

- None.

## Guardrails

- Use only the Python standard library.
- Do not edit any file under `sources/`.
- Do not use Python's permissive number conversion alone to validate `tonumber` input, because it accepts whitespace and underscores.
- Conversion errors are catchable runtime errors and never surface a Python traceback.
