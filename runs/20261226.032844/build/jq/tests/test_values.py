"""Tests for the JSON value model: parsing, serialising, type names and descriptions."""

from __future__ import annotations

import json
import math

import pytest

from jqlang.evaluator import EMPTY_ENV, extend_env
from jqlang.values import (
    MAX_DEPTH,
    Number,
    describe,
    dumps,
    parse_json_stream,
    type_name,
)


def parse_all(text: str) -> list:
    return list(parse_json_stream(text))


def parse_one(text: str):
    values = parse_all(text)
    assert len(values) == 1, values
    return values[0]


# --------------------------------------------------------------------------------------------
# Parsing
# --------------------------------------------------------------------------------------------


def test_parses_each_value_in_order():
    values = parse_all('1 [2] {"a":3} "s" true null')
    assert values == [1, [2], {"a": 3}, "s", True, None]


def test_empty_and_whitespace_only_input_yields_nothing():
    assert parse_all("") == []
    assert parse_all(" \t\r\n ") == []


def test_values_need_no_separator_between_containers():
    assert parse_all("[1][2]{}") == [[1], [2], {}]


@pytest.mark.parametrize(
    "text, expected",
    [
        ("1.50", "1.50"),
        ("1e2", "1e2"),
        ("-0", "-0"),
        ("0.0", "0.0"),
        ("1E+5", "1E+5"),
    ],
)
def test_valid_literal_numbers_print_their_literal(text, expected):
    assert dumps(parse_one(text)) == expected


@pytest.mark.parametrize(
    "text, expected",
    [(".5", "0.5"), ("1.", "1.0"), ("007", "7"), ("-.5e3", "-0.5e3"), ("00.25", "0.25")],
)
def test_non_json_literals_normalise_to_json_with_same_digits(text, expected):
    assert dumps(parse_one(text)) == expected


def test_number_value_compares_as_float():
    assert parse_one("1.0") == 1
    assert isinstance(parse_one("1.0"), float)


def test_strings_decode_escapes_and_keep_unicode():
    assert parse_one('"caf\\u00e9 \\"q\\" \\\\ \\n"') == 'café "q" \\ \n'


def test_surrogate_pair_escape_decodes_to_one_code_point():
    assert parse_one('"\\ud83d\\ude00"') == "\U0001F600"


def test_lone_surrogate_escape_survives_a_round_trip():
    value = parse_one('"\\ud800"')
    assert value == "\ud800"
    assert dumps(value) == '"\\ud800"'


def test_yields_values_before_a_malformed_value():
    values = []
    stream = parse_json_stream("1 2 [")
    with pytest.raises(ValueError):
        for value in stream:
            values.append(value)
    assert values == [1, 2]


@pytest.mark.parametrize(
    "text",
    [
        "tru",
        "1.2.3",
        "-",
        "+1",
        "[1,]",
        '{"a" 1}',
        '{"a":1,}',
        '{1:2}',
        '"\\x"',
        '"\x01"',
        "[1 2]",
        "]",
        '"unterminated',
        "[1",
    ],
)
def test_malformed_input_raises_value_error(text):
    with pytest.raises(ValueError):
        parse_all(text)


def test_nesting_at_the_limit_round_trips():
    nested = "[" * MAX_DEPTH + "]" * MAX_DEPTH
    assert dumps(parse_one(nested)) == nested


def test_nesting_one_past_the_limit_is_a_parse_error():
    too_deep = "[" * (MAX_DEPTH + 1) + "]" * (MAX_DEPTH + 1)
    with pytest.raises(ValueError):
        parse_all(too_deep)


def test_empty_innermost_container_counts_toward_the_limit():
    too_deep = "[" * MAX_DEPTH + "[]" + "]" * MAX_DEPTH
    with pytest.raises(ValueError):
        parse_all(too_deep)


def test_far_deeper_nesting_is_a_parse_error_not_a_crash():
    with pytest.raises(ValueError):
        parse_all("[" * 100000 + "]" * 100000)


def test_deep_object_nesting_at_the_limit_round_trips():
    depth = MAX_DEPTH
    text = '{"k":' * depth + "null" + "}" * depth
    value = parse_one(text)
    assert dumps(value) == text


def test_object_keeps_insertion_order_and_last_duplicate_wins():
    value = parse_one('{"b":1,"a":2,"b":3}')
    assert list(value.keys()) == ["b", "a"]
    assert value["b"] == 3


# --------------------------------------------------------------------------------------------
# Serialising
# --------------------------------------------------------------------------------------------


def test_serialises_compactly_and_preserves_key_order():
    assert dumps({"b": [1, True, None], "a": {"c": "x"}}) == '{"b":[1,true,null],"a":{"c":"x"}}'


def test_empty_containers_serialise_without_spaces():
    assert dumps([]) == "[]"
    assert dumps({}) == "{}"
    assert dumps([[], {}]) == "[[],{}]"


