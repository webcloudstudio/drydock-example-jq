"""BLT-007: conversions between strings, numbers, booleans and JSON text.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises. The executable is exercised for the exit status of the error paths.
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Any

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import compile_program
from jqlang.values import SKIPPED_TEXT

JQ = Path(__file__).resolve().parents[1] / "jq"
LIMIT = 10000


def outputs(program: str, value: Any = None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value: Any = None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


def deep_text(depth: int) -> str:
    return "[" * depth + "]" * depth


# --------------------------------------------------------------------------------------------
# tostring and tojson
# --------------------------------------------------------------------------------------------


def test_tostring_returns_a_string_unchanged():
    assert outputs("tostring", "a") == ["a"]


@pytest.mark.parametrize(
    ("value", "text"),
    [(1, "1"), (None, "null"), (True, "true"), ([1, "a"], '[1,"a"]'), ({"k": None}, '{"k":null}')],
)
def test_tostring_writes_compact_json_for_other_values(value, text):
    assert outputs("tostring", value) == [text]


def test_tojson_always_writes_compact_json_text():
    assert outputs("tojson", "a") == ['"a"']


def test_integral_values_carry_no_decimal_point():
    assert outputs('"1.0" | fromjson | tojson') == ["1"]


def test_nan_is_written_as_null():
    assert outputs('"nan" | fromjson | tojson') == ["null"]


def test_infinities_are_clamped_to_the_largest_finite_double_of_their_sign():
    assert outputs('"Infinity" | fromjson | tojson') == ["1.7976931348623157e+308"]
    assert outputs('"-Infinity" | fromjson | tojson') == ["-1.7976931348623157e+308"]


def test_tojson_round_trips_a_deep_structure_at_the_limit():
    text = deep_text(LIMIT)
    assert outputs("fromjson | tojson", text) == [text]


def test_tojson_writes_a_value_deeper_than_the_limit_as_the_skipped_marker():
    text = deep_text(LIMIT)
    (printed,) = outputs(".text | fromjson | [[.]] | tojson", {"text": text})
    # The wrapper arrays are levels 0 and 1, so the parsed value's innermost array, which is at
    # level 10001, is replaced by the marker. Every array above it is still printed.
    assert printed == "[" * (LIMIT + 1) + SKIPPED_TEXT + "]" * (LIMIT + 1)


# --------------------------------------------------------------------------------------------
# tonumber
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "number"),
    [("1", 1), ("3", 3), ("6.7", 6.7), (".89", 0.89), ("-876", -876), ("+5.43", 5.43)],
)
def test_tonumber_accepts_one_unpadded_number(text, number):
    assert outputs("tonumber", text) == [number]


def test_tonumber_passes_a_number_through():
    assert outputs("tonumber", 21) == [21]


@pytest.mark.parametrize("text", ["2a", " 4", "5 ", "1\u0000", "", "1e"])
def test_tonumber_rejects_padded_nul_and_trailing_text(text):
    assert error_value("tonumber", text) == (
        f"string ({json.dumps(text, ensure_ascii=False)}) cannot be parsed as a number"
    )


def test_tonumber_rejection_names_the_type_and_value():
    assert error_value("tonumber", "2a") == 'string ("2a") cannot be parsed as a number'


def test_tonumber_on_a_non_string_non_number_raises_with_its_description():
    assert error_value("tonumber", [1]) == "array ([1]) cannot be parsed as a number"


def test_tonumber_applied_with_a_try_suffix_skips_the_rejected_strings():
    assert outputs('[.[] | tonumber?]', ["1", "2a", "3"]) == [[1, 3]]


# --------------------------------------------------------------------------------------------
# toboolean
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(("value", "result"), [(True, True), (False, False), ("true", True), ("false", False)])
def test_toboolean_converts_booleans_and_the_two_words(value, result):
    assert outputs("toboolean", value) == [result]


@pytest.mark.parametrize(
    ("value", "message"),
    [
        ("yes", 'string ("yes") cannot be parsed as a boolean'),
        ("True", 'string ("True") cannot be parsed as a boolean'),
        (" true", 'string (" true") cannot be parsed as a boolean'),
        (1, "number (1) cannot be parsed as a boolean"),
        (None, "null (null) cannot be parsed as a boolean"),
    ],
)
def test_toboolean_rejects_anything_else_with_the_type_and_value(value, message):
    assert error_value("toboolean", value) == message


# --------------------------------------------------------------------------------------------
# fromjson
# --------------------------------------------------------------------------------------------


def test_fromjson_parses_one_json_text():
    assert outputs('fromjson', '{"a": [1, "x"]}') == [{"a": [1, "x"]}]


@pytest.mark.parametrize("text", ["nan", "NaN", "-NaN"])
def test_fromjson_accepts_the_nan_forms(text):
    (value,) = outputs("fromjson", text)
    assert math.isnan(value)


def test_fromjson_accepts_the_infinity_forms():
    assert outputs("fromjson", "Infinity") == [math.inf]
    assert outputs("fromjson", "-Infinity") == [-math.inf]


def test_fromjson_parses_a_deep_array_at_the_limit():
    assert outputs("fromjson | tojson", deep_text(LIMIT)) == [deep_text(LIMIT)]


def test_fromjson_rejects_nesting_deeper_than_the_limit():
    assert "Exceeds depth limit for parsing" in error_value("fromjson", deep_text(LIMIT + 1))


def test_fromjson_rejects_nan_with_a_payload_with_jq_wording():
    assert error_value("fromjson", "NaN1") == (
        "Invalid numeric literal at EOF at line 1, column 4 (while parsing 'NaN1')"
    )


def test_fromjson_reports_a_non_string_key_in_jq_wording():
    assert error_value("fromjson", "{'a': 123}") == (
        "Invalid string literal; expected \", but got ' at line 1, column 5 "
        "(while parsing '{'a': 123}')"
    )


def test_fromjson_reports_extra_values_after_the_first_one():
    assert error_value("fromjson", "1 2") == "Unexpected extra JSON values (while parsing '1 2')"


def test_fromjson_rejects_an_empty_text():
    assert error_value("fromjson", "") == "Expected JSON value (while parsing '')"


def test_fromjson_rejects_a_non_string_input():
    assert error_value("fromjson", 1) == "number (1) only strings can be parsed"


def test_fromjson_error_can_be_caught_by_try_with_a_replacement():
    assert outputs('try fromjson catch "x"', 1) == ["x"]


def test_fromjson_message_is_not_python_json_wording():
    message = error_value("fromjson", "[1,]")
    assert "Expecting" not in message and "JSONDecodeError" not in message


def test_fromjson_on_the_executable_exits_five_for_a_malformed_text():
    result = subprocess.run(
        [str(JQ), "-c", "fromjson"],
        input=json.dumps("NaN1") + "\n",
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 5
