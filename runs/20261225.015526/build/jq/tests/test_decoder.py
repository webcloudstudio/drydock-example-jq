"""JSON-001: lazy decoding of the stream of JSON values on standard input (jqi.decoder)."""

import json
import math

import pytest

from jqi.decoder import MAX_NESTING, JsonError, decode_json_string, read_values
from jqi.values import JNum

# --- acceptance: input-stream-values ------------------------------------------------------------


def test_successive_values_decode_in_order_with_their_types() -> None:
    values = list(read_values('{"a":[1,true,null]} [] "x"\n{}[]'))
    assert values == [{"a": [1.0, True, None]}, [], "x", {}, []]


def test_boolean_inside_array_is_a_boolean() -> None:
    values = list(read_values('{"a":[1,true,null]}'))
    assert values[0]["a"][1] is True


def test_number_inside_array_is_a_jnum() -> None:
    values = list(read_values('{"a":[1,true,null]}'))
    assert isinstance(values[0]["a"][0], JNum)


def test_number_spellings_are_kept() -> None:
    spellings = ["1.000", "100e-2", "1000000000000000002", "1E+1000", "-0"]
    numbers = list(read_values(" ".join(spellings)))
    assert [number.literal for number in numbers] == spellings


def test_byte_order_mark_is_skipped() -> None:
    word = "x"
    assert list(read_values("\ufeff" + '"' + word + '"')) == [word]


def test_whitespace_only_text_yields_nothing() -> None:
    assert list(read_values(" \n\t ")) == []


# --- acceptance: input-strings-and-specials -----------------------------------------------------


def test_escaped_string_round_trips_to_the_original_text() -> None:
    original = "q\"b\\s/\b\f\n\r\t\x00\u03bc\U0001F600"
    assert list(read_values(json.dumps(original))) == [original]


def test_nan_and_infinity_forms_are_accepted() -> None:
    numbers = list(read_values("NaN -NaN nan Infinity -Infinity"))
    assert len(numbers) == 5
    assert all(math.isnan(number) for number in numbers[:3])
    assert numbers[3] == math.inf
    assert numbers[4] == -math.inf


# --- acceptance: input-errors -------------------------------------------------------------------


def failure(text: str) -> str:
    """Return the message of the JsonError that ``text`` raises. Fail if it is accepted."""
    try:
        list(read_values(text))
    except JsonError as error:
        return str(error)
    raise AssertionError("accepted: " + repr(text))


@pytest.mark.parametrize("bad", ["NaN1", "NaN10", "NaN100000"])
def test_payload_nan_is_a_numeric_error_at_end_of_text(bad: str) -> None:
    message = failure(bad)
    words = message.split()
    assert "numeric" in words and "EOF" in words
    assert words[words.index("column") + 1] == str(len(bad))
    assert bad in message


def test_single_quoted_key_is_a_string_error_at_the_delimiter() -> None:
    quoted = "{'a': 123}"
    words = failure(quoted).split()
    assert "string" in words and "EOF" not in words
    assert words[words.index("column") + 1] == str(quoted.index(":") + 1)
    assert quoted in failure(quoted)


@pytest.mark.parametrize(
    "bad",
    [
        "[1,]",
        '{"a":1,}',
        "{1:2}",
        "[1 2]",
        '{"a" 1}',
        "01",
        ".5",
        "+1",
        "tru",
        "[",
        "]",
        '"abc',
        '"\x01"',
        "-NaN1",
    ],
)
def test_malformed_text_is_rejected(bad: str) -> None:
    with pytest.raises(JsonError):
        list(read_values(bad))


def test_values_before_a_truncated_value_are_delivered_first() -> None:
    stream = read_values('[1] {"a":')
    assert next(stream) == [1.0]
    with pytest.raises(JsonError):
        next(stream)


# --- acceptance: input-depth-limit --------------------------------------------------------------


def test_ten_thousand_nested_arrays_decode() -> None:
    values = list(read_values("[" * MAX_NESTING + "]" * MAX_NESTING))
    assert len(values) == 1


