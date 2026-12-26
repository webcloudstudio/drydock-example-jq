---
drydock_blueprint_id: 8582f186-4fe4-4cc9-be65-8d1b2f7fe076
drydock_core_id: 8582f186-4fe4-4cc9-be65-8d1b2f7fe076
---
# FEATURE: Deep-Structure Limits and Cross-Feature Behavior

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Depth limits, resource failure handling and integration of earlier features. |

## Purpose

Make deeply nested data succeed or fail as jq does, keep every failure inside the exit status contract, and close the corpus behavior that needs several features together.

## Depth limits

The limit is 10000. The top-level value is at nesting level 0. All traversals of values are iterative or otherwise safe at these depths.

| Operation | Within limit | Beyond limit |
|---|---|---|
| Parsing JSON (stdin, `fromjson`) | up to 10000 nested containers | more raises an error containing `Exceeds depth limit for parsing` |
| Writing JSON (`tojson`, `tostring`, stdout) | values at levels 0 to 10000 are written | a value at a level above 10000 is written as `<skipped: too deep>` |
| `setpath`, `getpath`, `delpaths` | path of up to 10000 components | longer raises `Path too deep` |
| `contains` | recursion up to level 10000 | `Containment check too deep` |
| Object merge `*` | recursion up to level 10000 | `Object merge too deep` |
| `==`, `!=` | recursion up to level 10000 | `Equality check too deep` |
| Ordering (`sort`, `unique` and other comparisons) | recursion up to level 10000 | `Comparison too deep` |

- All errors in the table are catchable runtime errors.
- `flatten` handles 10001 levels without failing.
- Ordering must not skip the depth check because both operands are the same Python object.
- A limit applies only to the levels an operation actually visits. `contains([[]])` on a deep array succeeds.

## Resource failures

- No program or input produces a Python traceback or exit `1`. `halt_error(1)` is the only way to exit `1`, because the program asked for it.
- Unbounded non-tail recursion, `RecursionError` and `MemoryError` end with a diagnostic on stderr and exit `5`. Bound the evaluation depth so the process never crashes from stack exhaustion.
- Malformed or too deeply nested stdin exits `5`.

## Cross-feature behavior

Fix interactions between earlier features without weakening their behavior. Examples are `.[] |= try tonumber`, keywords used as object keys and variable names, updates at large indices, and programs that combine `try`, paths, assignment and builtins.

Corpus programs outside every story's own criteria are not run here. The supplied suite runs in full only in the terminal story, through `sh sources/full_test.sh`.

## Programmatic Acceptance

=== AC depth-corpus ===
Intent: The depth regression cases at 9999 and 10000 levels succeed, and 10001 levels on stdin are rejected with exit 5.

import json
import subprocess
import sys


def run(program, payload):
    result = subprocess.run(
        ["./jq", "-c", program], input=payload, capture_output=True, text=True, timeout=120
    )
    print(result.stdout[:500])
    print(result.stderr[:500], file=sys.stderr)
    return result


built = run("reduce range(9999) as $_ ([]; [.]) | tojson", "null\n")
assert built.returncode == 0, built.returncode
assert json.loads(built.stdout) == "[" * 10000 + "]" * 10000, built.stdout[:100]

built = run("reduce range(10000) as $_ ([]; [.]) | tojson", "null\n")
assert built.returncode == 0, built.returncode
assert json.loads(built.stdout) == "[" * 10001 + "]" * 10001, built.stdout[:100]

rejected = run(".", "[" * 10001 + "]" * 10001 + "\n")
assert rejected.returncode == 5, rejected.returncode
=== END AC depth-corpus ===

=== AC resource-limits ===
Intent: Input nesting is accepted at 10000 and rejected above it, and resource exhaustion exits 5.
Suite: scoped

import json
import subprocess
import sys


def run(program, payload):
    result = subprocess.run(
        ["./jq", "-c", program], input=payload, capture_output=True, text=True, timeout=120
    )
    print(result.returncode, result.stderr[:500], file=sys.stderr)
    return result


depth = 10000
accepted = run("tojson | length", "[" * depth + "]" * depth + "\n")
assert accepted.returncode == 0, accepted.returncode
assert json.loads(accepted.stdout) == 2 * depth, accepted.stdout[:100]

for levels in (depth + 1, 100000):
    rejected = run(".", "[" * levels + "]" * levels + "\n")
    assert rejected.returncode == 5, (levels, rejected.returncode)

runaway = run("def f: [f]; f", "null\n")
assert runaway.returncode == 5, runaway.returncode
=== END AC resource-limits ===

## User Acceptance

- None.

## Guardrails

- Do not modify any file under `sources/`.
- Do not special-case corpus program text in the interpreter.
- Do not raise a depth limit or remove an error to make another case pass.
