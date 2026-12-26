---
drydock_blueprint_id: e56642a2-33d0-4044-8df4-403a70de8e9e
drydock_core_id: e56642a2-33d0-4044-8df4-403a70de8e9e
---
# FEATURE: Conversion

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Convert values with `tostring`, `tonumber`, `toboolean`, `tojson`, and `fromjson`. |
| Depends On  | FEATURE-TypeBuiltins.md, FEATURE-JsonInput.md, FEATURE-JsonOutput.md |
| Provides    | — |
| Phase       | 2 |

## Purpose

Convert between strings, numbers, booleans, and JSON text through the shared codecs `jqlib.jsonin.parse_stream` and `jqlib.jsonout.dumps`.

## Behavior

| Builtin | Accepts | Result | Otherwise |
|---|---|---|---|
| `tostring` | any | a string unchanged; any other value as compact JSON | — |
| `tojson` | any | compact JSON text, strings included | — |
| `fromjson` | string holding exactly one JSON value | the decoded value | raises |
| `tonumber` | number, or numeric string | the number | `<type> (<value>) cannot be parsed as a number` |
| `toboolean` | boolean, or exactly `"true"` or `"false"` | the boolean | `<type> (<value>) cannot be parsed as a boolean` |

- Every raise is catchable, and uncaught it exits `5`. `<value>` uses the shared error dump and its truncation.
- `tostring` and `tojson` write numbers in IEEE754 double form, not as the source literal. A whole value prints without a fraction.
- `tojson` writes NaN as `null` and clamps infinities as the shared encoder does. Nesting past the print depth limit emits the encoder's `<skipped: too deep>` marker.
- `fromjson` accepts the same forms as stdin decoding, including `NaN` and infinity. Parse failures raise jq's message ending in ` (while parsing '<input>')`, matching the corpus text for line and column. A non-string input raises.
- `tonumber` accepts jq number syntax, including a leading `+` and a bare leading decimal point such as `.89`. It rejects surrounding whitespace, embedded NUL, digit separators, and empty strings. Do not rely on Python `float()` alone, which accepts whitespace and underscores.
- `map`, used by corpus cases here, comes from the prelude. Add the `sources/builtin.jq` definition if the prelude does not yet hold it.

## Programmatic Acceptance

=== AC conversion-slice-selection-probe ===
Intent: The boolean and number parsing selector matches at least one case in the staged corpus, proved in process without running the runner.

import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"toboolean|^1 \+ tonumber|tonumber catch|^\[\.\[\]\|tojson\|fromjson\]$"

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
selected = [case for case in cases if re.search(SELECT, case.program)]
print(f"{len(selected)} corpus cases match {SELECT}")
assert len(selected) > 0, f"selector matched no staged case: {SELECT}"
=== END AC conversion-slice-selection-probe ===

=== AC conversion-slice ===
Intent: The boolean and number parsing corpus cases and the JSON round trip pass, with exact error messages, executed in process against the candidate without invoking the runner.
Suite: scoped
Probe: conversion-slice-selection-probe
Requires: executable=python3; scope=test

import os
import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"toboolean|^1 \+ tonumber|tonumber catch|^\[\.\[\]\|tojson\|fromjson\]$"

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
=== END AC conversion-slice ===

=== AC conversion-fromjson-slice-selection-probe ===
Intent: The fromjson error and NaN encoding selector matches at least one case in the staged corpus, proved in process without running the runner.

import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"^try fromjson catch \.$|^tojson \| fromjson$"

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
selected = [case for case in cases if re.search(SELECT, case.program)]
print(f"{len(selected)} corpus cases match {SELECT}")
assert len(selected) > 0, f"selector matched no staged case: {SELECT}"
=== END AC conversion-fromjson-slice-selection-probe ===

=== AC conversion-fromjson-slice ===
Intent: The corpus cases for a JSON parse error message and for encoding NaN pass, executed in process against the candidate without invoking the runner.
Suite: scoped
Probe: conversion-fromjson-slice-selection-probe
Requires: executable=python3; scope=test

import os
import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"^try fromjson catch \.$|^tojson \| fromjson$"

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
=== END AC conversion-fromjson-slice ===

=== AC conversion-text-forms ===
Intent: tostring leaves strings alone, tojson encodes them, and a large literal is rendered in double form.
Requires: executable=python3; scope=test

import json
import subprocess


def run(program, stdin):
    return subprocess.run(["./jq", "-c", program], input=stdin, capture_output=True, text=True)


payload = [1, "foo", ["foo"]]
result = run("[.[]|tostring]", json.dumps(payload))
print(result.stdout, result.stderr)
assert result.returncode == 0
texts = json.loads(result.stdout)
assert texts[1] == payload[1]
assert [json.loads(texts[0]), json.loads(texts[2])] == [payload[0], payload[2]]

result = run("[.[]|tojson]", json.dumps(payload))
print(result.stdout, result.stderr)
assert result.returncode == 0
assert [json.loads(text) for text in json.loads(result.stdout)] == payload

literal = "13911860366432393"
result = run("tostring", literal)
print(result.stdout, result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == "13911860366432392"
=== END AC conversion-text-forms ===

=== AC conversion-number-syntax ===
Intent: tonumber accepts a bare decimal point and a leading plus, and skips strings padded with spaces.
Intent: Converting an array to a number raises at run time.
Requires: executable=python3; scope=test

import json
import subprocess

accepted = [".89", "+5.43"]
padded = [" 4", "5 "]
result = subprocess.run(
    ["./jq", "-c", "[.[] | tonumber?]"],
    input=json.dumps(accepted + padded),
    capture_output=True,
    text=True,
)
print(result.stdout, result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == [0.89, 5.43]

result = subprocess.run(
    ["./jq", "-c", "tonumber"], input=json.dumps([1]), capture_output=True, text=True
)
print(result.stdout, result.stderr)
assert result.returncode == 5
=== END AC conversion-number-syntax ===

## User Acceptance

- None.

## Guardrails

- Use the shared codecs. Do not add a second JSON parser or encoder.
- Stdout number literal preservation for unchanged values must stay intact.
