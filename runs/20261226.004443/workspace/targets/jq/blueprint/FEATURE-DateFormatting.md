---
drydock_blueprint_id: f7b51f39-6c54-4a3d-97d3-d4555c99e7d7
drydock_core_id: f7b51f39-6c54-4a3d-97d3-d4555c99e7d7
---
# FEATURE: Date Formatting

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide strptime, strftime, strflocaltime, and the ISO 8601 date builtins. |

## Purpose

Format and parse times, using the broken-down time array and the `jqlib.dates` module defined by date conversion.

## Behavior

### strftime and strflocaltime

- `strftime(fmt)` formats in UTC. `strflocaltime(fmt)` formats in the local timezone.
- The input is either epoch seconds or a broken-down time array.
  - A number is first converted with `broken_down`, in UTC or local time to match the builtin.
  - A short array is padded with zeros.
- An input that is not a number or an array of numbers raises `strftime/1 requires parsed datetime inputs`, or `strflocaltime/1 requires parsed datetime inputs`.
- A format that is not a string raises `strftime/1 requires a string format`, or `strflocaltime/1 requires a string format`.
- An empty format produces an empty string.
- A format that is a generator produces one result per format value.
- Day and month names are English and do not depend on the host locale.

### strptime

- `strptime(fmt)` parses a string input and produces the eight-element broken-down time, with weekday and day of year computed.
- A non-string input or format, or text that does not match the format, raises a catchable run-time error.
- The corpus loop of about 24000 iterations of `strptime`, `mktime`, and `strftime` must finish within the harness per-case timeout of 10 seconds. Keep per-call overhead low.

### ISO 8601 builtins

These follow `sources/builtin.jq`:

| Builtin | Definition |
|---|---|
| `fromdateiso8601` | `strptime("%Y-%m-%dT%H:%M:%SZ") \| mktime` |
| `todateiso8601` | `strftime("%Y-%m-%dT%H:%M:%SZ")` |
| `fromdate` | `fromdateiso8601` |
| `todate` | `todateiso8601` |

## Programmatic Acceptance

=== AC date-formatting-corpus ===
Intent: The corpus cases for strftime, strptime, and strflocaltime pass, including the long day-by-day loop.
Suite: scoped
Probe: in-process selection count over sources/jq.test before the selected cases run
Probe Count: json

import json
import os
import re
import sys

SELECT = r"strftime|strptime|strflocaltime"

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
import run_conformance as harness

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
probe = [case for case in cases if re.search(SELECT, case.program)]
print(json.dumps({"selector": SELECT, "matched": len(probe)}))
assert len(probe) > 0, f"probe: selector matched no case: {SELECT}"

selected = [case for case in probe if case.line not in excluded]
jq_argv = [os.path.abspath("jq")]
results = [harness.run_case(case, jq_argv, harness.DEFAULT_TIMEOUT) for case in selected]
tally = {
    status: sum(1 for r in results if r.status == status)
    for status in (harness.PASS, harness.FAIL, harness.ERROR, harness.SKIP)
}
print(json.dumps(tally))
for r in results:
    if r.status != harness.PASS:
        print(r.status, r.case.line, r.case.program, r.detail, file=sys.stderr)
assert len(results) > 0, f"selector matched no runnable case: {SELECT}"
assert tally[harness.FAIL] == 0 and tally[harness.ERROR] == 0, tally
=== END AC date-formatting-corpus ===

=== AC date-formatting-iso8601 ===
Intent: The ISO 8601 builtins convert between a timestamp string and epoch seconds in both directions.
Intent: UTC formatting is unaffected by the host timezone and locale.

import json
import os
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value) + "\n",
        capture_output=True,
        text=True,
        timeout=10,
        env={**os.environ, "TZ": "XXX-05", "LC_ALL": "de_DE.UTF-8"},
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


stamp = "2015-03-05T23:51:47Z"
seconds = 1425599507
assert run("fromdate, fromdateiso8601", stamp) == [seconds, seconds]
assert run("todate, todateiso8601", seconds) == [stamp, stamp]
assert run('strftime("%A")', 0) == ["Thursday"]
=== END AC date-formatting-iso8601 ===

## User Acceptance

- None.

## Guardrails

- Preserve the corpus error messages exactly, because programs catch and compare them.
- Use only the Python standard library and never change the process locale to a host locale.
- No Python traceback reaches stderr for any input or format.
