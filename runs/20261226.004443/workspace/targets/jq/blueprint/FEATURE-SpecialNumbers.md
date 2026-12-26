---
drydock_blueprint_id: e1e18fca-1feb-4b90-a0a9-565bb1052f04
drydock_core_id: e1e18fca-1feb-4b90-a0a9-565bb1052f04
---
# FEATURE: Special Numbers

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide nan, infinite, number classification builtins, the finites and normals selectors, and abs. |

## Purpose

Give programs the IEEE754 special values, the builtins that classify numbers, and `abs`. Numbers are doubles for every operation, as the architecture and the JSON output contract define.

## Behavior

| Builtin | Result |
|---|---|
| `nan` | A number that is NaN. |
| `infinite` | Positive infinity. |
| `isnan` | `true` when the input is a number that is NaN, otherwise `false`. |
| `isinfinite` | `true` when the input is a number that is positive or negative infinity, otherwise `false`. |
| `isfinite` | `type == "number" and (isinfinite \| not)`, as in `sources/builtin.jq`. NaN therefore counts as finite. |
| `isnormal` | `true` when the input is a finite, non-zero number that is not subnormal. |
| `finites` | `select(isfinite)`. |
| `normals` | `select(isnormal)`. |
| `abs` | `if . < 0 then - . else . end`, as in `sources/builtin.jq`. |

- `abs` follows the total order, so a string input is returned unchanged.
- An input to `abs` that is not less than zero keeps its number literal for output.
- NaN has type `number` and orders below every other number, including negative infinity.
- NaN is written to output as `null`. Infinities are written as the largest finite double with the matching sign.
- Arithmetic on NaN and infinity raises no error of its own. Division and remainder by zero keep their existing errors.
- NaN used as an array index or slice bound, in `has`, in `del`, and in assignment behaves as the corpus states for those operations.

## Programmatic Acceptance

=== AC special-numbers-corpus ===
Intent: The corpus cases that use nan, infinite, isnan, abs, and fabs all pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"\b(nan|infinite)\b|abs\b|^map\(fabs\)|isnan"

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
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC special-numbers-corpus ===

=== AC special-numbers-classification ===
Intent: Classification builtins and selectors separate NaN, infinity, zero, subnormal, and normal numbers.
Intent: NaN orders below negative infinity, and abs leaves a string unchanged.

import json
import subprocess
import sys


def run(program, stdin="null\n"):
    result = subprocess.run(
        ["./jq", "-c", program], input=stdin, capture_output=True, text=True, timeout=10
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


largest = sys.float_info.max
assert run("[infinite, -infinite, nan]") == [[largest, -largest, None]]
assert run("[0, 1e-320, -2 | isnormal]") == [[False, False, True]]
assert run("[(nan, infinite, -infinite, 1) | isfinite]") == [[True, False, False, True]]
assert run("[(nan, infinite, 1) | isinfinite]") == [[False, True, False]]
assert run('[(1, "a", infinite, nan) | finites | isnan]') == [[False, True]]
assert run("[(0, 1, infinite, nan) | normals]") == [[1]]
assert run("[nan < 0, nan < -infinite, (nan | type == \"number\")]") == [[True, True, True]]

word = "abc"
values = [word, -2, 3]
assert run("map(abs)", json.dumps(values) + "\n") == [[word, 2, 3]]
=== END AC special-numbers-classification ===

## User Acceptance

- None.

## Guardrails

- Preserve the `sources/builtin.jq` definitions of `abs`, `isfinite`, `finites`, and `normals`.
- Do not read any file under `sources/` at run time.
- Never write `NaN` or `Infinity` tokens to stdout.
