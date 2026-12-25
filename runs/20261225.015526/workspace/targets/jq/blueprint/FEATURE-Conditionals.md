---
drydock_blueprint_id: a3f84f7a-7a2f-4835-815c-740c998de4a8
drydock_core_id: a3f84f7a-7a2f-4835-815c-740c998de4a8
---
# FEATURE: Conditionals

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Evaluate if, elif, else and end over generator conditions. |
| Depends On  | FEATURE-ComparisonLogic.md |
| Provides    | jq-conditionals |
| Phase       | 1 |

## Purpose

Evaluate `if A then B elif C then D else E end`.

## Behavior

- The condition receives the conditional's input. For each of its outputs, in order, one branch runs on that same input and all the branch's outputs are yielded before the next condition output is taken.
- `false` and `null` select the alternative; every other value selects `then`.
- A condition with no output makes the conditional yield nothing.
- A missing `else` is identity, including after `elif`.
- Each `elif` is a nested conditional evaluated only when the preceding condition output was false.
- Only the selected branch is evaluated.
- The conditional is transparent to path tracking: the branches can act as path expressions, while the condition is evaluated as an ordinary value. FEATURE-Paths.md verifies this when `path` exists.

## Deferred Coverage

Corpus conditionals that also need `error`, `try`, `?`, variables or builtins run in later stories.

## Programmatic Acceptance

=== AC flow-001-corpus ===
Intent: The corpus conditional cases that use only earlier constructs produce the specified streams.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = (
    r"^(?:"
    r"\[\.\[\] \| if \.(?:foo|baz) then .*"
    r"|\[if (?:1,null,2|empty|1|null|true|false) then .*"
    r"|\[-if true then 1 else 2 end\]"
    r"|\{x: if true then 1 else 2 end\}"
    r"|if true then \[\.\] else \. end \[\]"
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
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC flow-001-corpus ===

=== AC flow-001-truthiness-and-branches ===
Intent: Only false and null are untrue, a missing else is identity, the untaken branch is not run, and a condition error exits 5.

import json
import subprocess


def run(program, value=None):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


code, out = run('[if (1, null, false, 0, "", []) then "t" else "f" end]')
assert code == 0
assert out == [["t", "f", "f", "t", "t", "t"]], out

value = 9
code, out = run("if false then 1 elif null then 2 end", value)
assert code == 0
assert out == [value], out

code, out = run("if true then 1 else (1 / 0) end")
assert code == 0
assert out == [1], out

code, out = run("if (1 / 0) then 1 else 2 end")
assert code == 5, code
assert out == [], out
=== END AC flow-001-truthiness-and-branches ===

## User Acceptance

- None.

## Guardrails

- Preserve generator order, multiplicity and partial output.
- Do not modify any file under `sources/`.
