---
drydock_blueprint_id: 2fceb7cf-776d-490c-8ed6-ba8209bdd376
drydock_core_id: 2fceb7cf-776d-490c-8ed6-ba8209bdd376
---
# FEATURE: Error Path Integration

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Cross-feature verification of try, optional access, alternative, and assignment in combination. |
| Depends On  | FEATURE-StaticChecks.md, FEATURE-ModuleSyntax.md, FEATURE-PatternAlternation.md, FEATURE-StreamPredicates.md, FEATURE-ArrayBuiltins.md, FEATURE-OrderingBuiltins.md, FEATURE-ContainmentSearch.md, FEATURE-Trimming.md, FEATURE-SplitJoin.md, FEATURE-Formats.md, FEATURE-RegexSplit.md, FEATURE-RegexSubstitution.md, FEATURE-MathNary.md, FEATURE-SpecialNumbers.md, FEATURE-DateFormatting.md, FEATURE-InputBuiltins.md, FEATURE-DiagnosticsHalt.md, FEATURE-Streaming.md |
| Provides    | error and assignment conformance |
| Phase       | 3 |

## Purpose

Make the mixed cases for `try`, `?`, `//`, and the assignment operators pass, preserving partial output and generator order.

## Behavior

- `try` and `?` keep the outputs produced before a raise. They do not catch errors raised downstream of them.
- `?` suppresses the error and produces nothing further from that expression.
- `//` yields the truthy outputs of its left side, or the outputs of its right side when there are none.
- `=` emits one result per right-hand value. An error from a later value does not retract earlier results.
- `|=` and the arithmetic update operators apply over every selected path. An invalid path raises a catchable run-time error.
- An uncaught run-time error exits `5` after the earlier values have been written to stdout.

## Programmatic Acceptance

=== AC error-path-corpus ===
Intent: Every runnable corpus case using try, the optional operator, alternative, or assignment passes.
Suite: scoped
Probe: the corpus must contain at least one program matching SELECT before the run
Probe Count: lines

import json
import re
import subprocess
import sys

SELECT = r"try |\?|//|\|=| ="

sys.path.insert(0, "sources")
import run_conformance as harness

probe_cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
probe_matched = [case.program for case in probe_cases if re.search(SELECT, case.program)]
print(f"probe: {len(probe_matched)} corpus programs match {SELECT}")
assert len(probe_matched) > 0, f"probe: selector matched no corpus case: {SELECT}"


def run(program, payload, status):
    result = subprocess.run(
        ["./jq", "-c", program], input=payload, capture_output=True, text=True, timeout=10
    )
    print(program, result.returncode, result.stdout, result.stderr[:500])
    assert result.returncode == status, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


assert run('try (1, error("boom"))', "null", 0) == [1]
assert run('try 1 | error("boom")', "null", 5) == []
assert run("(null, false, 3) // 4", "null", 0) == [3]
assert run("(null, false) // 4", "null", 0) == [4]
assert run(".a?", "5", 0) == []
=== END AC error-path-corpus ===

=== AC error-path-composition ===
Intent: Optional access with a fallback and an update guarded by try handle a non-object element in order.
Intent: An assignment whose second value raises still writes the first result, then exits 5.

import json
import subprocess


def run(program, payload, status):
    result = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True, timeout=10)
    print(result.stdout)
    print(result.stderr)
    assert result.returncode == status, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


start, other = 1, 2
payload = json.dumps({"items": [{"n": start}, 5, {"m": other}]})
program = '(.items[] | .n? // "none"), (.items |= map(try (.n += 1) catch "bad"))'
observed = run(program, payload, 0)
updated = {"items": [{"n": start + 1}, "bad", {"m": other, "n": 1}]}
expected = [start, "none", "none", updated]
assert observed == expected, observed

program = '(.a, .b) = (1, error("boom"))'
observed = run(program, "null", 5)
expected = [{"a": 1, "b": 1}]
assert observed == expected, observed
=== END AC error-path-composition ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity, backtracking, and partial-output behavior.
- Keep compile failures (`3`) distinct from run-time failures (`5`).
- Fix a seam in the owning module. Do not special-case corpus program text.
- Do not modify any file under `sources/`.
