---
drydock_blueprint_id: 1b06048f-7dbd-44b0-b49c-53c4d6e16a5a
drydock_core_id: 1b06048f-7dbd-44b0-b49c-53c4d6e16a5a
---
# FEATURE: Pattern Alternation

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Try destructuring alternatives with `?//`, including after downstream errors. |
| Depends On  | FEATURE-Variables.md, FEATURE-ErrorHandling.md |
| Provides    | — |
| Phase       | 2 |

## Purpose

Implement `E as P1 ?// P2 ?// ... | body` as described in the manual's "Destructuring Alternative Operator" section.

## Behavior

- For each output of `E`, patterns are tried left to right.
- An alternative is abandoned and the next one tried when either of these raises:
  - matching the pattern against the value;
  - evaluating `body`, including anything evaluated downstream of it while that alternative is active.
- The first alternative that completes without raising ends the sequence for that value.
- Outputs produced before a raise are kept. The next alternative then produces its own outputs after them.
- An error from the last alternative propagates unchanged. It is catchable, and uncaught it exits `5`.
- Every variable named in any alternative exists in `body`. A variable the active alternative does not match is `null`.
- A failed alternative leaves no bindings behind for the next one.
- A `break` that leaves the construct is control flow, not an error, and does not select the next alternative.
- `?//` also applies to the patterns of `reduce` and `foreach`, as `sources/parser.y` allows. Those forms are verified where reduction is available.

## Programmatic Acceptance

=== AC pattern-alternation-slice ===
Intent: Every destructuring alternative corpus case passes, including the ones that end in a run-time error.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"\?//"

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
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC pattern-alternation-slice ===

=== AC pattern-alternation-body-error ===
Intent: A body error moves to the next pattern and keeps earlier outputs.
Intent: Indexing a number fails under the first pattern, then the second pattern leaves that name null.
Requires: executable=python3; scope=test

import json
import subprocess

value = 3
result = subprocess.run(
    ["./jq", "-c", ". as [$a] ?// [$b] | (1, $a.x)"],
    input=json.dumps([value]),
    capture_output=True,
    text=True,
)
print(result.stdout, result.stderr)
assert result.returncode == 0
assert [json.loads(line) for line in result.stdout.splitlines()] == [1, 1, None]

result = subprocess.run(
    ["./jq", "-c", ". as [$a] ?// [$b] | [$a.x, $b]"],
    input=json.dumps([value]),
    capture_output=True,
    text=True,
)
print(result.stdout, result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == [None, value]
=== END AC pattern-alternation-body-error ===

=== AC pattern-alternation-last-error ===
Intent: An error raised under the last pattern is not swallowed.
Requires: executable=python3; scope=test

import json
import subprocess

result = subprocess.run(
    ["./jq", "-c", ". as [$a] ?// [$b] | .x"],
    input=json.dumps([3]),
    capture_output=True,
    text=True,
)
print(result.stdout, result.stderr)
assert result.returncode == 5
=== END AC pattern-alternation-last-error ===

## User Acceptance

- None.

## Guardrails

- Do not collect the body's outputs before emitting them. Outputs stream as they are produced.
- Errors from the last alternative must pass through.
