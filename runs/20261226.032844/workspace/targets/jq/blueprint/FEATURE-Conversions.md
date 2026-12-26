---
drydock_blueprint_id: 2ce3cd94-9505-46df-936f-408dede3c3b5
drydock_core_id: 2ce3cd94-9505-46df-936f-408dede3c3b5
---
# FEATURE: Value Conversions

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Conversion between strings, numbers, booleans and JSON text. |

## Purpose

Provide `jqlang.conversions`: `tostring`, `tonumber`, `toboolean`, `tojson` and `fromjson`.

## Behavior

### tostring and tojson

- `tostring` returns strings unchanged and otherwise returns the compact JSON text of the input.
- `tojson` always returns compact JSON text.
- Numbers use the shared jq number writer on their IEEE754 double value. Integral values carry no `.0`.
- NaN is written as `null`.
- Positive and negative infinity are clamped to the largest finite double of the same sign.
- With the outermost value at level 0, a value at a level greater than 10000 is written as `<skipped: too deep>`.

### tonumber

- A number passes through unchanged.
- A string is parsed as one number. Forms such as `.89` and `+5.43` are accepted.
- Leading or trailing whitespace, embedded NUL and trailing text are rejected.
- Failure raises `<type> (<value>) cannot be parsed as a number`, using the shared error-value rendering.

### toboolean

- Booleans pass through. Exactly the strings `true` and `false` convert.
- Anything else raises `<type> (<value>) cannot be parsed as a boolean`.

### fromjson

- Parses exactly one JSON text from a string. A non-string input raises.
- Accepts `nan`, `NaN`, `-NaN` and the infinity forms.
- Rejects NaN with a payload, for example `NaN1`, with `Invalid numeric literal at EOF at line 1, column 4 (while parsing 'NaN1')`.
- Arrays nested 10000 deep parse. Greater depth raises an error whose message contains `Exceeds depth limit for parsing`.
- Other parse errors use jq's form: `<reason> at line L, column C (while parsing '<text>')`. This includes `Invalid string literal; expected ", but got ' at line 1, column 5 (while parsing '{'a': 123}')`.
- Python's `json` messages are not exposed.

### Depth

Serialization and parsing are non-recursive, or otherwise proven safe at the limits above.

`map` is defined as in `sources/builtin.jq` if the prelude does not already carry it.

## Programmatic Acceptance

=== AC conversions-corpus ===
Intent: tostring, toboolean and fromjson produce the documented values and error forms.

import json
import subprocess
import sys


def run(program, text):
    result = subprocess.run(
        ["./jq", "-c", program], input=text, capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


result = run("[.[] | tostring]", json.dumps([1, "a", None, True]) + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == ["1", "a", "null", "true"], result.stdout

result = run("[.[] | toboolean]", json.dumps(["true", "false"]) + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == [True, False], result.stdout

result = run("toboolean", json.dumps("yes") + "\n")
assert result.returncode == 5, result.returncode

result = run("try fromjson catch .", json.dumps("{'a': 123}") + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == (
    "Invalid string literal; expected \", but got ' at line 1, column 5 "
    "(while parsing '{'a': 123}')"
), result.stdout

result = run('try fromjson catch "x"', json.dumps(1) + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == "x", result.stdout
=== END AC conversions-corpus ===

=== AC conversions-forms ===
Intent: tonumber accepts only unpadded numbers, tostring encodes non-strings, and NaN and infinity serialize safely.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


texts = ["1", "2a", "3", " 4", "5 ", "6.7", ".89", "-876", "+5.43", 21]
assert run("[.[] | tonumber?]", texts) == [[1, 3, 6.7, 0.89, -876, 5.43, 21]]

nested = [1]
assert run("tostring", nested) == [json.dumps(nested)]

assert run("[fromjson | tojson | fromjson]", "nan") == [[None]]

largest = run("fromjson | tojson", "Infinity")
assert float(largest[0]) == sys.float_info.max
=== END AC conversions-forms ===

=== AC conversions-depth ===
Intent: JSON text round-trips at 10000 levels, deeper parsing and NaN payloads raise, and over-deep printing is marked.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout[:500])
    print(result.stderr[:500], file=sys.stderr)
    return result


limit = 10000
deep = "[" * limit + "]" * limit
result = run("fromjson | tojson", deep)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == deep

too_deep = "[" * (limit + 1) + "]" * (limit + 1)
result = run("fromjson", too_deep)
assert result.returncode == 5, result.returncode

result = run("fromjson", "NaN1")
assert result.returncode == 5, result.returncode

marker = "<skipped: too deep>"
result = run(".text | fromjson | [[.]] | tojson", {"text": deep, "marker": marker})
assert result.returncode == 0, result.returncode
printed = json.loads(result.stdout)
assert marker in printed
=== END AC conversions-depth ===

## User Acceptance

- None.

## Guardrails

- No input may cause a Python traceback or exit 1.
- Keep `have_decnum`-false behavior: conversions use double values.
- Do not modify any file under `sources/`.
