---
drydock_blueprint_id: b7c2b79f-ecce-42ca-9c87-def4d2d53fa5
drydock_core_id: b7c2b79f-ecce-42ca-9c87-def4d2d53fa5
---
# FEATURE: Trimming

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Prefix and suffix tests, prefix and suffix removal, and Unicode whitespace trimming. |
| Depends On  | FEATURE-Functions.md, FEATURE-Variables.md, FEATURE-ErrorHandling.md |
| Phase       | 2 |

## Purpose

Provide `startswith`, `endswith`, `ltrimstr`, `rtrimstr`, `trimstr`, `trim`, `ltrim`, and `rtrim`.

## Behavior

- `startswith(s)` and `endswith(s)` return a boolean. When the input or the argument is not a string, they raise `startswith() requires string inputs` or `endswith() requires string inputs`.
- The removal builtins follow `sources/builtin.jq`:

```
def ltrimstr($left): if startswith($left) then .[$left | length:] end;
def rtrimstr($right): if endswith($right) then .[:length - ($right | length)] end;
def trimstr($val): ltrimstr($val) | rtrimstr($val);
```

- Their error messages are therefore those of `startswith` and `endswith`. An empty affix leaves the string unchanged.
- `trim`, `ltrim`, and `rtrim` remove characters with the Unicode `White_Space` property from both ends, the left end, or the right end.
- The `White_Space` set is exactly U+0009 to U+000D, U+0020, U+0085, U+00A0, U+1680, U+2000 to U+200A, U+2028, U+2029, U+202F, U+205F, and U+3000.
- Python's default `str.strip()` set is not used, because it also removes U+001C to U+001F.
- A non-string input to `trim`, `ltrim`, or `rtrim` raises `trim input must be a string`.

## Programmatic Acceptance

=== AC trimming-corpus-slice ===
Intent: The corpus cases for string affix removal and whitespace trimming pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"trimstr|^map\(trim\)|^trim, |^try trim"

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
=== END AC trimming-corpus-slice ===

=== AC affix-test-corpus-slice ===
Intent: The corpus cases for startswith and endswith pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"startswith\(|endswith\("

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
=== END AC affix-test-corpus-slice ===

=== AC trim-keeps-non-whitespace-controls ===
Intent: The information separator U+001C lacks the White_Space property, so trim leaves it in place.
Requires: executable=python3; scope=test

import json
import subprocess

text = "\x1cabc\x1c"
result = subprocess.run(
    ["./jq", "-c", "trim, ltrim, rtrim"],
    input=json.dumps(text),
    capture_output=True,
    text=True,
    timeout=30,
)
print(result.stdout)
print(result.stderr)
assert result.returncode == 0, result.returncode
outputs = [json.loads(line) for line in result.stdout.splitlines()]
assert outputs == [text, text, text], outputs
=== END AC trim-keeps-non-whitespace-controls ===

## User Acceptance

- None.

## Guardrails

- Trim only the Unicode `White_Space` set listed above.
- Keep error messages as the corpus states them.
- Do not modify any file under `sources/`.
