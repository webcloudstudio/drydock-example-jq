---
drydock_blueprint_id: 315accdd-618b-4f9a-bafd-c8123cf2f23b
drydock_core_id: 315accdd-618b-4f9a-bafd-c8123cf2f23b
---
# FEATURE: Date and Time Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Date parsing, formatting and broken-down time conversions. |

## Purpose

Implement `now`, `gmtime`, `localtime`, `mktime`, `strftime`, `strflocaltime`, `strptime`, `fromdate`, `fromdateiso8601`, `todate` and `todateiso8601`.

## Broken-down time

The array is `[year, month, mday, hour, minute, second, weekday, yearday]`. Month is zero-based, mday is one-based, weekday counts from Sunday as `0`, and yearday is zero-based.

- `gmtime` takes seconds since the epoch and yields UTC. `localtime` does the same in the local zone, honoring `TZ`. Fractional seconds stay in the seconds element, so `1425599507.25 | gmtime[5]` is `47.25`. Negative epochs work.
- `mktime` takes a broken-down array, interprets it as UTC and yields seconds. Missing trailing elements count as zero. Weekday and yearday in the input are ignored.
- `strftime(fmt)` and `strflocaltime(fmt)` accept a number (converted as by `gmtime` or `localtime`) or a broken-down array. Short arrays are padded with zeros. Weekday and yearday are derived from the date.
- `strptime(fmt)` parses a string into the full array, with weekday and yearday computed. It supports at least `%Y %m %d %H %M %S %j %y %b %B %a %A %T %Z %%` and literal characters.
- `fromdate`, `todate` and the ISO 8601 forms follow `sources/builtin.jq` with `"%Y-%m-%dT%H:%M:%SZ"`.
- `now` yields the current time as a number of seconds.
- Day and month names are English whatever the host locale is.

## Errors

All are catchable runtime errors.

| Condition | Message |
|---|---|
| `strftime` input is not a number or a numeric time array | `strftime/1 requires parsed datetime inputs` |
| `strflocaltime` input is invalid | `strflocaltime/1 requires parsed datetime inputs` |
| `strftime` format is not a string | `strftime/1 requires a string format` |
| `strflocaltime` format is not a string | `strflocaltime/1 requires a string format` |
| `mktime` input is not a numeric time array | `mktime requires parsed datetime inputs` |
| `strptime` input or format is not a string | `strptime/1 requires string inputs and arguments` |
| `strptime` input does not match | `date "<input>" does not match format "<format>"` |
| `gmtime` input is not a number | `gmtime() requires numeric inputs` |
| `localtime` input is not a number | `localtime() requires numeric inputs` |

An empty format yields an empty string. A year or epoch outside the representable range raises a runtime error and never a traceback.

One supplied case converts about 24,000 dates in a single program. It must finish within the runner's 10 second limit.

## Programmatic Acceptance

=== AC dates-corpus ===
Intent: gmtime, strptime, strftime and mktime produce the documented broken-down arrays and round-trip a date.

import calendar
import json
import subprocess
import sys


def run(program, text):
    result = subprocess.run(
        ["./jq", "-c", program], input=text, capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


result = run("gmtime", "0\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == [1970, 0, 1, 0, 0, 0, 4, 0], result.stdout

result = run("1425599507.25 | gmtime[5]", "null\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == 47.25, result.stdout

result = run('strptime("%Y-%m-%d")', json.dumps("2015-03-05") + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == [2015, 2, 5, 0, 0, 0, 4, 63], result.stdout

result = run('strptime("%Y-%m-%d") | mktime', json.dumps("2015-03-05") + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == calendar.timegm((2015, 3, 5, 0, 0, 0)), result.stdout

result = run('strftime("%Y-%m-%d")', "0\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == "1970-01-01", result.stdout
=== END AC dates-corpus ===

=== AC dates-iso-roundtrip ===
Intent: The ISO 8601 builtins convert one timestamp both ways, and now reports the current time.
Suite: scoped

import json
import subprocess
import sys
import time
from datetime import datetime, timezone

epoch = 1000000000
text = datetime.fromtimestamp(epoch, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
program = "todate, todateiso8601, (todate | fromdate), (todate | fromdateiso8601)"
result = subprocess.run(["./jq", "-c", program], input=f"{epoch}\n", capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
values = [json.loads(line) for line in result.stdout.splitlines()]
assert values == [text, text, epoch, epoch], values

before = time.time()
current = subprocess.run(["./jq", "-c", "now"], input="null\n", capture_output=True, text=True)
after = time.time()
print(current.stderr, file=sys.stderr)
assert current.returncode == 0, current.returncode
value = json.loads(current.stdout)
assert before - 1 <= value <= after + 1, (before, value, after)
=== END AC dates-iso-roundtrip ===

=== AC dates-zone-and-locale ===
Intent: localtime honors TZ, and day and month names stay English under a non-English locale setting.
Suite: scoped

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

epoch = 1425599507
offset_hours = 5
local = datetime.fromtimestamp(epoch, tz=timezone(timedelta(hours=-offset_hours)))
utc = datetime.fromtimestamp(epoch, tz=timezone.utc)
fmt = "%A %B"
program = f'(localtime | .[3]), (strflocaltime("%H")), strftime("{fmt}")'
env = {**os.environ, "TZ": f"EST+{offset_hours}", "LC_ALL": "fr_FR.UTF-8"}
result = subprocess.run(["./jq", "-c", program], input=f"{epoch}\n", capture_output=True, text=True, env=env)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
values = [json.loads(line) for line in result.stdout.splitlines()]
assert values == [local.hour, local.strftime("%H"), utc.strftime(fmt)], values
=== END AC dates-zone-and-locale ===

=== AC dates-invalid-input ===
Intent: A string that does not match the strptime format raises a runtime error that try can catch.
Suite: scoped

import json
import subprocess
import sys

program = 'strptime("%Y-%m-%d")'
payload = json.dumps("not a date") + "\n"
failed = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True)
print(failed.stderr, file=sys.stderr)
assert failed.returncode == 5, failed.returncode

marker = 3
caught = subprocess.run(["./jq", "-c", f"try {program} catch {marker}"], input=payload, capture_output=True, text=True)
print(caught.stderr, file=sys.stderr)
assert caught.returncode == 0, caught.returncode
assert json.loads(caught.stdout) == marker, caught.stdout
=== END AC dates-invalid-input ===

## User Acceptance

- None.

## Guardrails

- Use only the standard library.
- Do not call `locale.setlocale` with the host locale.
- No date input may end in a Python traceback or exit `1`.
