"""JSON values: value model, JSON reader and writer, number formatting, JqError.

Each test acts on the public interface and compares the value read back against an expected value.
"""

import math
from pathlib import Path

import pytest

from jqi import jsonio
from jqi.values import (
    JqError,
    Number,
    describe,
    equal,
    format_number,
    truncated_dump,
    type_name,
)

APP = Path(__file__).resolve().parent.parent


# ----- declared acceptance behaviour -------------------------------------------------------


def test_compact_text_with_literals_round_trips_unchanged():
    for source in ['{"b":[1.000,true,false,null,"x"],"a":{}}', "[1E+1000,13911860366432393,100e-2]"]:
        assert jsonio.dumps(jsonio.parse_value(source)) == source


def test_stream_after_bom_yields_values_then_raises_on_truncation():
    values = list(jsonio.parse_stream("\ufeff1 [2]\n{\"k\":3}"))
    assert values == [1.0, [2.0], {"k": 3.0}]

    stream = jsonio.parse_stream("1 [2,")
    assert next(stream) == 1.0
    with pytest.raises(JqError):
        next(stream)


@pytest.mark.parametrize(
    "number, expected",
    [
        (float("12345678909876543212345"), "12345678909876543000000"),
        (1e17, "1e+17"),
        (1e16, "1e+16"),
        (1e15, "1000000000000000"),
        (1.05e-19, "1.05e-19"),
        (1e-5, "1e-05"),
        (0.0001, "0.0001"),
        (3.0, "3"),
        (-2.5, "-2.5"),
        (float("inf"), "1.7976931348623157e+308"),
        (float("-inf"), "-1.7976931348623157e+308"),
        (float("nan"), "null"),
    ],
)
def test_doubles_format_as_jq_does(number, expected):
    assert jsonio.dumps(number) == expected
    assert format_number(number) == expected


def test_arithmetic_drops_literal_but_plain_output_keeps_it():
    literal = "1.000"
    number = jsonio.parse_value(literal)
    assert jsonio.dumps(number) == literal
    assert jsonio.dumps(number, literals=False) == "1"
    assert jsonio.dumps(number + 0) == "1"
    assert jsonio.dumps(-number) == "-1"


def test_non_finite_forms_are_read_and_written_as_jq_writes_them():
    values = jsonio.parse_value("[NaN,-NaN,Infinity,-Infinity]")
    assert math.isnan(values[0]) and math.isnan(values[1])
    assert values[2] == math.inf and values[3] == -math.inf
    assert jsonio.dumps(values) == "[null,null,1.7976931348623157e+308,-1.7976931348623157e+308]"
    assert math.isnan(jsonio.parse_value("nan"))


def test_malformed_text_raises_with_the_corpus_position():
    def failure(text):
        with pytest.raises(JqError) as caught:
            jsonio.parse_value(text)
        return caught.value.value

    for text in ["[1,", "[1,]", '{"a"}', "tru", "1 2"]:
        failure(text)

    import re

    for text, column in [("NaN1", 4), ("NaN10", 5), ("{'a': 123}", 5)]:
        message = failure(text)
        found = re.search(r"line (\d+), column (\d+)", message)
        assert found, message
        assert (int(found[1]), int(found[2])) == (1, column), message
        assert text in message, message


def test_parse_number_accepts_jq_numbers_and_rejects_padded_or_trailing_text():
    for text in ["+5.43", ".89", "-876", "6.7"]:
        assert jsonio.parse_number(text) == float(text), text
    for text in [" 4", "5 ", "2a", ""]:
        assert jsonio.parse_number(text) is None, repr(text)


