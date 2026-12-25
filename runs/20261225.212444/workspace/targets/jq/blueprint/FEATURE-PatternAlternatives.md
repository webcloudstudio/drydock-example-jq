# FEATURE: Pattern Alternatives

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Alternative destructuring patterns with the `?//` operator. |
| Depends On  | FEATURE-Variables.md, FEATURE-TryCatch.md |
| Provides    | alternative-destructuring |
| Phase       | 1 |

## Purpose

`source as P1 ?// P2 ?// ... | body` destructures each source value with the first pattern that works. This implements the manual entry "Destructuring Alternative Operator" and the `RepPatterns` productions of `sources/parser.y`.

## Behavior

- Every variable named in any alternative is in scope in the body. A name that the active alternative does not bind is `null`.
- Each source output starts again at the first alternative.
- Alternatives are tried left to right. A pattern match failure in a non-final alternative moves to the next one.
- An error raised while running the body under a non-final alternative also moves to the next one. The body runs again from its start with the new bindings.
- Outputs already produced before such an error remain. They are not withdrawn or deduplicated.
- A match failure or body error in the final alternative propagates as a runtime error (exit `5`), where an enclosing `try` can catch it.
- A body that succeeds, including one that produces nothing, does not move to another alternative.
- The operator works with every pattern form (`$name`, array and object), in value and path mode, and wherever the grammar accepts `Patterns`.
- Evaluation stays lazy. Outputs are delivered as they are produced.

## Programmatic Acceptance

=== AC alternatives-conformance ===
Intent: Every corpus case using the alternative destructuring operator passes.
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
=== END AC alternatives-conformance ===

=== AC alternatives-fallback ===
Intent: Unmatched names are null, earlier outputs survive a body error, and an error in the last alternative exits 5.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value) + "\n",
        capture_output=True,
        text=True,
        timeout=10,
    )
    print(result.stdout)
    print(result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


number = 7
code, values = run(". as [$a] ?// {a: $b} | [$a, $b]", {"a": number})
assert code == 0, code
assert values == [[None, number]], values

first = 1
code, values = run(
    '. as [$a] ?// {a: $a} | $a, if $a == 1 then error("x") else empty end', [first]
)
assert code == 5, code
assert values == [first], values

inner = 3
code, values = run(
    r'.[] as [$a] ?// [$b] | if $a != null then error("err: \($a)") else {$a,$b} end',
    [[inner]],
)
assert code == 0, code
assert values == [{"a": None, "b": inner}], values
=== END AC alternatives-fallback ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity and partial output when falling through alternatives.
