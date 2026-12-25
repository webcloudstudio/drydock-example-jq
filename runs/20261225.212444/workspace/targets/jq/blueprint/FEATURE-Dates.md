# FEATURE: Dates

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Parse, format and convert dates and broken-down times. |
| Depends On  | FEATURE-Conversion.md |
| Provides    | date-builtins |
| Phase       | 2 |

## Purpose

Provide `now`, `gmtime`, `localtime`, `mktime`, `strptime/1`, `strftime/1`, `strflocaltime/1`, `fromdate`, `todate`, `fromdateiso8601` and `todateiso8601`.

## Behavior

- Broken-down time is `[year, month, day, hour, minute, second, weekday, yearday]`. Month is 0 to 11, weekday counts from Sunday as 0, and yearday is 0-based. Python's Monday-based weekday and 1-based yearday must be converted.
- `gmtime` converts epoch seconds to UTC broken-down time and keeps the fraction in the seconds field.
- `localtime` does the same in the local timezone.
- `mktime` reads broken-down time as UTC and returns epoch seconds. It never depends on the local timezone.
- Short input arrays are completed with zeros, and weekday and yearday are derived from the date.
- `strptime(fmt)` parses a string into broken-down time.
- `strftime(fmt)` accepts epoch seconds or broken-down time and formats in UTC. `strflocaltime(fmt)` formats in local time. An empty format gives an empty string.
- Names such as `%A` and `%B` are the C locale names. Do not call `locale.setlocale`.
- `fromdateiso8601` is `strptime("%Y-%m-%dT%H:%M:%SZ")|mktime`, `todateiso8601` is `strftime("%Y-%m-%dT%H:%M:%SZ")`, and `fromdate` and `todate` alias them, as in `sources/builtin.jq`.
- `now` returns the current epoch seconds as a number.
- One corpus case performs about 24,000 conversions and must finish within the harness timeout of 10 seconds. Keep each conversion cheap.

### Errors

| Condition | Message |
|---|---|
| `strftime` input is not a number or numeric broken-down array | `strftime/1 requires parsed datetime inputs` |
| `strflocaltime` input is not a number or numeric broken-down array | `strflocaltime/1 requires parsed datetime inputs` |
| `mktime` input is not a numeric broken-down array | `mktime requires parsed datetime inputs` |
| `strftime` format is not a string | `strftime/1 requires a string format` |
| `strflocaltime` format is not a string | `strflocaltime/1 requires a string format` |
| `strptime` input does not match the format | `date "<input>" does not match format "<fmt>"` |

All are catchable runtime errors. Out-of-range values that Python cannot represent also raise a catchable error, never a traceback.

## Programmatic Acceptance

=== AC dates-corpus ===
Intent: The corpus date cases pass, including error texts and the long conversion loop.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"strftime|strptime|mktime|gmtime|strflocaltime"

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
=== END AC dates-corpus ===

=== AC dates-iso-and-zone ===
Intent: ISO 8601 conversion round-trips, now is current, and only the local builtins follow the timezone, shown with a fixed UTC+9 zone.
Suite: scoped

import json
import os
import subprocess
import sys
import time


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=30,
        env={**os.environ, "TZ": "XXX-09"},
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


stamp = "2015-03-05T23:51:47Z"
epoch = 1425599507
assert run("fromdate", stamp) == [epoch]
assert run("fromdateiso8601", stamp) == [epoch]
assert run("todate", epoch) == [stamp]
assert run("todateiso8601", epoch) == [stamp]
assert run("gmtime | mktime", epoch) == [epoch]

assert run("gmtime", 0) == [[1970, 0, 1, 0, 0, 0, 4, 0]]
offset_hours = 9
assert run("localtime", 0) == [[1970, 0, 1, offset_hours, 0, 0, 4, 0]]
assert run('strflocaltime("%H") | tonumber', 0) == [offset_hours]

before = time.time()
current = run("now", None)[0]
after = time.time()
assert before - 1 <= current <= after + 1, (before, current, after)
=== END AC dates-iso-and-zone ===

## User Acceptance

- None.

## Guardrails

- UTC conversions must not depend on the local timezone.
- Use only the Python standard library.
- Do not modify any file under `sources/`.
