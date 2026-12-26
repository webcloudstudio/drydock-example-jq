---
drydock_blueprint_id: b0204aa5-43b0-4e29-bf07-4c8e7934925e
drydock_core_id: b0204aa5-43b0-4e29-bf07-4c8e7934925e
---
# FEATURE: Depth Limits

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Cross-feature verification of jq's depth limits across parsing, printing, paths, containment, merge, and comparison. |
| Depends On  | FEATURE-StreamPredicates.md, FEATURE-ArrayBuiltins.md, FEATURE-OrderingBuiltins.md, FEATURE-ContainmentSearch.md, FEATURE-SplitJoin.md, FEATURE-SpecialNumbers.md |
| Provides    | depth-limit conformance |
| Phase       | 3 |

## Purpose

Assemble the deep-nesting behavior owned by earlier stories and make the cross-feature corpus cases pass. Any Python recursion or timeout seam is fixed in the module that owns the operation.

## Behavior

The limit is 10000. The root value is at level 0.

| Operation | Succeeds | Beyond the limit |
|---|---|---|
| JSON parsing (stdin and `fromjson`) | 10000 nested containers | error containing `Exceeds depth limit for parsing` |
| JSON encoding (`tojson` and output) | a container at level 10000 | a value at a level above 10000 is written as `<skipped: too deep>` |
| `setpath`, `getpath`, `delpaths` | path of 10000 elements | `Path too deep` |
| `contains` | 10001 nested arrays | 10002 nested arrays raise `Containment check too deep` |
| Object merge with `*` | 10001 nested objects | 10002 nested objects raise `Object merge too deep` |
| `==`, `!=` | not exercised at the boundary | 10002 nested containers raise `Equality check too deep` |
| `sort`, `unique`, ordering | not exercised at the boundary | 10002 nested containers raise `Comparison too deep` |

- Every limit error is an ordinary run-time error. `try`/`catch` catches it; uncaught, it exits `5`.
- A limit error on stdin input exits `5` with a diagnostic on stderr.
- The limits apply even when both operands are the same object. An identity shortcut must not hide them.
- `flatten` and construction by `reduce` handle these depths without exhausting the Python stack.
- Each case finishes within the harness's 10 second per-case timeout.

## Programmatic Acceptance

=== AC depth-limit-corpus ===
Intent: Every corpus case that builds a value or path at the depth boundary passes.
Suite: scoped
Probe: in-process selection count over sources/jq.test before the selected cases run
Probe Count: json

import json
import os
import re
import sys

SELECT = r"range\((9999|1000[01])\)"

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
import run_conformance as harness

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
probe = [case for case in cases if re.search(SELECT, case.program)]
print(json.dumps({"selector": SELECT, "matched": len(probe)}))
assert len(probe) > 0, f"probe: selector matched no case: {SELECT}"

selected = [case for case in probe if case.line not in excluded]
jq_argv = [os.path.abspath("jq")]
results = [harness.run_case(case, jq_argv, harness.DEFAULT_TIMEOUT) for case in selected]
tally = {
    status: sum(1 for r in results if r.status == status)
    for status in (harness.PASS, harness.FAIL, harness.ERROR, harness.SKIP)
}
print(json.dumps(tally))
for r in results:
    if r.status != harness.PASS:
        print(r.status, r.case.line, r.case.program, r.detail, file=sys.stderr)
assert len(results) > 0, f"selector matched no runnable case: {SELECT}"
assert tally[harness.FAIL] == 0 and tally[harness.ERROR] == 0, tally
=== END AC depth-limit-corpus ===

=== AC depth-limit-stdin ===
Intent: Input nested 10000 deep is accepted, and input one level deeper is rejected with exit 5.

import json
import subprocess


def run(depth):
    payload = "[" * depth + "]" * depth
    result = subprocess.run(["./jq", "-c", "length"], input=payload, capture_output=True, text=True, timeout=10)
    print(result.stdout)
    print(result.stderr[:2000])
    return result


accepted = run(10000)
assert accepted.returncode == 0, accepted.returncode
assert [json.loads(line) for line in accepted.stdout.splitlines()] == [1]

rejected = run(10001)
assert rejected.returncode == 5, rejected.returncode
=== END AC depth-limit-stdin ===

## User Acceptance

- None.

## Guardrails

- No input or program may end in a Python traceback.
- Fix a seam in the owning module. Do not special-case corpus program text.
- Do not modify any file under `sources/`.
