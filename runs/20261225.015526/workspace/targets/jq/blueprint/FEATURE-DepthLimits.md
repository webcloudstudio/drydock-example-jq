---
drydock_blueprint_id: beb1dfe5-64f4-40ea-822c-173ef91508da
drydock_core_id: beb1dfe5-64f4-40ea-822c-173ef91508da
---
# FEATURE: Nesting-Depth Limits

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Enforce jq's nesting-depth limits without ever crashing on deep values. |
| Depends On  | FEATURE-Assignment.md, FEATURE-Collections.md, FEATURE-Ordering.md, FEATURE-Conversions.md |
| Provides    | jq-depth-limits |
| Phase       | 1 |

## Purpose

Deep values work up to the corpus boundaries and fail with specified, catchable errors beyond them.

## Trigger

An operation walks a deeply nested value or a long path.

## Behavior

The limit is 10000. The root of a value is level 0.

| Operation | Succeeds | Beyond the limit |
|---|---|---|
| Parsing (`fromjson`, stdin) | container nesting up to 10000 | parse error whose message contains `Exceeds depth limit for parsing` |
| Printing (`tojson`, stdout) | levels 0 to 10000 | a value at a level above 10000 prints as `<skipped: too deep>` |
| `getpath`, `setpath`, `delpaths` | path length up to 10000 | error `Path too deep` |
| Containment | levels 0 to 10000 | error `Containment check too deep` |
| Recursive object merge `*` | levels 0 to 10000 | error `Object merge too deep` |
| Equality | levels 0 to 10000 | error `Equality check too deep` |
| Ordering (comparison, `sort`, `unique` and related) | levels 0 to 10000 | error `Comparison too deep` |

- All errors are ordinary jq errors: `try` catches them, and uncaught they exit 5.
- Value walks (parse, print, equality, ordering, containment, merge, path read, write and delete) use explicit stacks or bounded depth counters. They do not rely on Python recursion, on native `==` or `<` over nested containers, or on the standard `json` decoder or encoder recursing over deep values.
- Containment and ordering must not skip the depth check because both operands are the same Python object. The corpus compares a deep value with itself and expects the error.
- `flatten`, `paths` and `recurse` succeed at depth 10000. Where a jq-source definition recurses once per level, replace it with a native implementation that keeps the same results, errors and multi-output argument behavior.
- Rendering a deep value inside an error message must also be safe.
- `RecursionError` never surfaces. For deep user-defined recursion the interpreter may raise the Python recursion limit and run evaluation on a thread with a larger stack. A `RecursionError` that still occurs becomes a catchable jq runtime error.

## Reads

The value model, decoder, encoder, comparison, containment, merge and path operations.

## Writes

No new output channel. Changes are to existing operations.

## Programmatic Acceptance

=== AC depth-corpus ===
Intent: The corpus depth-boundary regression cases pass through the supplied harness.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"range\((9999|10000|10001)\)"

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": f"{os.getcwd()}/jq"},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC depth-corpus ===

=== AC depth-walks-within-limit ===
Intent: Paths, equality, ordering, containment and flatten succeed on a value nested 10000 arrays deep.

import json
import subprocess
import sys

wraps = 9999
program = (
    f"reduce range({wraps}) as $_ ([];[.]) | "
    "[(reduce paths as $p (0; . + 1)), (. == .), (. < .), contains(.), (flatten | length)]"
)
result = subprocess.run(
    ["./jq", "-c", program], input="null", capture_output=True, text=True, timeout=60
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == [wraps, True, False, True, 0], result.stdout
=== END AC depth-walks-within-limit ===

## User Acceptance

- None.

## Guardrails

- A Python traceback or interpreter crash is never an acceptable outcome for a deep value.
- Do not lower any limit below the corpus boundaries.
