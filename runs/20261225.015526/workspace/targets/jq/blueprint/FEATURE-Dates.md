---
drydock_blueprint_id: 95b2b7d3-a210-4c4e-ac59-08c3e0f2956a
drydock_core_id: 95b2b7d3-a210-4c4e-ac59-08c3e0f2956a
---
# FEATURE: Dates and Times

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Date parsing, formatting and conversion builtins. |
| Depends On  | FEATURE-EarlyExit.md, FEATURE-Sequences.md, FEATURE-Formats.md |
| Provides    | jq-date-builtins |
| Phase       | 1 |

## Purpose

Provide `now`, `gmtime`, `localtime`, `mktime`, `strptime`, `strftime`, `strflocaltime`, `fromdate`, `todate`, `fromdateiso8601` and `todateiso8601`.

## Behavior

### Broken-down time

An array `[year, month, day, hour, minute, second, weekday, yearday]`. Month starts at 0, day at 1, weekday at 0 for Sunday, and yearday at 0.

### Conversions

- `now` is the current Unix time in seconds, with fraction.
- `gmtime` converts seconds to broken-down UTC and keeps the fraction in the seconds field. `localtime` does the same in the local time zone. A non-number raises.
- `mktime` reads broken-down time as UTC and returns seconds. Missing trailing fields are zero, out-of-range fields normalize, and weekday and yearday are ignored.
- `strptime(fmt)` parses a string to broken-down time with weekday and yearday computed.
- `strftime(fmt)` formats seconds or broken-down time as UTC. `strflocaltime(fmt)` uses local time for a number input. Names use the C locale.
- The `fromdate` and `todate` family is defined as in `sources/builtin.jq`.

### Errors

These are catchable runtime errors with these messages:

| Condition | Message |
|-----------|---------|
| `strftime` input is not a number or a numeric array | `strftime/1 requires parsed datetime inputs` |
| `strflocaltime` input is not a number or a numeric array | `strflocaltime/1 requires parsed datetime inputs` |
| `mktime` input is not a numeric array | `mktime requires parsed datetime inputs` |
| `strftime` format is not a string | `strftime/1 requires a string format` |
| `strflocaltime` format is not a string | `strflocaltime/1 requires a string format` |
| `strptime` input or format is not a string | `strptime/1 requires string inputs and arguments` |
| `strptime` input does not match | `date "<input>" does not match format "<format>"` |

### Performance

The corpus loop that round-trips about 24,000 dates must finish well within the harness timeout of 10 seconds per case. Keep the date operations native.

## Tests

The project test suite covers negative and fractional times, field normalization and a non-UTC time zone.

## Programmatic Acceptance

=== AC dates-corpus ===
Intent: The corpus date cases pass, including invalid inputs and the long day-by-day loop.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"strftime|strflocaltime|strptime|mktime|gmtime"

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
=== END AC dates-corpus ===

=== AC dates-iso8601 ===
Intent: The ISO 8601 builtins convert the manual's timestamp to seconds and back.

import json
import subprocess
import sys

stamp = "2015-03-05T23:51:47Z"
program = "fromdate, fromdateiso8601, (fromdate | todate), (fromdate | todateiso8601)"
result = subprocess.run(
    ["./jq", "-c", program], input=json.dumps(stamp), capture_output=True, text=True
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
rows = [json.loads(line) for line in result.stdout.split("\n") if line]
assert rows == [1425599507, 1425599507, stamp, stamp], rows
=== END AC dates-iso8601 ===

=== AC dates-local-and-now ===
Intent: Local-time builtins honor the TZ variable, gmtime stays in UTC, and now is the current time.

import json
import os
import subprocess
import sys
import time

program = '[localtime, gmtime, strflocaltime("%H")], now'
before = time.time()
result = subprocess.run(
    ["./jq", "-c", program],
    input="0",
    capture_output=True,
    text=True,
    env={**os.environ, "TZ": "XYZ-2"},
)
after = time.time()
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
fields, current = [json.loads(line) for line in result.stdout.split("\n") if line]
local, utc, hour = fields
assert local == [1970, 0, 1, 2, 0, 0, 4, 0], local
assert utc == [1970, 0, 1, 0, 0, 0, 4, 0], utc
assert hour == "02"
assert before - 1 <= current <= after + 1
=== END AC dates-local-and-now ===

=== AC dates-errors ===
Intent: Unparseable text and wrongly typed inputs are runtime errors.

import subprocess
import sys

cases = [
    ('strptime("%Y")', '"x"'),
    ('strptime("%Y")', "0"),
    ("fromdate", '"nope"'),
    ("gmtime", '"a"'),
    ("mktime", '"2015"'),
]
for program, stdin in cases:
    result = subprocess.run(["./jq", "-c", program], input=stdin, capture_output=True, text=True)
    print(program, stdin, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 5, (program, stdin)
=== END AC dates-errors ===

## User Acceptance

- None.

## Guardrails

- UTC applies everywhere except `localtime` and `strflocaltime`.
- Do not change the process locale or time zone.
- Use only the Python standard library.
