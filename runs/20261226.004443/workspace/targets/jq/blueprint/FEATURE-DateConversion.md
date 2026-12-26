---
drydock_blueprint_id: e67eafb6-8cb5-492b-bbd5-ad1ef4192d1b
drydock_core_id: e67eafb6-8cb5-492b-bbd5-ad1ef4192d1b
---
# FEATURE: Date Conversion

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide now, gmtime, localtime, and mktime over jq broken-down time. |

## Purpose

Convert between seconds since the Unix epoch and the broken-down time arrays that the date builtins exchange.

## Interface

`jqlib.dates` owns time conversion. Its `broken_down` operation turns epoch seconds into a broken-down time array, in UTC or in the local timezone. Date formatting and parsing reuse it.

Broken-down time is an array of eight numbers:

| Position | Meaning |
|---|---|
| 0 | Year |
| 1 | Month, zero-based |
| 2 | Day of month, one-based |
| 3 | Hour |
| 4 | Minute |
| 5 | Second, including any fraction |
| 6 | Day of week, Sunday is 0 |
| 7 | Day of year, zero-based |

## Behavior

- `now` produces the current time as seconds since the epoch, with fraction.
- `gmtime` takes a number and produces broken-down UTC time. The fraction of a second stays in position 5.
- `localtime` does the same in the local timezone.
- `gmtime` and `localtime` raise a catchable run-time error for a non-number input or a time outside the supported range, including NaN and infinity.
- `mktime` takes a broken-down time array, treats it as UTC, and produces epoch seconds.
  - A short array is accepted. Missing components are zero.
  - Out-of-range month and day values carry into the neighbouring year or month.
  - Positions 6 and 7 are ignored.
  - An input that is not an array, or that holds a non-number in a used position, raises `mktime requires parsed datetime inputs`.
- UTC results do not depend on the host timezone or locale.

## Programmatic Acceptance

=== AC date-conversion-selection-probe ===
Intent: The gmtime and mktime selector matches at least one case in the staged corpus, proved in process without running the runner.

import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"gmtime|^mktime$|^try mktime"

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
selected = [case for case in cases if re.search(SELECT, case.program)]
print(f"{len(selected)} corpus cases match {SELECT}")
assert len(selected) > 0, f"selector matched no staged case: {SELECT}"
=== END AC date-conversion-selection-probe ===

=== AC date-conversion-corpus ===
Intent: The corpus cases for gmtime and mktime pass, including fractional seconds and invalid input, executed in process against the candidate without invoking the runner.
Suite: scoped
Probe: date-conversion-selection-probe

import os
import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"gmtime|^mktime$|^try mktime"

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
=== END AC date-conversion-corpus ===

=== AC date-conversion-zones ===
Intent: gmtime ignores the host timezone, localtime follows it, and now tracks the system clock.

import json
import os
import subprocess
import sys
import time


def run(program, zone):
    result = subprocess.run(
        ["./jq", "-c", program],
        input="null\n",
        capture_output=True,
        text=True,
        timeout=10,
        env={**os.environ, "TZ": zone},
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


epoch = [1970, 0, 1, 0, 0, 0, 4, 0]
assert run("0 | gmtime", "XXX-05") == [epoch]
assert run("0 | localtime", "UTC0") == [epoch]
assert run("0 | localtime | .[3]", "XXX-05") == [5]

stamp = 1425599507
assert run("1425599507 | gmtime | mktime", "XXX-05") == [stamp]

before = time.time()
values = run("now", "UTC0")
after = time.time()
assert len(values) == 1
assert before - 1 <= values[0] <= after + 1, values
=== END AC date-conversion-zones ===

## User Acceptance

- None.

## Guardrails

- Use only the Python standard library.
- Do not let the host locale or timezone change the result of `gmtime` or `mktime`.
- No Python traceback reaches stderr for any time value.
