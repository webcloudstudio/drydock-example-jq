---
drydock_blueprint_id: 5f2fe62a-e10a-49f2-afbf-a7d85e90fac8
drydock_core_id: 5f2fe62a-e10a-49f2-afbf-a7d85e90fac8
---
# FEATURE: Conversion

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Conversion between values, JSON text, strings, numbers and booleans. |
| Depends On  | FEATURE-Conditionals.md |
| Provides    | jq conversion builtins |
| Phase       | 1 |

## Purpose

Story BLT-006 adds `tojson`, `fromjson`, `tostring`, `tonumber` and `toboolean`. They use the shared reader `jqi.jsonio.parse_stream`, the shared writer `jqi.jsonio.dumps` and its number formatting.

## Behavior

| Builtin | Rule |
|---------|------|
| `tojson` | Compact JSON text of the input. NaN is written as `null` and infinity as the signed maximum double. |
| `fromjson` | Parses exactly one JSON text, including `nan`. Invalid text raises the reader's jq parse message. A non-string input is an error. |
| `tostring` | A string is unchanged; any other value becomes its `tojson` text. |
| `tonumber` | A number is unchanged. A string must be one complete numeric text, with no surrounding whitespace and no embedded NUL. A leading `+` or leading `.` is accepted. |
| `toboolean` | A boolean is unchanged. Only the exact strings `true` and `false` convert. |

- Failures raise `<type> (<value>) cannot be parsed as a number` or `... as a boolean`, using the shared value description.
- Number text from `tojson` and `tostring` is the IEEE754 double form, as FEATURE-JsonValues.md defines it. `have_decnum` is false.
- Corpus cases that test number text through `have_decnum` or `isnan` need later stories and are gated there.

## Programmatic Acceptance

=== AC blt006-corpus ===
Intent: The corpus conversion programs that need only conditionals, error handling and earlier features produce the upstream values and messages.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = (
    r"^(?:"
    r"\[\.\[\]\|tojson\|fromjson\]"
    r'|1 \+ tonumber \+ \("10" \| tonumber\)'
    r'|"123\\u0000456" \| try tonumber catch \.'
    r"|map\(toboolean\)"
    r"|\.\[\] \| try toboolean catch \."
    r'|"true\\u0000x", "false\\u0000" \| try toboolean catch \.'
    r"|tojson \| fromjson"
    r"|try fromjson catch \."
    r"|\.\[\] as \$n \| \$n\+0 \| \[\., tostring, \. == \$n\]"
    r")$"
)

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
assert sum(tally.values()) > 0, "selector matched no case"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC blt006-corpus ===

=== AC blt006-strictness ===
Intent: tonumber rejects padded or partial text, tostring leaves strings alone and encodes containers, and invalid JSON text is a runtime error.

import json
import subprocess

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]

code, out = run(".[] | try tonumber catch empty", ["+5.43", ".89", " 4", "5 ", "2a"])
assert code == 0
assert out == [5.43, 0.89]

text = "plain"
code, out = run("tostring", text)
assert code == 0
assert out == [text]

nested = [1, "a", {"b": None}]
code, out = run("tostring", nested)
assert code == 0
assert [json.loads(item) for item in out] == [nested]

code, out = run("fromjson", "[1,")
assert code == 5
assert out == []
=== END AC blt006-strictness ===

## User Acceptance

- None.

## Guardrails

- Do not use a second JSON codec; reuse the shared reader and writer.
- Do not modify any file under `sources/`.
