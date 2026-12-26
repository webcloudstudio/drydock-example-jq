---
drydock_blueprint_id: 3b5c3f29-fe01-4611-b541-05a1b5b71fac
drydock_core_id: 3b5c3f29-fe01-4611-b541-05a1b5b71fac
---
# FEATURE: Array and Object Construction

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Construct arrays and objects with generator keys and values. |

## Purpose

Evaluate the `array` and `object` AST nodes as described under "Array construction" and "Object Construction" in `sources/jq-manual.txt`.

## Arrays

`[f]` yields exactly one array holding every output of `f` in order. `[]` yields the empty array. If `f` raises, no array is produced and the error propagates.

## Objects

- The result is the cartesian product over every key stream and value stream. Pairs are evaluated left to right, key before value, so an earlier pair varies slowest.
- Every key and value filter receives the input of the whole construction.
- A stream with no outputs yields no object.
- A key that is not a string raises a run-time error such as `Cannot use number (0) as object key`.
- Keys keep insertion order. A later duplicate overwrites the value and keeps the key's first position.
- Entries that read fields from the input (`{a}`, `{"a"}`) are completed by FEATURE-Indexing.md. For them, one key output serves both as the key and as the field read.

## Programmatic Acceptance

=== AC construction-collect ===
Intent: Arrays collect every output, and objects take the cartesian product with earlier pairs slowest.

import sys

sys.path.insert(0, ".")
from jqlib.interp import run

assert list(run("[1, (2, 3), empty]", None)) == [[1, 2, 3]]
assert list(run("[empty]", None)) == [[]]

pairs = [(a, b) for a in (1, 2) for b in (3, 4)]
out = list(run("{a: (1, 2), b: (3, 4)}", None))
assert out == [{"a": a, "b": b} for a, b in pairs], out

assert list(run('{("a", "b"): 1}', None)) == [{"a": 1}, {"b": 1}]
assert list(run("{a: empty, b: 1}", None)) == []
=== END AC construction-collect ===

=== AC construction-keys ===
Intent: Keys keep insertion order, duplicates overwrite in place, and a non-string key raises.

import sys

sys.path.insert(0, ".")
from jqlib.errors import JqCompileError
from jqlib.interp import run

out = list(run("{b: 1, a: 2, b: 3}", None))
assert out == [{"b": 3, "a": 2}], out
assert list(out[0]) == ["b", "a"], out

try:
    produced = list(run("{(.): 1}", 0))
except JqCompileError:
    raise AssertionError("a key known only at run time must not fail compilation")
except Exception:
    pass
else:
    raise AssertionError(produced)
=== END AC construction-keys ===

=== AC construction-selection-probe ===
Intent: The construction corpus selector matches at least one case in the staged corpus, proved in process without running the runner.

import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"^(\[\]|\{\}|\[\.\]|\[\[2\]\]|\[\{\}\]|\{a: 1\})$"

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
selected = [case for case in cases if re.search(SELECT, case.program)]
print(f"{len(selected)} corpus cases match {SELECT}")
assert len(selected) > 0, f"selector matched no staged case: {SELECT}"
=== END AC construction-selection-probe ===

=== AC construction-corpus ===
Intent: The corpus construction cases built from literals and identity pass through the executable, executed in process against the candidate without invoking the runner.
Suite: scoped
Probe: construction-selection-probe

import os
import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"^(\[\]|\{\}|\[\.\]|\[\[2\]\]|\[\{\}\]|\{a: 1\})$"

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
=== END AC construction-corpus ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering and multiplicity in every constructed value.
- Constructed values are immutable to later filters; never mutate a value already yielded.
