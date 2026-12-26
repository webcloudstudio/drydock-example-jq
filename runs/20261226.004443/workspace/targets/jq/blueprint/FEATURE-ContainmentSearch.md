---
drydock_blueprint_id: 81bbbc11-ef8e-4eaf-be9e-4844cae44db1
drydock_core_id: 81bbbc11-ef8e-4eaf-be9e-4844cae44db1
---
# FEATURE: Containment and Search

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Containment tests and index searches over strings, arrays, and objects. |
| Depends On  | FEATURE-ObjectBuiltins.md, FEATURE-Variables.md |
| Phase       | 2 |

## Purpose

Provide `contains`, `inside`, `indices`, `index`, `rindex`, and the callable `_strindices`, following `sources/jq-manual.txt` and `sources/builtin.jq`.

## Behavior

### Containment

- A string contains another when the second is a substring. Embedded NUL characters are ordinary characters. Every string contains `""`.
- An array contains another when each element of the second is contained in some element of the first.
- An object contains another when each key of the second exists in the first and its value contains the corresponding value.
- Other values are contained when they are equal.
- At the top level, operands of different jq kinds raise a run-time error saying they cannot have their containment checked. `true` and `false` count as different kinds. A kind mismatch below the top level yields `false`.
- `inside(b)` is `. as $x | b | contains($x)`.
- Containment deeper than 10000 raises "Containment check too deep". A nesting of exactly that corpus limit succeeds. The check must not exhaust the Python stack.

### Search

The definitions follow `sources/builtin.jq`:

```
def indices($i): if type == "array" and ($i|type) == "array" then .[$i]
  elif type == "array" then .[[$i]]
  elif type == "string" and ($i|type) == "string" then _strindices($i)
  else .[$i] end;
def index($i):   indices($i) | .[0];
def rindex($i):  indices($i) | .[-1:][0];
```

- Indexing an array with an array returns every start position at which the whole sub-array occurs, including overlapping positions. An empty sub-array returns `[]`.
- `_strindices` returns every start position of the needle, including overlapping matches, counted in codepoints. An empty needle returns `[]`.
- `_strindices` on a non-string input raises `<type> (<value>) cannot be searched, as it is not a string`. A non-string needle raises `<type> (<value>) is not a string`.
- `index` and `rindex` return `null` when there is no match.

## Programmatic Acceptance

=== AC containment-search-selection-probe ===
Intent: The containment and search corpus selector matches at least one case in the staged corpus, proved in process without running the runner.

import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r'^\[\(?"foo" \| contains|^\[contains\(|^\[\(\{foo: 12|^\{foo: \{baz|^map\(\.\[1\] as \$needle|^\[ ?\(?index\(|^indices\(|^index\(|_strindices|^\.\[:rindex'

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
selected = [case for case in cases if re.search(SELECT, case.program)]
print(f"{len(selected)} corpus cases match {SELECT}")
assert len(selected) > 0, f"selector matched no staged case: {SELECT}"
=== END AC containment-search-selection-probe ===

=== AC containment-search-corpus-slice ===
Intent: The corpus cases for containment, index searches, and _strindices pass, executed in process against the candidate without invoking the runner.
Suite: scoped
Probe: containment-search-selection-probe
Requires: executable=python3; scope=test

import os
import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r'^\[\(?"foo" \| contains|^\[contains\(|^\[\(\{foo: 12|^\{foo: \{baz|^map\(\.\[1\] as \$needle|^\[ ?\(?index\(|^indices\(|^index\(|_strindices|^\.\[:rindex'

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
selected = [case for case in cases if re.search(SELECT, case.program) and case.line not in excluded]
argv = [os.path.abspath("jq")]
results = [harness.run_case(case, argv, harness.DEFAULT_TIMEOUT) for case in selected]
tally = {status: sum(1 for r in results if r.status == status) for status in (harness.PASS, harness.FAIL, harness.ERROR)}
print(f"{tally[harness.PASS]} passed, {tally[harness.FAIL]} failed, {tally[harness.ERROR]} errored")
for r in results:
    if r.status != harness.PASS:
        print(harness._render_failure(r))
assert len(selected) > 0, f"selector matched no case: {SELECT}"
assert tally[harness.FAIL] == 0 and tally[harness.ERROR] == 0, tally
=== END AC containment-search-corpus-slice ===

=== AC containment-depth-limit ===
Intent: Self-containment succeeds at nesting depth 10000 and fails at run time at depth 10001.
Intent: The input array length sets how many times reduce wraps the value.
Requires: executable=python3; scope=test

import json
import subprocess

program = "reduce .[] as $x ([]; [.]) as $v | $v | contains($v)"
limit = 10000

within = subprocess.run(
    ["./jq", "-c", program],
    input=json.dumps([0] * limit),
    capture_output=True,
    text=True,
    timeout=30,
)
print(within.stdout)
print(within.stderr)
assert within.returncode == 0, within.returncode
assert [json.loads(line) for line in within.stdout.splitlines()] == [True]

beyond = subprocess.run(
    ["./jq", "-c", program],
    input=json.dumps([0] * (limit + 1)),
    capture_output=True,
    text=True,
    timeout=30,
)
print(beyond.stdout)
print(beyond.stderr)
assert beyond.returncode == 5, beyond.returncode
assert beyond.stdout == ""
=== END AC containment-depth-limit ===

=== AC containment-kind-mismatch ===
Intent: Containment between top-level values of different kinds fails at run time with exit 5.
Requires: executable=python3; scope=test

import subprocess

for program, text in [("contains(1)", '"a"'), ("contains(false)", "true")]:
    result = subprocess.run(
        ["./jq", "-c", program], input=text, capture_output=True, text=True, timeout=30
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 5, (program, result.returncode)
=== END AC containment-kind-mismatch ===

## User Acceptance

- None.

## Guardrails

- Count string positions in codepoints, never in bytes.
- Report overlapping matches.
- Do not modify any file under `sources/`.
