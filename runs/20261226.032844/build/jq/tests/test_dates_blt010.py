"""BLT-010: date parsing, formatting and broken-down time builtins.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises. Zone and locale checks run the executable, since they depend on the process
environment at start-up.
"""

from __future__ import annotations

import calendar
import json
import os
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import compile_program

JQ = Path(__file__).resolve().parents[1] / "jq"


def outputs(program: str, value: Any = None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value: Any = None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


def run_cli(program: str, text: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(JQ), "-c", program], input=text, capture_output=True, text=True, env=env
    )


# --------------------------------------------------------------------------------------------
# Acceptance assertions (AC dates-corpus, AC dates-iso-roundtrip, AC dates-zone-and-locale,
# AC dates-invalid-input)
# --------------------------------------------------------------------------------------------


def test_gmtime_of_zero_is_the_epoch():
    assert outputs("gmtime", 0) == [[1970, 0, 1, 0, 0, 0, 4, 0]]


def test_gmtime_keeps_the_fraction_in_the_seconds_element():
    assert outputs("1425599507.25 | gmtime[5]", None) == [47.25]


def test_strptime_gives_the_full_broken_down_array():
    assert outputs('strptime("%Y-%m-%d")', "2015-03-05") == [[2015, 2, 5, 0, 0, 0, 4, 63]]


def test_strptime_then_mktime_matches_calendar_timegm():
    expected = calendar.timegm((2015, 3, 5, 0, 0, 0))
    assert outputs('strptime("%Y-%m-%d") | mktime', "2015-03-05") == [expected]


def test_strftime_of_zero_is_the_epoch_date():
    assert outputs('strftime("%Y-%m-%d")', 0) == ["1970-01-01"]


def test_iso_forms_round_trip_one_timestamp():
    epoch = 1000000000
    text = datetime.fromtimestamp(epoch, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    program = "todate, todateiso8601, (todate | fromdate), (todate | fromdateiso8601)"
    assert outputs(program, epoch) == [text, text, epoch, epoch]


def test_now_is_the_current_time_in_seconds():
    before = time.time()
    value = outputs("now", None)[0]
    after = time.time()
    assert before - 1 <= value <= after + 1


def test_scoped_strptime_failure_exits_five_and_try_catches_it():
    failed = run_cli('strptime("%Y-%m-%d")', '"not a date"\n')
    assert failed.returncode == 5
    caught = run_cli('try strptime("%Y-%m-%d") catch 3', '"not a date"\n')
    assert caught.returncode == 0
    assert json.loads(caught.stdout) == 3


def test_localtime_honours_tz_and_english_names_survive_a_french_locale():
    epoch = 1425599507
    offset_hours = 5
    local = datetime.fromtimestamp(epoch, tz=timezone(timedelta(hours=-offset_hours)))
    utc = datetime.fromtimestamp(epoch, tz=timezone.utc)
    program = '(localtime | .[3]), (strflocaltime("%H")), strftime("%A %B")'
    env = {**os.environ, "TZ": f"EST+{offset_hours}", "LC_ALL": "fr_FR.UTF-8"}
    result = run_cli(program, f"{epoch}\n", env=env)
    assert result.returncode == 0
    values = [json.loads(line) for line in result.stdout.splitlines()]
    assert values == [local.hour, local.strftime("%H"), utc.strftime("%A %B")]


# --------------------------------------------------------------------------------------------
# gmtime, localtime and mktime
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "epoch, expected",
    [
        (951782400, [2000, 1, 29, 0, 0, 0, 2, 59]),  # leap day in a 400-year leap century
        (-1, [1969, 11, 31, 23, 59, 59, 3, 364]),
        (86399, [1970, 0, 1, 23, 59, 59, 4, 0]),
    ],
)
def test_gmtime_of_selected_epochs(epoch, expected):
    assert outputs("gmtime", epoch) == [expected]


def test_gmtime_of_a_non_number_raises():
    assert error_value("gmtime", "x") == "gmtime() requires numeric inputs"


def test_localtime_of_a_non_number_raises():
    assert error_value("localtime", "x") == "localtime() requires numeric inputs"


def test_mktime_fills_missing_trailing_fields_with_zero():
    assert outputs("mktime", [1970, 0, 2]) == [86400]


def test_mktime_ignores_weekday_and_yearday():
    assert outputs("mktime", [1970, 0, 1, 0, 0, 0, 5, 200]) == [0]


def test_mktime_of_a_non_array_raises():
    assert error_value("mktime", "x") == "mktime requires parsed datetime inputs"


def test_mktime_of_a_non_numeric_array_raises():
    assert error_value("mktime", ["x"]) == "mktime requires parsed datetime inputs"


def test_mktime_normalises_month_overflow():
    assert outputs("mktime", [1970, 12, 1]) == [outputs("mktime", [1971, 0, 1])[0]]


def test_gmtime_then_mktime_round_trips_an_integer_epoch():
    assert outputs("gmtime | mktime", 1234567890) == [1234567890]