def test_string_output_is_valid_json_that_reads_back():
    text = 'a"b\\c\nd\te\x01\x7f\u2028\U0001F600'
    assert json.loads(dumps(text)) == text


def test_dump_round_trips_through_the_parser():
    value = {"x": [1, "two", None, False, {"deep": [1.5]}], "y": ""}
    assert parse_one(dumps(value)) == value


@pytest.mark.parametrize(
    "computed, expected",
    [
        (1.0, "1"),
        (0.5, "0.5"),
        (100.0, "100"),
        (-2.5, "-2.5"),
        (123.456, "123.456"),
        (1e15, "1000000000000000"),
        (1e16, "1e+16"),
        (1e17, "1e+17"),
        (1.05e-19, "1.05e-19"),
        (0.0001, "0.0001"),
        (0.00001, "1e-5"),
        (-0.0, "-0"),
        (0.0, "0"),
        (1.7976931348623157e308, "1.7976931348623157e+308"),
        (math.inf, "1.7976931348623157e+308"),
        (-math.inf, "-1.7976931348623157e+308"),
        (math.nan, "null"),
    ],
)
def test_computed_numbers_use_shortest_round_trip_digits(computed, expected):
    assert dumps(computed) == expected


def test_computed_integers_print_exactly_within_float_precision():
    assert dumps(3) == "3"
    assert dumps(-42) == "-42"
    assert dumps(2**53) == str(2**53)


def test_computed_integers_beyond_precision_use_float_digits():
    assert dumps(2**60) == "1152921504606847000"


def test_scalars_print_as_json_words():
    assert dumps(None) == "null"
    assert dumps(True) == "true"
    assert dumps(False) == "false"


def test_booleans_are_not_printed_as_numbers():
    assert dumps([True, False, 1, 0]) == "[true,false,1,0]"


# --------------------------------------------------------------------------------------------
# Type names
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "value, name",
    [
        (None, "null"),
        (True, "boolean"),
        (False, "boolean"),
        (0, "number"),
        (1.5, "number"),
        (Number("2.0"), "number"),
        ("s", "string"),
        ([], "array"),
        ({}, "object"),
    ],
)
def test_type_name_of_each_kind(value, name):
    assert type_name(value) == name


def test_type_name_rejects_a_non_jq_value():
    with pytest.raises(TypeError):
        type_name(object())


# --------------------------------------------------------------------------------------------
# Descriptions
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "value, text",
    [
        (None, "null (null)"),
        (True, "boolean (true)"),
        (7, "number (7)"),
        ("ab", 'string ("ab")'),
        ([1, 2], "array ([1,2])"),
        ({"a": 1}, 'object ({"a":1})'),
    ],
)
def test_describe_short_values_are_whole(value, text):
    assert describe(value) == text


def test_describe_truncates_a_long_string_with_ellipsis_and_quote():
    value = "a" * 100
    assert describe(value) == 'string ("' + "a" * 24 + '..."' + ")"


def test_describe_truncates_a_long_array_with_ellipsis_and_bracket():
    assert describe([1] * 100) == "array ([1,1,1,1,1,1,1,1,1,1,1,1,...])"


def test_describe_truncates_on_a_whole_character_boundary():
    value = "\u00e9" * 50
    text = describe(value)
    assert text == "string (\"" + "\u00e9" * 12 + '..."' + ")"
    dump = text[len("string (") : -1]
    assert len(dump.encode("utf-8")) <= 29


def test_describe_writes_a_literal_number_from_its_double_value():
    # Error messages use doubles (BLT-009): the literal's digits are not shown.
    assert describe(Number("1" + "0" * 40)) == "number (1e+40)"


def test_describe_truncates_a_long_number_with_an_ellipsis_to_its_byte_budget():
    value = Number("123456789012345678901234567890")
    text = describe(value)
    dump = text[len("number (") : -1]
    assert dump == "12345678901234568000000000" + "..."
    assert len(dump.encode("utf-8")) == 29


def test_describe_dump_never_exceeds_the_byte_budget():
    samples = ["x" * n for n in range(0, 60, 7)] + [[0] * n for n in range(1, 40, 5)]
    samples += [{"k" * n: n} for n in range(1, 30, 4)]
    for value in samples:
        text = describe(value)
        dump = text[text.index("(") + 1 : -1]
        assert len(dump.encode("utf-8")) <= 29, text


# --------------------------------------------------------------------------------------------
# Environments
# --------------------------------------------------------------------------------------------


def test_extend_env_returns_a_new_binding_and_leaves_the_original_unchanged():
    bound = extend_env(EMPTY_ENV, "x", 1)
    assert bound["x"] == 1
    assert "x" not in EMPTY_ENV
    assert extend_env(bound, "y", 2)["x"] == 1
    assert "y" not in bound


def test_environment_views_cannot_be_assigned_through():
    with pytest.raises(TypeError):
        EMPTY_ENV["x"] = 1  # type: ignore[index]