def test_reader_accepts_depth_10000_and_rejects_10001_and_writer_skips_past_limit():
    limit = "[" * 10000 + "]" * 10000
    assert jsonio.dumps(jsonio.parse_value(limit)) == limit
    with pytest.raises(JqError):
        jsonio.parse_value("[" * 10001 + "]" * 10001)

    value = []
    for _ in range(10000):
        value = [value]
    text = jsonio.dumps(value)
    assert text.count("[") == 10001 and "skipped" not in text
    text = jsonio.dumps([value])
    assert text.count("[") == 10001 and "skipped" in text


def test_long_values_are_cut_to_29_bytes_without_splitting_code_points():
    long_string = "very-long-long-long-long-string"
    full = jsonio.dumps(long_string)
    cut = truncated_dump(long_string)
    assert len(cut.encode()) == 29, cut
    assert cut[:25] == full[:25] and cut[25:28] == "..." and cut[28:] == full[-1], cut

    number = jsonio.parse_value("123456789012345678901234567890")
    full = jsonio.dumps(number, literals=False)
    cut = truncated_dump(number)
    assert cut[:26] == full[:26] and cut[26:] == "...", cut

    stars = "xxxx" + "\u2606" * 8
    full = jsonio.dumps(stars)
    cut = truncated_dump(stars)
    assert cut[:-4] == full[:11] and cut[-4:-1] == "..." and cut[-1] == full[-1], cut


def test_value_model_names_equality_and_error_carrier():
    samples = [None, True, 1.0, "", [], {}]
    assert [type_name(sample) for sample in samples] == [
        "null",
        "boolean",
        "number",
        "string",
        "array",
        "object",
    ]
    assert not equal(True, 1.0)
    assert not equal([False], [0.0])
    assert equal({"a": [1.0], "b": None}, {"b": None, "a": [1.0]})
    payload = {"k": [1.0]}
    assert JqError(payload).value is payload
    described = describe(None)
    assert described.startswith("null") and described.count("null") == 2, described


# ----- finer coverage ----------------------------------------------------------------------


def test_type_name_rejects_non_jq_values():
    with pytest.raises(TypeError):
        type_name(object())


def test_equal_compares_nested_values_structurally():
    assert equal([1.0, [2.0, {"x": None}]], [1, [2, {"x": None}]])
    assert not equal([1.0, [2.0]], [1.0, [2.0, 3.0]])
    assert not equal({"a": 1.0}, {"a": 1.0, "b": 2.0})
    assert not equal({"a": 1.0}, {"b": 1.0})
    assert not equal(float("nan"), float("nan"))
    assert not equal("1", 1.0)


def test_number_keeps_literal_and_is_a_float():
    number = Number("1.000")
    assert isinstance(number, float)
    assert number == 1.0
    assert number.literal == "1.000"
    assert type(number + 1) is float


def test_format_number_zero_and_negative_zero():
    assert format_number(0.0) == "0"
    assert format_number(-0.0) == "-0"


def test_format_number_small_and_large_plain_boundaries():
    assert format_number(0.001) == "0.001"
    assert format_number(123.456) == "123.456"
    assert format_number(1e300) == "1e+300"
    assert format_number(2.5e-7) == "2.5e-07"


def test_reader_skips_leading_bom_for_single_value():
    assert jsonio.parse_value("\ufeff[1]") == [1.0]


def test_reader_empty_containers_and_whitespace():
    assert jsonio.parse_value(" \n[ ] ") == []
    assert jsonio.parse_value("{ }") == {}
    assert jsonio.parse_value("[ [ ] , { } ]") == [[], {}]


def test_reader_string_escapes_round_trip_through_writer():
    value = jsonio.parse_value(r'"a\"b\\c\/d\n\t\u00e9"')
    assert value == 'a"b\\c/d\n\té'
    assert jsonio.dumps(value) == '"a\\"b\\\\c/d\\n\\té"'


def test_reader_combines_surrogate_pairs_and_replaces_lone_surrogates():
    assert jsonio.parse_value(r'"\ud83d\ude00"') == "\U0001F600"
    assert jsonio.parse_value(r'"\ud83d"') == "\ufffd"
    assert jsonio.parse_value(r'"\ude00"') == "\ufffd"


