---
drydock_blueprint_id: 4ddb763f-d0d6-47f9-b355-961c1c425c1c
drydock_core_id: 4ddb763f-d0d6-47f9-b355-961c1c425c1c
---
# FEATURE: Date and Time Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | UTC and local time conversion, formatting and parsing builtins. |
| Depends On  | FEATURE-GeneratorControl.md |
| Provides    | jq date builtins |
| Phase       | 1 |

## Purpose

Add `now`, `gmtime`, `localtime`, `mktime`, `strftime`, `strflocaltime`, `strptime`, `fromdate`, `todate`, `fromdateiso8601` and `todateiso8601`. The last four follow the definitions in `sources/builtin.jq`.

## Broken-down time

The array is `[year, month (0-based), day, hour, minute, second, weekday (0 = Sunday), day of year (0-based)]`. The second keeps any fraction of the source timestamp. An input array shorter than eight elements is filled with zeros.

## Operations

| Builtin | Behavior |
|---|---|
| `now` | Current seconds since the Unix epoch |
| `gmtime`, `localtime` | Number to broken-down time, in UTC or in the zone given by `TZ` |
| `mktime` | Broken-down time to UTC epoch seconds, dropping any fraction; out-of-range fields carry into larger units |
| `strftime(f)`, `strflocaltime(f)` | Format a number or broken-down time, in UTC or local time |
| `strptime(f)` | Parse a string into broken-down time, computing weekday and day of year; only trailing whitespace may remain |

- Day and month names are English. The program never changes `LC_TIME`.
- UTC operations never depend on the host timezone. This includes `%s`, `%z` and `%Z` in `strftime`, which give UTC epoch seconds, `+0000` and `GMT`.

## Errors

All are catchable.

| Condition | Message |
|---|---|
| `gmtime` or `localtime` on a non-number | `gmtime() requires numeric inputs`, `localtime() requires numeric inputs` |
| `mktime` on a non-array | `mktime requires array inputs` |
| `mktime` with a non-numeric field | `mktime requires parsed datetime inputs` |
| `strftime` or `strflocaltime` format is not a string | `strftime/1 requires a string format`, `strflocaltime/1 requires a string format` |
| Their input is neither a number nor a numeric broken-down time | `strftime/1 requires parsed datetime inputs`, `strflocaltime/1 requires parsed datetime inputs` |
| `strptime` with a non-string input or format | `strptime/1 requires string inputs` |
| Text does not match the format | `date "<text>" does not match format "<format>"` |

## Performance

The corpus runs about 24,000 parse and format round trips in one case. It must finish well within the harness's per-case timeout.

## Programmatic Acceptance

=== AC dates-corpus ===
Intent: The corpus date cases pass, including invalid inputs, short arrays and weekday and day-of-year computation.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'mktime|gmtime|strftime|strptime|strflocaltime\(("%|\{)'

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

=== AC dates-zones-and-iso ===
Intent: UTC results ignore TZ, local results follow it, and the ISO 8601 builtins round-trip. A fixed five hour offset needs no zone database.

import datetime
import json
import os
import subprocess
import sys


def run(program, payload):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env={**os.environ, "TZ": "EST5"},
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return json.loads(result.stdout)


def broken(moment):
    return [moment.year, moment.month - 1, moment.day, moment.hour, moment.minute, moment.second,
            (moment.weekday() + 1) % 7, moment.timetuple().tm_yday - 1]


stamp = 1425599507
utc = datetime.datetime.fromtimestamp(stamp, datetime.timezone.utc)
local = utc.astimezone(datetime.timezone(datetime.timedelta(hours=-5)))
assert run("gmtime", stamp) == broken(utc)
assert run("localtime", stamp) == broken(local)
assert run("gmtime | mktime", stamp) == stamp
assert run('strftime("%H") | tonumber? // .', stamp) is not None
assert int(run('strftime("%H")', stamp)) == utc.hour
assert int(run('strflocaltime("%H")', stamp)) == local.hour
assert int(run('strftime("%s")', stamp)) == stamp
iso = utc.strftime("%Y-%m-%dT%H:%M:%SZ")
assert run("todate", stamp) == iso
assert run("todateiso8601", stamp) == iso
assert run("fromdate", iso) == stamp
assert run("fromdateiso8601", iso) == stamp
=== END AC dates-zones-and-iso ===

=== AC dates-now-and-mismatch ===
Intent: now returns the current epoch time, and unparseable date text is a runtime error.

import json
import subprocess
import sys
import time

before = time.time()
current = subprocess.run(["./jq", "-c", "now"], input="null", capture_output=True, text=True)
after = time.time()
print(current.stdout)
print(current.stderr, file=sys.stderr)
assert current.returncode == 0, current.returncode
assert before - 1 <= json.loads(current.stdout) <= after + 1

bad = subprocess.run(["./jq", "-c", "fromdate"], input=json.dumps("nonsense"), capture_output=True, text=True)
print(bad.stdout)
print(bad.stderr, file=sys.stderr)
assert bad.returncode == 5, bad.returncode
=== END AC dates-now-and-mismatch ===

## User Acceptance

- None.

## Guardrails

- Do not call `locale.setlocale` for `LC_TIME`.
- Use only the Python standard library.
- Do not modify any file under `sources/`.
