---
drydock_blueprint_id: 04447561-d651-4669-bd84-ed64643d00a5
drydock_core_id: 04447561-d651-4669-bd84-ed64643d00a5
---
# FEATURE: Split, Join, and Codepoints

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | String splitting and joining, codepoint conversion, and ASCII case conversion. |
| Depends On  | FEATURE-Reduction.md, FEATURE-Conversion.md |
| Phase       | 2 |

## Purpose

Provide `split/1`, `join`, `explode`, `implode`, `ascii_downcase`, and `ascii_upcase`. The two-argument regular expression form of `split` belongs to the regex split story.

## Behavior

### Split

- `split(sep)` splits a string on the literal separator and keeps empty fields.
- An empty separator yields the single characters of the string.
- An empty input string yields `[]`.
- A non-string input or separator raises a run-time error saying both must be strings.
- `split` and string division by a string give the same result.

### Join

`join` follows `sources/builtin.jq`, including its error values:

```
def join($x): reduce .[] as $i (null;
            (if .==null then "" else .+$x end) +
            ($i | if type=="boolean" or type=="number" then tostring else .//"" end)
        ) // "";
```

- Numbers and booleans are converted to strings, and `null` becomes an empty field.
- Arrays and objects fail through the addition error, which shows the string accumulated so far.
- A generator separator produces one result per separator.

### Explode and implode

- `explode` returns the codepoints of a string.
- `implode` builds a string from an array of numbers. Fractions are truncated.
- Values below 0, above 1114111, or in the surrogate range 55296 to 57343 become U+FFFD.
- A non-array input raises `implode input must be an array`.
- A non-numeric element, including NaN, raises `<type> (<value>) can't be imploded, unicode codepoint needs to be numeric`. NaN is shown as `number (null)`.

### Case conversion

`ascii_downcase` changes only `A` to `Z`, and `ascii_upcase` changes only `a` to `z`. All other characters are unchanged.

## Programmatic Acceptance

=== AC split-join-corpus-slice ===
Intent: The corpus cases for split, join, implode, explode, and upper-casing pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"split\(|join\(|implode|ascii_upcase"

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
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC split-join-corpus-slice ===

=== AC ascii-case-boundaries ===
Intent: Case conversion changes only ASCII letters.
Intent: The punctuation next to each letter range in ASCII must be unchanged.
Requires: executable=python3; scope=test

import json
import subprocess

text = "@AMZ[`amz{09"
result = subprocess.run(
    ["./jq", "-c", "ascii_downcase, ascii_upcase"],
    input=json.dumps(text),
    capture_output=True,
    text=True,
    timeout=30,
)
print(result.stdout)
print(result.stderr)
assert result.returncode == 0, result.returncode
outputs = [json.loads(line) for line in result.stdout.splitlines()]
assert outputs == [text.lower(), text.upper()], outputs
=== END AC ascii-case-boundaries ===

=== AC split-non-string-raises ===
Intent: Splitting a number, or splitting by a number, fails at run time with exit 5.
Requires: executable=python3; scope=test

import subprocess

for program, text in [('split(",")', "1"), ("split(1)", '"abc"')]:
    result = subprocess.run(
        ["./jq", "-c", program], input=text, capture_output=True, text=True, timeout=30
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 5, (program, result.returncode)
=== END AC split-non-string-raises ===

## User Acceptance

- None.

## Guardrails

- Case conversion never touches non-ASCII characters.
- `implode` never emits a surrogate codepoint.
- Do not modify any file under `sources/`.
