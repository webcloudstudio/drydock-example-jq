"""LANG-003: string literal escapes, surrogate pairs and interpolation.

Each test compiles a program, runs it in-process and reads back the parsed outputs, or the
``CompileError`` or ``JqError`` it raises.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from jqlang.errors import CompileError, JqError
from jqlang.evaluator import compile_program

JQ = Path(__file__).resolve().parents[1] / "jq"


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


# --------------------------------------------------------------------------------------------
# Escapes
# --------------------------------------------------------------------------------------------


def test_simple_escapes_yield_their_characters():
    assert outputs(r'"\"\\\/\b\f\n\r\t"') == ['"\\/\b\f\n\r\t']


def test_unicode_escape_yields_its_codepoint():
    assert outputs(r'"\u00e9"') == ["\u00e9"]


def test_surrogate_pair_yields_one_supplementary_codepoint():
    assert outputs(r'"\ud83d\ude00"') == ["\U0001f600"]


def test_raw_newline_inside_a_string_is_literal():
    assert outputs('"a\nb"') == ["a\nb"]


def test_string_without_escapes_is_unchanged():
    assert outputs('"plain"') == ["plain"]


# --------------------------------------------------------------------------------------------
# Interpolation converts each output as tostring does
# --------------------------------------------------------------------------------------------


def test_interpolated_structure_becomes_its_compact_json_text():
    payload = {"k": [1, None, True]}
    assert outputs(r'"\(.)"', payload) == ['{"k":[1,null,true]}']


def test_interpolated_string_is_not_quoted_again():
    assert outputs(r'"\(.)"', "plain text") == ["plain text"]


def test_interpolated_number_is_written_as_json_text():
    assert outputs(r'"n=\(3)"') == ["n=3"]


def test_nested_interpolation_inside_interpolation():
    assert outputs(r'"a\("b\(1+1)c")d"') == ["ab2cd"]


def test_interpolation_may_contain_a_string_with_parentheses():
    assert outputs(r'"x\(")")y"') == ["x)y"]


def test_interpolation_may_contain_braces_and_brackets():
    assert outputs(r'"\({a:[1]})"') == ['{"a":[1]}']


# --------------------------------------------------------------------------------------------
# Multi-output interpolation order and empty interpolation
# --------------------------------------------------------------------------------------------


def test_later_interpolation_is_the_outer_loop():
    assert outputs(r'"\(1,2)-\(3,4)"') == ["1-3", "2-3", "1-4", "2-4"]


def test_interpolation_with_no_output_makes_the_string_yield_nothing():
    assert outputs(r'"a\([][])"') == []


# --------------------------------------------------------------------------------------------
# Format prefix: @text is tostring, and it never escapes the literal text
# --------------------------------------------------------------------------------------------


def test_text_format_applies_to_interpolated_outputs_only():
    assert outputs(r'@text "v=\(.)"', 7) == ["v=7"]


def test_text_format_leaves_literal_text_alone():
    assert outputs(r'@text "a\"b"') == ['a"b']


def test_bare_text_format_is_tostring():
    assert outputs("@text", [1]) == ["[1]"]


def test_format_other_than_text_formats_each_interpolated_value_only():
    assert outputs(r'@base64 "x\(.)"', "a") == ["xYQ=="]


# --------------------------------------------------------------------------------------------
# Interpolated strings in key and field positions
# --------------------------------------------------------------------------------------------


def test_interpolated_object_key():
    assert outputs(r'{"a\(1+1)": 3}') == [{"a2": 3}]


def test_interpolated_string_in_shorthand_object_key():
    assert outputs(r'{"a$\(1+1)"}') == [{"a$2": None}]


def test_interpolated_field_name_access():
    assert outputs(r'."a\(1)"', {"a1": 5}) == [5]


# --------------------------------------------------------------------------------------------
# Invalid escapes and unterminated strings are compile errors
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("program", [r'"\q"', r'"\u12"', '"abc', r'"\(1"'])
def test_invalid_string_is_a_compile_error(program):
    with pytest.raises(CompileError):
        compile_program(program)


def test_invalid_escape_exits_three_with_no_output_on_the_command_line():
    result = subprocess.run(
        [str(JQ), "-c", r'"\q"'], input=b"null", capture_output=True, timeout=30
    )
    assert result.returncode == 3
    assert result.stdout == b""


def test_run_time_error_inside_an_interpolation_propagates():
    with pytest.raises(JqError):
        outputs(r'"\(1 + "a")"')
