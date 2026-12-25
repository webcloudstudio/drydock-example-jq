---
drydock_blueprint_id: bb5048bb-6bd3-42f3-983f-2fbdf3154082
drydock_core_id: bb5048bb-6bd3-42f3-983f-2fbdf3154082
---
# FEATURE: Destructuring Alternatives

| Field       | Value |
|-------------|-------|
| Version     | 20261224 V1 |
| Description | The destructuring alternative operator ?// with fallback on pattern and body errors. |
| Depends On  | FEATURE-Bindings.md, FEATURE-ErrorHandling.md, FEATURE-Conditionals.md |
| Provides    | jq-pattern-alternatives |
| Phase       | 1 |

## Purpose

Let a binding list several patterns, `source as P1 ?// P2 ?// P3 | body`, and use the first one that both matches and lets the body run without error. It extends `jq-bindings` and follows the manual section on the destructuring alternative operator.

## Behavior

- For each output of the source, the alternatives are tried from left to right.
- Every variable named in any alternative is visible to the body. Variables that the current alternative does not bind are `null`. Values bound by an abandoned alternative do not carry over.
- An error raised while matching a pattern, including a computed key, moves to the next alternative.
- An error raised while running the body also moves to the next alternative.
- Outputs the body already produced stay produced. The next alternative runs the body again from its start, so those outputs may be followed by further ones.
- An error in the last alternative, from matching or from the body, propagates. It is catchable by `try` and otherwise ends the program with exit status 5.
- Each output of the source starts again at the first alternative.
- `?//` works wherever the grammar in `sources/parser.y` allows `Patterns`, including the patterns of `reduce` and `foreach`.
- `?//` is one token, distinct from `?` followed by `//`.

## Interfaces

Provides `jq-pattern-alternatives`. It consumes pattern matching from `jq-bindings` and the error type and propagation rules from `jq-try-catch`.

## Programmatic Acceptance

=== AC func003-fallback ===
Intent: A failing pattern or body falls through, earlier outputs remain, unmatched variables are null, and the last error exits 5.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


program = '. as [$a] ?// $b | ($b, error("boom"))'

number = 3
code, out = run(program, number)
assert code == 5
assert out == [number]

array = [7]
code, out = run(program, array)
assert code == 5
assert out == [None, array]

item = 3
code, out = run(
    '.[] as [$a] ?// [$b] | if $a != null then error("e") else {$a,$b} end', [[item]]
)
assert code == 0
assert out == [{"a": None, "b": item}]
=== END AC func003-fallback ===

=== AC func003-corpus ===
Intent: Every corpus case using the alternative operator passes, including those ending in a runtime error.
Suite: scoped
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
tally = json.loads(result.stdout)["summary"]
print(tally)
assert sum(tally.values()) > 0, SELECT
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC func003-corpus ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity and partial output.
- A `break` or halt passing through the body is not an error and never triggers the next alternative.
- Do not modify any file under `sources/`.
