---
drydock_blueprint_id: 3fa2bbd9-b213-489d-b9f7-ca5d3e388882
drydock_core_id: 3fa2bbd9-b213-489d-b9f7-ca5d3e388882
---
# FEATURE: Reductions

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | reduce and foreach over lazy generator sources with destructuring patterns. |
| Depends On  | FEATURE-Conditionals.md |
| Provides    | jq reduce and foreach |
| Phase       | 1 |

## Purpose

Implement the two folding forms of `sources/parser.y`:

- `reduce SOURCE as PATTERNS (INIT; UPDATE)`
- `foreach SOURCE as PATTERNS (INIT; UPDATE)`
- `foreach SOURCE as PATTERNS (INIT; UPDATE; EXTRACT)`

## Common rules

- The whole fold runs once for each output of `INIT`, in order. No `INIT` output means no result.
- `SOURCE` and `INIT` are evaluated against the input of the construct.
- `SOURCE` is consumed lazily, one item at a time, so an error, `break` or `limit` can stop it.
- Each item is bound with the pattern rules of FEATURE-Bindings.md, including object and array patterns and `?//`.
- `UPDATE` receives the current state as its input, with the pattern variables in scope.
- Both loops are iterative. Stack use does not grow with the number of items.

## reduce

- The state becomes the last output of `UPDATE` for the item.
- If `UPDATE` produces no output for an item, the state becomes `null`.
- After the source ends, `reduce` yields the final state once. An empty source yields the `INIT` value.

## foreach

- Every output of `UPDATE` becomes the state in turn, and `EXTRACT` runs on it with the pattern variables in scope.
- Each `EXTRACT` output is yielded as soon as it is produced.
- The state carried to the next item is the last `UPDATE` output, or `null` if there was none.
- A missing `EXTRACT` is identity.

## Corpus coverage

The scoped criterion covers the fold cases whose source is built from the input or literals. Fold cases that use `range`, `label` or `break` belong to FEATURE-GeneratorControl.md. Those that need assignment or depth limits belong to the stories that deliver them.

## Programmatic Acceptance

=== AC ctl002-fold-semantics ===
# Intent: reduce keeps the last update output, foreach yields every update output, and each INIT output runs its own fold.
# The multi-output update makes the two forms observably different.

import json
import subprocess
import sys

cases = [
    ("reduce (1, 2, 3) as $x (0; . + $x, . + $x * 10)", [60]),
    ("[foreach (1, 2) as $x (0; . + $x, . + $x * 10)]", [[1, 10, 12, 30]]),
    ("reduce (1, 2) as $x (0, 100; . + $x)", [3, 103]),
]
for program, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input="null\n", capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    observed = [json.loads(line) for line in result.stdout.split("\n") if line]
    assert observed == expected, (program, observed)
=== END AC ctl002-fold-semantics ===

=== AC ctl002-lazy-and-iterative ===
Intent: foreach yields results before a later source error, and a fold over 100000 items completes.

import json
import subprocess
import sys

program = "foreach (1, 2, error(3)) as $x (0; . + $x)"
result = subprocess.run(["./jq", "-c", program], input="null\n", capture_output=True, text=True, timeout=30)
print(result.returncode, result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 5, result.returncode
assert [json.loads(line) for line in result.stdout.split("\n") if line] == [1, 3]

items = list(range(100000))
result = subprocess.run(["./jq", "-c", "reduce .[] as $x (0; . + $x)"], input=json.dumps(items), capture_output=True, text=True, timeout=30)
print(result.returncode, result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
assert [json.loads(line) for line in result.stdout.split("\n") if line] == [sum(items)]
=== END AC ctl002-lazy-and-iterative ===

=== AC ctl002-corpus-folds ===
Intent: The corpus reduce and foreach cases that need no later capability pass, including destructuring sources.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(\[ ?-?)?(reduce|foreach) (\.|-\.|\[\[)'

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
assert sum(tally.values()) > 0, SELECT
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC ctl002-corpus-folds ===

## User Acceptance

- None.

## Guardrails

- Never materialize the whole source before folding.
- Never recurse once per source item.
- Preserve generator order and multiplicity.
