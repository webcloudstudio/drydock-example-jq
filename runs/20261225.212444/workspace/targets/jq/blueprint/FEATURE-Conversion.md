# FEATURE: Conversion and Formats

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Convert between JSON text, numbers, booleans, strings and the format strings. |
| Depends On  | FEATURE-Inspection.md |
| Provides    | conversion-builtins |
| Phase       | 2 |

## Purpose

Implement `tostring`, `tojson`, `fromjson`, `tonumber`, `toboolean` and the `@` formats, following the manual sections "Convert to/from JSON" and "Format strings and escaping".

## Behavior

### Conversions

- `tostring` leaves strings unchanged and JSON-encodes other values.
- `tojson` writes compact JSON with the same writer as program output. Numbers use their double form, NaN is written as `null`, and infinities are clamped to the largest double.
- `tonumber`:
  - Leaves numbers unchanged.
  - Parses a whole string as a number, allowing a leading sign and a leading `.`.
  - Rejects surrounding whitespace and embedded NUL with `string (<value>) cannot be parsed as a number`.
  - Raises for other types.
- `toboolean` leaves booleans unchanged and accepts exactly `"true"` and `"false"`. Anything else raises `<type> (<value>) cannot be parsed as a boolean`.

### fromjson

- It uses the program's own JSON reader, which accepts `NaN`, `-NaN` and `Infinity`. NaN followed by a payload is rejected.
- A non-string input raises.
- Errors carry line, column and the whole offending text, for example `Invalid numeric literal at EOF at line 1, column 4 (while parsing 'NaN1')`.
- The column is the position of the delimiter that ended the bad token. At end of input it is the text length.
- A single-quoted string raises `Invalid string literal; expected ", but got ' at line L, column C (while parsing '<text>')`.

### Formats

| Format | Rule |
|---|---|
| `@text` | Same as `tostring` |
| `@json` | Same as `tojson` |
| `@html` | Escape `& < > ' "` as `&amp; &lt; &gt; &apos; &quot;` |
| `@uri` | Percent-encode UTF-8 bytes, keeping only letters, digits and `-_.~`, with uppercase hex |
| `@urid` | Inverse of `@uri`; an invalid sequence raises |
| `@csv` | Array only. Strings are quoted with `"` doubled, null and NaN are empty, numbers and booleans are bare, nested values raise |
| `@tsv` | Array only. Tab separated, escaping newline, carriage return, tab, backslash and NUL |
| `@sh` | Strings are single-quoted with `'` written as `'\''`; arrays join with spaces; numbers, booleans and null are bare; objects and nested arrays raise |
| `@base64` | `tostring`, then RFC 4648 encoding of the UTF-8 bytes |
| `@base64d` | Decode, tolerating missing padding; invalid input raises |

- `@fmt "text \(e)"` applies the format to interpolated values only.
- An unknown format name is a runtime error.

## Deferred Coverage

- `.[] |= try tonumber` needs assignment and runs in a later integration.
- `have_decnum` cases run with the numeric fidelity story.
- Depth-limit parsing cases run with the depth-limit story.

## Programmatic Acceptance

=== AC convert-corpus ===
Intent: The conversion, fromjson and format cases of the supplied corpus pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(@|\[\.\[\]\|tojson|\.\[\] \| try toboolean|map\(toboolean|1 \+ tonumber|fromjson|tojson \| fromjson|\.\[\] \| try \(fromjson|try fromjson|"true\\u0000x"|"123\\u0000456"|any\(keys\[\]\|tostring)'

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
=== END AC convert-corpus ===

=== AC convert-roundtrip ===
Intent: Conversions and formats produce text that standard decoders read back to the original data.

import base64
import html
import json
import shlex
import subprocess
import sys
import urllib.parse

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value),
                            capture_output=True, text=True, timeout=30)
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]

items = [1, "foo", ["foo"]]
texts = run("[.[]|tostring]", items)[0]
assert texts[1] == items[1]
assert json.loads(texts[2]) == items[2]
assert run("[.[]|tojson|fromjson]", items) == [items]
assert run(".[] | tonumber", [1, "1"]) == [1, 1]
assert run("[.[] | toboolean]", ["true", "false", True, False]) == [[True, False, True, False]]
quoted = "O'Hara's Ale"
assert shlex.split(run(r'@sh "echo \(.)"', quoted)[0]) == ["echo", quoted]
markup = "This works if x < y"
assert run("@html", markup) == [html.escape(markup, quote=False)]
assert html.unescape(run("@html", quoted)[0]) == quoted
message = "This is a message"
encoded = base64.b64encode(message.encode()).decode()
assert run("@base64", message) == [encoded]
assert run("@base64d", encoded) == [message]
query = "what is jq?"
assert run("@uri", query) == [urllib.parse.quote(query, safe="")]
assert run("@uri | @urid", query) == [query]
=== END AC convert-roundtrip ===

=== AC convert-errors ===
Intent: Invalid conversion input is a runtime failure with exit 5.

import subprocess

for program, text in [("toboolean", "1"), ("tonumber", "[]"), ("fromjson", '"{"'), ("@csv", "1")]:
    result = subprocess.run(["./jq", "-c", program], input=text,
                            capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stderr)
    assert result.returncode == 5, (program, result.returncode)
=== END AC convert-errors ===

## User Acceptance

- None.

## Guardrails

- Use the Python standard library only.
- Do not use Python `json` error text as a jq error message.
- Do not modify any file under `sources/`.
