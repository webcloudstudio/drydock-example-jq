---
drydock_blueprint_id: 0b811e0e-8106-4e17-9183-da4f24c098ba
drydock_core_id: 0b811e0e-8106-4e17-9183-da4f24c098ba
---
# FEATURE: Subsequence Search

| Field       | Value |
|-------------|-------|
| Version     | 20261224 V1 |
| Description | Locate substrings and subarrays with indices, index and rindex. |
| Depends On  | FEATURE-Inspection.md, FEATURE-Access.md |
| Provides    | jq-search-builtins |
| Phase       | 1 |

## Purpose

Provide `indices(s)`, `index(s)`, `rindex(s)` and the internal `_strindices(s)` as defined in the manual and `sources/builtin.jq`.

## Behavior

- `indices($i)` follows `builtin.jq`:
  - an array input with an array argument uses `.[$i]`;
  - an array input with any other argument uses `.[[$i]]`;
  - a string input with a string argument uses `_strindices($i)`;
  - any other combination uses `.[$i]`.
- Indexing an array by an array returns, in ascending order, every start position where the needle occurs. This story adds that behavior to access if it is not already there.
- Matches may overlap, and every start position is reported.
- String offsets are codepoint offsets, never byte or UTF-16 offsets.
- An empty string or empty array needle yields no matches.
- `index($i)` is the first element of `indices($i)` and `rindex($i)` is the last. Both give `null` when there is no match.
- Each output of the argument produces its own result, in order.
- `_strindices(s)` raises `<type> (<value>) cannot be searched, as it is not a string` for a non-string input, and `<type> (<value>) is not a string` for a non-string argument. For example, `number (123) is not a string`.

## Interfaces

Provides `jq-search-builtins`, registered in the prelude or through `jqi.builtins.register`. It consumes `jqi.ops.access`, `jq-inspection-builtins` and `jqi.errors.describe`.

## Programmatic Acceptance

=== AC bltn005-overlap ===
Intent: Overlapping matches in strings and arrays are all reported, and an empty needle or an absent one finds nothing.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 0
    return [json.loads(line) for line in result.stdout.split("\n") if line]


def positions(hay, needle):
    return [i for i in range(len(hay)) if hay[i : i + len(needle)] == needle]


text, part = "aaaabaa", "aa"
found = positions(text, part)
assert run(f"indices({json.dumps(part)})", text) == [found]
assert run(f"index({json.dumps(part)}), rindex({json.dumps(part)})", text) == [
    found[0],
    found[-1],
]

items, run_of = [1, 1, 1, 2, 1, 1], [1, 1]
assert run(f"indices({json.dumps(run_of)})", items) == [positions(items, run_of)]

assert run('indices("")', text) == [[]]
assert run('index("z")', text) == [None]
=== END AC bltn005-overlap ===

=== AC bltn005-corpus ===
Intent: The indices, index, rindex and _strindices cases of the corpus pass, including codepoint offsets and error messages.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"indices\(|index\(|_strindices"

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
=== END AC bltn005-corpus ===

## User Acceptance

- None.

## Guardrails

- Count offsets in codepoints.
- Do not modify any file under `sources/`.