@pytest.mark.parametrize(
    "text",
    [
        "[" * (MAX_NESTING + 1) + "]" * (MAX_NESTING + 1),
        '{"a":' * (MAX_NESTING + 1) + "1" + "}" * (MAX_NESTING + 1),
    ],
)
def test_one_more_than_the_limit_raises_depth_error(text: str) -> None:
    with pytest.raises(JsonError) as caught:
        list(read_values(text))
    words = str(caught.value).split()
    assert "depth" in words and "parsing" in words


# --- finer coverage: values and structure -------------------------------------------------------


def test_empty_text_yields_nothing() -> None:
    assert list(read_values("")) == []


def test_adjacent_values_need_no_separator() -> None:
    assert list(read_values('1"a"[2]{}')) == [1.0, "a", [2.0], {}]


def test_empty_containers_decode() -> None:
    assert list(read_values("[] {}")) == [[], {}]


def test_repeated_key_keeps_first_position_and_last_value() -> None:
    value = list(read_values('{"a":1,"b":2,"a":3}'))[0]
    assert list(value) == ["a", "b"]
    assert value["a"] == 3.0


def test_nested_structure_decodes_to_the_same_value_as_json() -> None:
    text = '{"k":[{"x":null,"y":[true,false,"s"]}],"n":-1.5e3}'
    assert list(read_values(text)) == [json.loads(text)]


def test_literal_null_true_false_decode() -> None:
    assert list(read_values("null true false")) == [None, True, False]


def test_nan_with_no_payload_is_accepted_but_nan_with_payload_is_rejected() -> None:
    assert math.isnan(list(read_values("nan"))[0])
    failure("nan1")


def test_negative_infinity_literal_keeps_spelling() -> None:
    assert list(read_values("-Infinity"))[0].literal == "-Infinity"


def test_values_are_lazy_and_later_malformed_text_is_not_reached() -> None:
    stream = read_values('1 2 {"a"')
    assert next(stream) == 1.0
    assert next(stream) == 2.0
    with pytest.raises(JsonError):
        next(stream)


def test_consumers_sharing_one_iterator_each_take_the_next_value() -> None:
    stream = read_values("1 2 3")
    assert next(stream) == 1.0
    assert list(stream) == [2.0, 3.0]


# --- finer coverage: strings --------------------------------------------------------------------


def test_surrogate_pair_decodes_to_one_code_point() -> None:
    assert list(read_values('"\\ud83d\\ude00"')) == ["\U0001F600"]


def test_unpaired_low_surrogate_decodes_to_replacement_character() -> None:
    assert list(read_values('"\\udc00"')) == ["\ufffd"]


def test_unpaired_high_surrogate_is_malformed() -> None:
    failure('"\\ud83d"')


def test_high_surrogate_followed_by_non_surrogate_escape_is_malformed() -> None:
    failure('"\\ud83d\\u0041"')


def test_unescaped_control_character_is_malformed() -> None:
    failure('"a\tb"')


def test_invalid_escape_is_malformed() -> None:
    failure('"\\x"')


def test_invalid_unicode_escape_digits_are_malformed() -> None:
    failure('"\\u12G4"')


def test_unfinished_string_is_malformed() -> None:
    failure('"abc\\')


def test_decode_json_string_returns_the_text() -> None:
    assert decode_json_string('"a\\u00e9\\n"') == "a\u00e9\n"


def test_decode_json_string_rejects_trailing_characters() -> None:
    with pytest.raises(JsonError):
        decode_json_string('"a"b')


def test_decode_json_string_rejects_missing_quote() -> None:
    with pytest.raises(JsonError):
        decode_json_string("abc")


# --- finer coverage: error positions ------------------------------------------------------------


def test_error_position_is_line_and_column_of_the_offending_character() -> None:
    message = failure("[1,\n  ]")
    words = message.split()
    assert words[words.index("line") + 1].rstrip(",") == "2"
    assert words[words.index("column") + 1] == "3"


def test_error_message_names_the_whole_text() -> None:
    text = "[1 2]"
    assert f"(while parsing '{text}')" in failure(text)


def test_truncated_value_at_end_reports_end_of_text() -> None:
    assert "EOF" in failure("[1,")


def test_depth_limit_error_is_raised_for_objects_too() -> None:
    text = '{"a":' * (MAX_NESTING + 1) + "1" + "}" * (MAX_NESTING + 1)
    assert "Exceeds depth limit for parsing" in failure(text)