def test_reader_duplicate_key_keeps_first_position_and_last_value():
    value = jsonio.parse_value('{"a":1,"b":2,"a":3}')
    assert list(value.keys()) == ["a", "b"]
    assert value == {"a": 3.0, "b": 2.0}


def test_reader_rejects_unterminated_string():
    with pytest.raises(JqError):
        jsonio.parse_value('"abc')


def test_reader_rejects_invalid_escape():
    with pytest.raises(JqError):
        jsonio.parse_value(r'"\v"')


def test_reader_rejects_trailing_comma_and_missing_colon():
    for text in ['{"a":1,}', '{"a" 1}', "[1 2]"]:
        with pytest.raises(JqError):
            jsonio.parse_value(text)


def test_parse_value_rejects_empty_input():
    with pytest.raises(JqError):
        jsonio.parse_value("")


def test_error_messages_include_reason_and_while_parsing_suffix():
    with pytest.raises(JqError) as caught:
        jsonio.parse_value("[1,")
    assert caught.value.value == "Unfinished JSON term at EOF at line 1, column 3 (while parsing '[1,')"


def test_stream_error_message_has_no_while_parsing_suffix():
    stream = jsonio.parse_stream("1 tru")
    assert next(stream) == 1.0
    with pytest.raises(JqError) as caught:
        next(stream)
    assert caught.value.value == "Invalid literal at EOF at line 1, column 5"


def test_multiline_error_reports_line_and_column():
    with pytest.raises(JqError) as caught:
        jsonio.parse_value("[1,\n  2 3]")
    assert "line 2" in caught.value.value


def test_stream_of_empty_and_whitespace_text_yields_nothing():
    assert list(jsonio.parse_stream("")) == []
    assert list(jsonio.parse_stream(" \n\t ")) == []


def test_stream_of_adjacent_scalars_separated_by_whitespace():
    assert list(jsonio.parse_stream("1 2 \"three\" null true")) == [1.0, 2.0, "three", None, True]


def test_stream_of_containers_without_separator_space():
    assert list(jsonio.parse_stream('[1][2]{"a":1}')) == [[1.0], [2.0], {"a": 1.0}]


def test_writer_escapes_quotes_backslashes_controls_and_del():
    text = jsonio.dumps('"\\\n\r\t\b\f\x01\x7f')
    assert text == r'"\"\\\n\r\t\b\f\u0001\u007f"'


def test_writer_writes_unicode_unescaped():
    assert jsonio.dumps("\u2606é") == '"\u2606é"'


def test_writer_orders_object_keys_by_insertion():
    assert jsonio.dumps({"z": 1.0, "a": 2.0}) == '{"z":1,"a":2}'


def test_writer_literals_false_formats_literal_numbers():
    assert jsonio.dumps(jsonio.parse_value("[1.000,1E+1000]"), literals=False) == "[1,1.7976931348623157e+308]"


def test_writer_writes_non_literal_literal_as_formatted_number():
    # ".5" is a jq number but not JSON number syntax, so the literal is not used.
    assert jsonio.dumps(jsonio.parse_number(".5")) == "0.5"


def test_writer_booleans_null_and_nested_empty_containers():
    assert jsonio.dumps([None, True, False, [], {}]) == "[null,true,false,[],{}]"


def test_writer_rejects_non_jq_value():
    with pytest.raises(TypeError):
        jsonio.dumps(object())


def test_parse_then_dump_round_trips_nested_document():
    source = '{"a":[1,"two",{"three":[true,null]}],"b":"x\\ny"}'
    assert jsonio.dumps(jsonio.parse_value(source)) == source


def test_package_modules_do_not_import_stdlib_json_codec():
    import ast

    for name in ("values.py", "jsonio.py"):
        tree = ast.parse((APP / "jqi" / name).read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        assert "json" not in imported, name