# --------------------------------------------------------------------------------------------
# strftime and strflocaltime
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "fmt, expected",
    [
        ("%a %A %b %B", "Thu Thursday Jan January"),
        ("%d %e %j %m %y %Y", "01  1 001 01 70 1970"),
        ("%H %I %M %S %p", "00 12 00 00 AM"),
        ("%F %T %D %R", "1970-01-01 00:00:00 01/01/70 00:00"),
        ("%u %w %C %%", "4 4 19 %"),
        ("%s", "0"),
        ("%Z %z", "UTC +0000"),
        ("", ""),
    ],
)
def test_strftime_expands_each_conversion_in_english(fmt, expected):
    assert outputs(f"strftime({fmt!r})".replace("'", '"'), 0) == [expected]


def test_strftime_accepts_a_broken_down_array():
    assert outputs('strftime("%Y-%m-%dT%H:%M:%SZ")', [2015, 2, 5, 23, 51, 47, 4, 63]) == [
        "2015-03-05T23:51:47Z"
    ]


def test_strftime_pads_a_short_array_with_zeros():
    assert outputs('strftime("%Y-%m-%d")', [2015]) == ["2015-01-00"]


def test_strftime_with_a_non_numeric_input_raises():
    assert error_value('strftime("%Y")', "x") == "strftime/1 requires parsed datetime inputs"


def test_strftime_with_a_non_string_format_raises():
    assert error_value("strftime(1)", 0) == "strftime/1 requires a string format"


def test_strflocaltime_with_a_non_string_format_raises():
    assert error_value("strflocaltime(1)", 0) == "strflocaltime/1 requires a string format"


def test_strflocaltime_with_a_non_numeric_input_raises():
    assert error_value('strflocaltime("%Y")', "x") == "strflocaltime/1 requires parsed datetime inputs"


def test_strftime_of_a_fractional_second_truncates_it():
    assert outputs('strftime("%S")', 59.9) == ["59"]


def test_strftime_of_a_negative_epoch():
    assert outputs('strftime("%Y-%m-%d %H:%M:%S")', -1) == ["1969-12-31 23:59:59"]


def test_strftime_of_an_epoch_beyond_the_representable_range_raises_a_run_time_error():
    assert "out of range" in error_value('strftime("%Y")', 1e300)


# --------------------------------------------------------------------------------------------
# strptime
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "text, fmt, expected",
    [
        ("2015-03-05T23:51:47Z", "%Y-%m-%dT%H:%M:%SZ", [2015, 2, 5, 23, 51, 47, 4, 63]),
        ("Mar 5 2015", "%b %d %Y", [2015, 2, 5, 0, 0, 0, 4, 63]),
        ("Thursday March 5 2015", "%A %B %d %Y", [2015, 2, 5, 0, 0, 0, 4, 63]),
        ("15:04", "%H:%M", [1900, 0, 0, 15, 4, 0, 0, -1]),
        ("12/31/99", "%D", [1999, 11, 31, 0, 0, 0, 5, 364]),
        ("10:20:30 PM", "%I:%M:%S %p", [1900, 0, 0, 22, 20, 30, 0, -1]),
        ("2015 064", "%Y %j", [2015, 2, 5, 0, 0, 0, 4, 63]),
        ("literal%", "literal%%", [1900, 0, 0, 0, 0, 0, 0, -1]),
    ],
)
def test_strptime_parses_the_supported_directives(text, fmt, expected):
    assert outputs(f"strptime({json_string(fmt)})", text) == [expected]


def json_string(text: str) -> str:
    return json.dumps(text)


def test_strptime_with_an_empty_format_and_empty_input_is_the_default_array():
    assert outputs('strptime("")', "") == [[1900, 0, 0, 0, 0, 0, 0, -1]]


def test_strptime_of_a_mismatch_raises_with_both_strings():
    assert error_value('strptime("%Y-%m-%d")', "not a date") == (
        'date "not a date" does not match format "%Y-%m-%d"'
    )


def test_strptime_of_trailing_text_is_a_mismatch():
    assert error_value('strptime("%Y")', "2015x") == 'date "2015x" does not match format "%Y"'


def test_strptime_with_a_non_string_input_raises():
    assert error_value('strptime("%Y")', 2015) == "strptime/1 requires string inputs and arguments"


def test_strptime_with_a_non_string_format_raises():
    assert error_value("strptime(1)", "2015") == "strptime/1 requires string inputs and arguments"


def test_strptime_rejects_an_unsupported_conversion_as_a_run_time_error():
    assert "does not support the conversion" in error_value('strptime("%Q")', "x")


def test_fromdate_rejects_a_mismatched_timestamp():
    assert error_value("fromdate", "2015-03-05") == 'date "2015-03-05" does not match format "%Y-%m-%dT%H:%M:%SZ"'


# --------------------------------------------------------------------------------------------
# ISO 8601 forms
# --------------------------------------------------------------------------------------------


def test_todate_formats_an_epoch_as_iso_utc():
    assert outputs("todate", 0) == ["1970-01-01T00:00:00Z"]


def test_fromdate_parses_the_iso_form_back_to_an_epoch():
    assert outputs("fromdate", "1970-01-02T00:00:00Z") == [86400]


def test_todateiso8601_formats_the_same_as_todate():
    assert outputs("todateiso8601", 1) == ["1970-01-01T00:00:01Z"]


def test_fromdateiso8601_parses_the_same_as_fromdate():
    assert outputs("fromdateiso8601", "1970-01-01T00:00:01Z") == [1]
