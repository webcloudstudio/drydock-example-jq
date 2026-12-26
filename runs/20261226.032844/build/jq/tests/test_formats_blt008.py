"""BLT-008: the @ format strings, as filters and as interpolation prefixes.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises.
"""

from __future__ import annotations

import pytest

from jqlang import formats
from jqlang.errors import JqError
from jqlang.evaluator import compile_program


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value=None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


# --------------------------------------------------------------------------------------------
# Filters
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("program", "value", "expected"),
    [
        ("@text", 1, "1"),
        ("@text", [1], "[1]"),
        ("@json", {"a": 1}, '{"a":1}'),
        ("@html", "<&>'\"", "&lt;&amp;&gt;&apos;&quot;"),
        ("@uri", "a b/\u00e9~-_.", "a%20b%2F%C3%A9~-_."),
        ("@urid", "a%20b%2F%C3%A9", "a b/\u00e9"),
        ("@urid", "a+b", "a+b"),
        ("@base64", "hello", "aGVsbG8="),
        ("@base64d", "aGVsbG8", "hello"),
        ("@base64d", "aGk=", "hi"),
    ],
)
def test_format_filter_produces_the_stated_text(program, value, expected):
    assert outputs(program, value) == [expected]


def test_csv_quotes_strings_and_leaves_numbers_booleans_and_null_bare():
    assert outputs("@csv", [1, 'a"b', None, True, "x", 1.5]) == ['1,"a""b",,true,"x",1.5']


def test_csv_of_nan_is_empty():
    assert outputs("@csv", [None]) == [""]


def test_tsv_escapes_tab_newline_carriage_return_and_backslash():
    assert outputs("@tsv", ["a\tb", "c\\d", "e\nf", "g\rh", None, 1]) == [
        "a\\tb\tc\\\\d\te\\nf\tg\\rh\t\t1"
    ]


def test_sh_quotes_a_string_and_escapes_single_quotes():
    assert outputs("@sh", "it's") == ["'it'\\''s'"]


def test_sh_joins_array_words_with_spaces():
    assert outputs("@sh", [1, "a b", None, True]) == ["1 'a b' null true"]


def test_base64d_accepts_missing_padding():
    assert outputs("@base64d", "aGVsbG8") == ["hello"]


def test_bare_format_filter_is_formats_function_of_the_input():
    assert outputs("@uri", "é") == ["%C3%A9"]


# --------------------------------------------------------------------------------------------
# Interpolation prefix
# --------------------------------------------------------------------------------------------


def test_format_prefix_escapes_only_the_interpolated_values():
    assert outputs(r'@sh "echo \(.)"', "O'Hara") == ["echo 'O'\\''Hara'"]


def test_format_prefix_copies_literal_text_unchanged():
    assert outputs(r'@html "<b>\(.)</b>"', "<i>") == ["<b>&lt;i&gt;</b>"]


def test_format_prefix_with_multiple_outputs_keeps_string_ordering():
    assert outputs(r'@uri "\(1,2)-\(3,4)"', None) == ["1-3", "2-3", "1-4", "2-4"]


def test_format_prefix_with_no_interpolation_is_the_literal_text():
    assert outputs(r'@base64 "x"', None) == ["x"]


# --------------------------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("program", "value"),
    [
        ("@csv", "text"),
        ("@csv", [[1]]),
        ("@tsv", {"a": 1}),
        ("@tsv", [{"a": 1}]),
        ("@sh", {"a": 1}),
        ("@sh", [[1]]),
        ("@base64d", "!!!!"),
        ("@base64d", "A"),
        ("@urid", "%zz"),
        ("@urid", "%C3"),
    ],
)
def test_invalid_element_types_and_encodings_raise_at_run_time(program, value):
    with pytest.raises(JqError):
        outputs(program, value)


def test_unknown_format_compiles_and_raises_at_run_time():
    assert error_value("@nosuchformat", "text") == "nosuchformat is not a valid format"


def test_unknown_format_prefix_raises_at_run_time_for_interpolations():
    with pytest.raises(JqError):
        outputs(r'@nosuchformat "x\(.)"', "a")


def test_format_names_are_registered_for_every_listed_format():
    expected = {"text", "json", "html", "uri", "urid", "csv", "tsv", "sh", "base64", "base64d"}
    assert set(formats.FORMATS) == expected
