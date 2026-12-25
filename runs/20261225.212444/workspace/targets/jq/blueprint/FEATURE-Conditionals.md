# FEATURE: Conditionals

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Evaluate if, then, elif, else and end over generator conditions. |

## Purpose

Implement the conditional expression on the generator evaluator. The story provides `conditionals`, using the truthiness defined by `value-order` and the constructors already available.

## Behavior

- The condition is evaluated against the input. For each of its outputs, in order, one branch is selected and all outputs of that branch are yielded before the next condition output is requested.
- A true value selects the `then` branch. `false` and `null` select the rest of the chain.
- Every branch and every `elif` condition receives the original input, not the condition value.
- An `elif` condition is evaluated only for a false output of the preceding condition. It follows the same per-output rule.
- A missing `else` is identity, both after `then` and after the last `elif`.
- A condition with no outputs produces nothing.
- A branch that is not selected is never evaluated.
- An error raised by a condition or a selected branch propagates.
- `if ... end` is a term: it accepts suffixes such as `[]`, unary minus and use as an object value.

## Programmatic Acceptance

=== AC conditionals-corpus ===
Intent: The conditional corpus cases pass, including multi-output and empty conditions, elif chains and a missing else.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\[-?if (1|empty|null|true|false)|^\[(\.\[\] \| )?if \.|^if true then \[|^\{x: if true"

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
=== END AC conditionals-corpus ===

=== AC conditionals-branch-per-output ===
Intent: Each condition output selects its own branch in order, with elif evaluated only for false outputs.

import json
import os
import subprocess

data = {"c": [False, True], "d": [True, False], "yes": "Y", "mid": "M", "no": "N"}
expected = []
for first in data["c"]:
    if first:
        expected.append(data["yes"])
    else:
        expected.extend(data["mid"] if second else data["no"] for second in data["d"])

result = subprocess.run(
    [os.path.abspath("jq"), "-c", "[if .c[] then .yes elif .d[] then .mid else .no end]"],
    input=json.dumps(data),
    capture_output=True,
    text=True,
)
print(result.stdout, result.stderr)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == expected
=== END AC conditionals-branch-per-output ===

=== AC conditionals-identity-and-laziness ===
Intent: A missing else passes the input through, zero and empty values are true, and unselected branches never run.

import json
import os
import subprocess


def run(program, value):
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


untouched = {"flag": False, "other": 1}
assert run("if .flag then .other end", untouched) == [untouched]

marker = 7
for truthy in (0, "", [], {}):
    assert run("if .v then .m else .v end", {"v": truthy, "m": marker}) == [marker]

assert run("if .t then .t else 1 / .z end", {"t": True, "z": 0}) == [True]
assert run("[if .none[] then 1 else 2 end]", {"none": []}) == [[]]
=== END AC conditionals-identity-and-laziness ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity and partial output before a runtime error.
- Do not modify any file under `sources/`.
