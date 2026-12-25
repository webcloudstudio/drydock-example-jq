---
drydock_blueprint_id: 8c83f7e8-aacd-4cc3-b127-0edebe9d4b4b
drydock_core_id: 8c83f7e8-aacd-4cc3-b127-0edebe9d4b4b
---
# FEATURE: Strings

| Field       | Value |
|-------------|-------|
| Version     | 20261224 V1 |
| Description | Split, join, trim, affix, case and codepoint string builtins. |
| Depends On  | FEATURE-Conversions.md, FEATURE-Folds.md |
| Provides    | jq-string-builtins |
| Phase       | 1 |

## Purpose

Provide the non-regex string builtins described in the manual and in `sources/builtin.jq`. All positions and lengths are counted in Unicode codepoints.

## Behavior

### split and join

- `split(sep)` splits on the literal string `sep`, keeping empty fields at either end. An empty separator yields the individual codepoints. An empty input string yields `[]`. A non-string input or separator raises a runtime error.
- `join(sep)` follows `builtin.jq`: `null` elements become empty strings, numbers and booleans are converted with `tostring`, and an empty array gives `""`. Arrays and objects raise the addition error, such as `string ("1,2,") and array ([3,4,5]) cannot be added`.
- `join` produces one result for each output of its argument.

### Affixes

- `startswith(s)` and `endswith(s)` return booleans. A non-string input or argument raises `startswith() requires string inputs` or `endswith() requires string inputs`.
- `ltrimstr(s)`, `rtrimstr(s)` and `trimstr(s)` follow `builtin.jq` and therefore raise the same messages. An empty affix leaves the string unchanged.

### Trimming

- `trim`, `ltrim` and `rtrim` remove exactly these codepoints: U+0009 to U+000D, U+0020, U+0085, U+00A0, U+1680, U+2000 to U+200A, U+2028, U+2029, U+202F, U+205F and U+3000.
- Python's default `strip` is not used, because it also removes other codepoints.
- A non-string input raises `trim input must be a string`.

### Case and codepoints

- `ascii_downcase` and `ascii_upcase` change only A to Z and a to z.
- `explode` returns the codepoints of a string. A non-string input raises a runtime error.
- `implode` builds a string from an array of numbers. Non-integers are truncated. Numbers below 0, above 1114111, or in the surrogate range 55296 to 57343 become U+FFFD.
- `implode` on a non-array raises `implode input must be an array`.
- A non-numeric or NaN element raises an error such as `string ("a") can't be imploded, unicode codepoint needs to be numeric` or `number (null) can't be imploded, unicode codepoint needs to be numeric`.

## Interfaces

Provides `jq-string-builtins`, registered in the prelude or through `jqi.builtins.register`. It consumes `jq-conversion-builtins` and `jq-folds`. Error value descriptions come from `jqi.errors.describe`.

## Programmatic Acceptance

=== AC bltn004-roundtrip ===
Intent: Split then join and explode then implode return the original string, and codepoints and case changes match the input.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 0
    return [json.loads(line) for line in result.stdout.split("\n") if line]


text = ",alpha,,Beta9,"
assert run('split(",")', text) == [text.split(",")]
assert run('split(",") | join(",")', text) == [text]
assert run("explode", text) == [[ord(ch) for ch in text]]
assert run("explode | implode", text) == [text]
assert run("ascii_upcase", text) == [text.upper()]
assert run("ascii_downcase", text) == [text.lower()]
assert run('split(",")', "") == [[]]
=== END AC bltn004-roundtrip ===

=== AC bltn004-corpus ===
Intent: The string cases of the corpus pass, including the Unicode trim set and the error messages.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = (
    r'^split\(""\)$|^\[\.\[\] ?\| ?split\(|(startswith|endswith|ltrimstr|rtrimstr|trimstr)\('
    r'|^trim, ltrim, rtrim$|^map\(trim\)|^try trim |join\(|^ascii_upcase$|implode'
)

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": os.path.abspath("jq")},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
tally = json.loads(result.stdout)["summary"]
print(tally)
assert sum(tally.values()) > 0, SELECT
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC bltn004-corpus ===

## User Acceptance

- None.

## Guardrails

- Regular expression forms, including `split/2`, belong to the regex stories.
- Use only the Python standard library.
- Do not modify any file under `sources/`.
