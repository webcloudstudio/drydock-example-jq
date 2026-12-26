---
drydock_blueprint_id: 11554508-5c53-4821-89de-58d25b0bad42
drydock_core_id: 11554508-5c53-4821-89de-58d25b0bad42
---
# FEATURE: Conditionals

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Evaluation of if, elif, and else. |
| Depends On  | FEATURE-Comparisons.md |
| Provides    | if/then/elif/else/end in jq -c |
| Phase       | 2 |

## Purpose

Evaluate `if A then B elif C then D else E end`.

## Behavior

- The condition runs on the input of the `if`.
- For each condition output, evaluate the selected branch once, on the same input, and yield all its outputs before taking the next condition output.
- `false` and `null` are the only false values. `0`, `""`, `[]` and `{}` are true.
- A condition with no outputs yields nothing.
- A missing `else` is identity, including after `elif`.
- Only the selected branch is evaluated.
- An `if ... end` form is a term, so suffixes and `?` apply to it.

## Programmatic Acceptance

=== AC conditionals-selection-probe ===
Intent: The conditionals corpus selector matches at least one case in the staged corpus, proved in process without running the runner.

import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"^\[if |^\[-if |^if true|^\{x: if |^\[\.\[\] \| if"

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
selected = [case for case in cases if re.search(SELECT, case.program)]
print(f"{len(selected)} corpus cases match {SELECT}")
assert len(selected) > 0, f"selector matched no staged case: {SELECT}"
=== END AC conditionals-selection-probe ===

=== AC conditionals-corpus ===
Intent: The corpus cases for if, elif, else and multi-output conditions pass, executed in process against the candidate without invoking the runner.
Suite: scoped
Probe: conditionals-selection-probe

import os
import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"^\[if |^\[-if |^if true|^\{x: if |^\[\.\[\] \| if"

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
selected = [case for case in cases if re.search(SELECT, case.program) and case.line not in excluded]
argv = [os.path.abspath("jq")]
results = [harness.run_case(case, argv, harness.DEFAULT_TIMEOUT) for case in selected]
tally = {status: sum(1 for r in results if r.status == status) for status in (harness.PASS, harness.FAIL, harness.ERROR)}
print(f"{tally[harness.PASS]} passed, {tally[harness.FAIL]} failed, {tally[harness.ERROR]} errored")
for r in results:
    if r.status != harness.PASS:
        print(harness._render_failure(r))
assert len(selected) > 0, f"selector matched no case: {SELECT}"
assert tally[harness.FAIL] == 0 and tally[harness.ERROR] == 0, tally
=== END AC conditionals-corpus ===

=== AC conditionals-branches ===
Intent: Each condition output picks one branch, only false and null are false, and a missing else is identity.
Suite: scoped

import json
import subprocess

cases = [
    ("[if (true,false) then (1,2) else (3,4) end]", None, [1, 2, 3, 4]),
    ("[.[] | if . then 1 else 0 end]", [False, None, 0, "", [], {}], [0, 0, 1, 1, 1, 1]),
    ('[.[] | if . == 1 then "one" elif . == 2 then "two" else "many" end]', [1, 2, 3], ["one", "two", "many"]),
    ("[if false then 1 elif false then 2 end]", 7, [7]),
    ("[if true then 1 else error end]", None, [1]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == [expected], program
=== END AC conditionals-branches ===

## User Acceptance

- None.

## Guardrails

- Never evaluate an unselected branch.
- Do not modify anything under `sources/`.
