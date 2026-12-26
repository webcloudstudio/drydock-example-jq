---
drydock_blueprint_id: dbe84d7a-8804-48f5-92fb-cfd5a08f4f4b
drydock_core_id: dbe84d7a-8804-48f5-92fb-cfd5a08f4f4b
---
# FEATURE: Language Integration

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Cross-feature verification of functions, bindings, reduction, and labels combined with builtins. |
| Depends On  | FEATURE-StaticChecks.md, FEATURE-ModuleSyntax.md, FEATURE-PatternAlternation.md, FEATURE-StreamPredicates.md, FEATURE-ArrayBuiltins.md, FEATURE-OrderingBuiltins.md, FEATURE-ContainmentSearch.md, FEATURE-Trimming.md, FEATURE-SplitJoin.md, FEATURE-Formats.md, FEATURE-RegexSplit.md, FEATURE-RegexSubstitution.md, FEATURE-MathNary.md, FEATURE-SpecialNumbers.md, FEATURE-DateFormatting.md, FEATURE-InputBuiltins.md, FEATURE-DiagnosticsHalt.md, FEATURE-Streaming.md |
| Provides    | language-form conformance |
| Phase       | 3 |

## Purpose

Make the mixed-feature language cases pass: `def`, `as`, `?//`, `reduce`, `foreach`, and `label` used together with builtins.

## Behavior

- Function and variable scoping stays lexical when builtins are composed with user definitions.
- `reduce`, `foreach`, and `label`/`break` keep jq's backtracking order and multiplicity.
- `?//` moves to the next pattern when destructuring or a downstream step raises. An error from the last pattern propagates.
- Compile errors in these forms exit `3`.
- The excluded module-loader cases are reported by the harness as skipped and are not implemented.
- The selected slice includes deep-nesting cases. The owning modules must handle them within the per-case timeout.

## Programmatic Acceptance

=== AC language-corpus ===
Intent: Every runnable corpus case using definitions, bindings, pattern alternatives, reduction, or labels passes.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"def |\?//|reduce |foreach |label | as \$"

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
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored, {tally['skip']} skipped")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC language-corpus ===

=== AC language-composition ===
Intent: A user function, pattern alternative, foreach, and label/break compose, stopping before the third record.
Intent: A user function also works inside a regex substitution replacement.

import json
import subprocess


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True, timeout=10)
    print(result.stdout)
    print(result.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


records = [("a", [1, 2]), ("b", [3]), ("c", [4])]
payload = json.dumps([
    {"name": records[0][0], "vals": records[0][1]},
    [records[1][0], records[1][1]],
    {"name": records[2][0], "vals": records[2][1]},
])
program = (
    "def total($xs): reduce $xs[] as $x (0; . + $x); "
    "label $out | foreach (.[] | . as {$name, vals: $v} ?// [$name, $v] | {$name, sum: total($v)}) as $r "
    "(0; . + 1; if . > 2 then break $out else $r end)"
)
observed = run(program, payload)
expected = [{"name": name, "sum": sum(vals)} for name, vals in records[:2]]
assert observed == expected, observed

words = ["ab", "cd"]
program = r'def up: ascii_upcase; [.[] | sub("(?<c>^.)"; "\(.c|up)")] | join(",")'
observed = run(program, json.dumps(words))
expected = ",".join(word[0].upper() + word[1:] for word in words)
assert observed == [expected], observed
=== END AC language-composition ===

## User Acceptance

- None.

## Guardrails

- Do not implement module loading from disk.
- Fix a seam in the owning module. Do not special-case corpus program text.
- Do not modify any file under `sources/`.
