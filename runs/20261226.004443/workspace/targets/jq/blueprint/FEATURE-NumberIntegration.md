---
drydock_blueprint_id: 4582f28c-c815-487d-86b6-e46f4cb3d9ee
drydock_core_id: 4582f28c-c815-487d-86b6-e46f4cb3d9ee
---
# FEATURE: Number Integration

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Cross-feature verification of number literal preservation and double arithmetic. |
| Depends On  | FEATURE-StreamPredicates.md, FEATURE-ArrayBuiltins.md, FEATURE-OrderingBuiltins.md, FEATURE-ContainmentSearch.md, FEATURE-SpecialNumbers.md |
| Provides    | number behavior conformance |
| Phase       | 3 |

## Purpose

Make the number cases that combine codecs, arithmetic, conversion, and ordering pass under the single selected number behavior.

## Behavior

- `have_decnum` returns `false`.
- Arithmetic, negation, equality, ordering, and containment use IEEE754 doubles.
- A number read from input or from a program literal keeps its source text for stdout until an operation changes its value.
- Moving a number without changing it (indexing, construction, `sort`, `unique`, variable binding) keeps the source text.
- `tostring`, `tojson`, and error-message dumps render the double form, as `FEATURE-JsonOutput.md` defines it.
- An exponent too large for a double converts to infinity, or to zero for a large negative exponent, without raising a Python exception.

## Programmatic Acceptance

=== AC number-corpus ===
Intent: The corpus cases about large literals, huge exponents, and have_decnum pass across features.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"have_decnum|[0-9]{12,}|[Ee][-+]?[0-9]{3,}|^(\.|\.\[0\]|\.x) - 10$"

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
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC number-corpus ===

=== AC number-literal-versus-double ===
Intent: A large literal survives sorting unchanged, while arithmetic on it yields the double value.
Intent: Two literals that differ only beyond double precision compare equal.

import json
import subprocess

literal = "13911860366432393"
neighbor = "13911860366432392"


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True, timeout=10)
    print(result.stdout)
    print(result.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


observed = run("(sort | .[1]), (.[0] + 0)", "[" + literal + ",1]")
expected = [int(literal), int(float(literal))]
assert observed == expected, observed

observed = run(".[0] == .[1], (unique | length)", "[" + literal + "," + neighbor + "]")
assert float(literal) == float(neighbor)
assert observed == [True, 1], observed
=== END AC number-literal-versus-double ===

## User Acceptance

- None.

## Guardrails

- Do not introduce arbitrary-precision arithmetic as a second number behavior.
- Fix a seam in the owning module. Do not special-case corpus program text.
- Do not modify any file under `sources/`.
