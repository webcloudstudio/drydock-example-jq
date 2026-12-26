---
drydock_blueprint_id: c907bda0-3320-4b33-906d-fadf9945d567
drydock_core_id: c907bda0-3320-4b33-906d-fadf9945d567
---
# FEATURE: Format Strings

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | The @ format filters and their use as string interpolation prefixes. |

## Purpose

Provide `jqlang.formats` for use as filters and as interpolation prefixes.

## Behavior

| Format | Rule |
|---|---|
| `@text` | same as `tostring` |
| `@json` | same as `tojson` |
| `@html` | apply `tostring`, then replace `<`, `>`, `&`, `'`, `"` with `&lt;`, `&gt;`, `&amp;`, `&apos;`, `&quot;` |
| `@uri` | apply `tostring`, then percent-encode every UTF-8 byte except `A-Z a-z 0-9 - _ . ~`, with uppercase hex |
| `@urid` | decode `%XX` sequences as UTF-8; `+` is unchanged |
| `@csv` | array only; strings are double-quoted with quotes doubled; numbers and booleans are bare; `null` and NaN are empty; fields are joined with `,` |
| `@tsv` | array only; line feed, carriage return, tab and backslash become `\n`, `\r`, `\t`, `\\`; `null` is empty; fields are joined with a tab |
| `@sh` | a string is single-quoted with `'` written as `'\''`; numbers, booleans and null are bare; an array is space-joined |
| `@base64` | apply `tostring`, then RFC 4648 encode the UTF-8 bytes |
| `@base64d` | apply `tostring`, then RFC 4648 decode to a UTF-8 string; missing padding is accepted |

### Interpolation prefix

- In `@name "..."`, literal text is copied unchanged.
- Each interpolated value is passed through the format.
- Multi-output interpolations keep the ordering of ordinary string interpolation.

### Errors

These raise catchable runtime errors:

- `@csv` or `@tsv` on a non-array.
- An array or object element in `@csv`, `@tsv` or `@sh`.
- An object input to `@sh`.
- A malformed percent sequence, or non-UTF-8 bytes, in `@urid`.
- Invalid base64 characters or length in `@base64d`.
- An unknown format name. The program still compiles.

## Programmatic Acceptance

=== AC formats-corpus ===
Intent: The @ format filters produce the outputs stated in the Behavior table.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import subprocess
import sys

# Names the programs for the plan-time listing probe; the assertions below exercise them directly.
SELECT = r"^@"


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return json.loads(result.stdout)


cases = [
    ("@text", 1, "1"),
    ("@json", {"a": 1}, '{"a":1}'),
    ("@html", "<&>'\"", "&lt;&amp;&gt;&apos;&quot;"),
    ("@uri", "a b/\u00e9", "a%20b%2F%C3%A9"),
    ("@urid", "a%20b%2F%C3%A9", "a b/\u00e9"),
    ("@urid", "a+b", "a+b"),
    ("@csv", [1, 'a"b', None, True, "x"], '1,"a""b",,true,"x"'),
    ("@tsv", ["a\tb", "c\\d", None, 1], "a\\tb\tc\\\\d\t\t1"),
    ("@sh", "it's", "'it'\\''s'"),
    ("@sh", [1, "a b", None], "1 'a b' null"),
    ("@base64", "hello", "aGVsbG8="),
    ("@base64d", "aGVsbG8", "hello"),
]
for program, value, expected in cases:
    assert run(program, value) == expected, (program, value)
=== END AC formats-corpus ===

=== AC formats-interpolation ===
Intent: Shell and URI interpolation escape only the interpolated value and leave literal text unchanged.

import json
import shlex
import subprocess
import sys
import urllib.parse


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return json.loads(result.stdout)


name = "O'Hara's Ale"
command = run(r'@sh "echo \(.)"', name)
assert shlex.split(command) == ["echo", name]

prefix = "https://www.google.com/search"
query = "what is jq?"
url = run('@uri "' + prefix + r'?q=\(.search)"', {"search": query})
head, encoded = url.split("?q=")
assert head == prefix
assert urllib.parse.unquote(encoded) == query
assert urllib.parse.quote(query, safe="") == encoded
=== END AC formats-interpolation ===

=== AC formats-errors ===
Intent: Invalid element types, invalid encodings and unknown format names raise at run time.

import json
import subprocess
import sys

cases = [
    ("@csv", [[1]]),
    ("@tsv", "text"),
    ("@sh", {"a": 1}),
    ("@base64d", "!!!!"),
    ("@urid", "%zz"),
    ("@nosuchformat", "text"),
]
for program, value in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 5, (program, result.returncode)
=== END AC formats-errors ===

## User Acceptance

- None.

## Guardrails

- Never escape literal text in a format-prefixed string.
- Use only the Python standard library.
- Do not modify any file under `sources/`.
