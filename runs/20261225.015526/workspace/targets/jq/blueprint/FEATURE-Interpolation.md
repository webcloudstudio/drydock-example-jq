---
drydock_blueprint_id: 5cb1b90a-6b9b-4298-a992-29b977890f5e
drydock_core_id: 5cb1b90a-6b9b-4298-a992-29b977890f5e
---
# FEATURE: String Interpolation

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Evaluate expressions embedded in string literals, including multi-output ones. |
| Depends On  | FEATURE-ComparisonLogic.md |
| Provides    | jqi.ops.interpolate |
| Phase       | 1 |

## Purpose

Evaluate strings containing `\(exp)` in module `jqi.ops.interpolate`, wherever a string is allowed: as a term, an object key, an object-key shorthand, and a field name.

## Behavior

- Each `exp` receives the same input as the whole string.
- Each output passes through the active format. The default format is `text`: a string is inserted unchanged, and any other value is inserted as compact JSON with numbers in the double form that `tojson` uses.
- The format is a parameter of the evaluator (a function from value to string), so that FEATURE-Formats.md can supply `@html`, `@uri` and the others.
- Literal segments are never passed through the format.
- Multiple outputs form the product in jq's concatenation order, where the later interpolation is the outer loop: `"\(1,2)\(3,4)"` yields `"13"`, `"23"`, `"14"`, `"24"`.
- An interpolation that yields nothing makes the whole string yield nothing.
- A shorthand entry such as `{"a$\(1+1)"}` uses the built string as the key and as the field looked up on the input.

## Programmatic Acceptance

=== AC core-006-corpus ===
Intent: The corpus interpolation cases, as a term and as an object-key shorthand, produce the specified values.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(?:"inter\\\("pol" \+ "ation"\)"|\{"a",b,"a\$\\\(1\+1\)"\})$'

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
=== END AC core-006-corpus ===

=== AC core-006-format-and-order ===
Intent: Strings are inserted unchanged, other values as JSON, and the later interpolation is the outer loop.

import json
import subprocess


def run(program, text):
    result = subprocess.run(["./jq", "-c", program], input=text, capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


whole = r'"\(.)"'
value = 'say "hi" now'
assert run(whole, json.dumps(value)) == [value]

compound = {"a": [1, True, None]}
observed = run(whole, json.dumps(compound))
assert json.loads(observed[0]) == compound, observed

assert run(whole, "1.000") == ["1"]
assert run(r'"\(1,2)-\(3,4)"', "null") == ["1-3", "2-3", "1-4", "2-4"]
assert run(r'"a\(empty)b"', "null") == []
=== END AC core-006-format-and-order ===

## User Acceptance

- None.

## Guardrails

- Preserve generator order and multiplicity.
- Do not modify any file under `sources/`.
