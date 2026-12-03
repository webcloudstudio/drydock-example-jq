import pytest

from jq_interpreter.errors import RuntimeError
from jq_interpreter.evaluator import evaluate
from jq_interpreter.parser import parse


def values(program, input_value):
    return list(evaluate(parse(program), input_value))


def test_gmtime_preserves_fractional_epoch_seconds():
    assert values("gmtime", 1425599507.25) == [[2015, 2, 5, 23, 51, 47.25, 4, 63]]


def test_strptime_and_mktime_round_trip_utc():
    program = 'strptime("%Y-%m-%dT%H:%M:%SZ") | mktime'
    assert values(program, "2015-03-05T23:51:47Z") == [1425599507]


def test_strftime_accepts_short_broken_down_time():
    assert values('strftime("%Y-%m-%dT%H:%M:%SZ")', [2024, 2, 15]) == ["2024-03-15T00:00:00Z"]


def test_iso8601_aliases_convert_both_directions():
    assert values("fromdateiso8601", "2015-03-05T23:51:47Z") == [1425599507]
    assert values("todate", 1425599507) == ["2015-03-05T23:51:47Z"]


@pytest.mark.parametrize("program", ["gmtime", "localtime", "mktime"])
def test_date_builtins_reject_unparsed_inputs(program):
    with pytest.raises(RuntimeError):
        values(program, "not-a-date")


def test_strptime_rejects_non_string_format():
    with pytest.raises(RuntimeError):
        values("strptime([])", "2015-03-05T23:51:47Z")
