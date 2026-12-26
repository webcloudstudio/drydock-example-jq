"""BLT-005: string search, prefix and suffix, trimming, joining, case and codepoint builtins.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises.
"""

from __future__ import annotations

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import compile_program


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value=None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


# --------------------------------------------------------------------------------------------
# startswith, endswith, ltrimstr, rtrimstr, trimstr
# --------------------------------------------------------------------------------------------


def test_startswith_and_endswith_return_booleans():
    assert outputs('[startswith("ab"), endswith("bc")]', "abc") == [[True, True]]


def test_startswith_of_a_non_string_is_a_runtime_error():
    assert error_value("startswith(1)", "a") == "startswith() requires string inputs"


def test_endswith_of_a_non_string_is_a_runtime_error():
    assert error_value("endswith(1)", "a") == "endswith() requires string inputs"


def test_ltrimstr_removes_a_matching_prefix_only():
    assert outputs('[.[]|ltrimstr("foo")]', ["fo", "foo", "barfoo", "foobar"]) == [
        ["fo", "", "barfoo", "bar"]
    ]


def test_rtrimstr_removes_a_matching_suffix_only():
    assert outputs('rtrimstr("bar")', "foobar") == ["foo"]


def test_empty_affix_leaves_the_string_unchanged():
    assert outputs('[ltrimstr(""), rtrimstr("")]', "xx") == [["xx", "xx"]]


def test_trimstr_removes_both_ends():
    assert outputs('trimstr("ab")', "abcab") == ["c"]


# --------------------------------------------------------------------------------------------
# trim, ltrim, rtrim
# --------------------------------------------------------------------------------------------


def test_trim_removes_ascii_and_unicode_whitespace_at_both_ends():
    assert outputs("trim", " \t\n\u00a0x\u3000 ") == ["x"]


def test_trim_keeps_control_characters_that_are_not_whitespace():
    assert outputs("trim", "\x1fabc\x1f") == ["\x1fabc\x1f"]


def test_ltrim_and_rtrim_each_remove_one_side():
    assert outputs("[ltrim, rtrim]", "  a  ") == [["a  ", "  a"]]


def test_trim_of_a_non_string_is_a_runtime_error():
    assert error_value("trim", 1) == "trim input must be a string"


# --------------------------------------------------------------------------------------------
# indices, index, rindex, _strindices
# --------------------------------------------------------------------------------------------


def test_strindices_counts_codepoints_and_includes_overlaps():
    assert outputs('_strindices("aa")', "aaa") == [[0, 1]]


def test_strindices_with_empty_needle_is_empty():
    assert outputs('_strindices("")', "abc") == [[]]


def test_strindices_counts_offsets_in_codepoints_not_bytes():
    assert outputs('indices("o")', "\U0001f1ec\U0001f1e7oo") == [[2, 3]]


def test_indices_of_a_string_uses_codepoint_offsets():
    assert outputs('indices(", ")', "a,b, cd,e, fgh, ijkl") == [[3, 9, 14]]


def test_index_and_rindex_give_first_and_last_occurrence():
    assert outputs('[index("aba"), rindex("aba")]', "xababababax") == [[1, 7]]


def test_index_of_an_absent_string_is_null():
    assert outputs('index("z")', "abc") == [None]


def test_indices_of_an_array_element_gives_every_position():
    assert outputs("indices(1)", [0, 1, 1, 2, 3, 4, 1, 5]) == [[1, 2, 6]]


def test_indices_of_a_subarray_gives_each_start_position():
    assert outputs("indices([1,2])", [0, 1, 2, 3, 1, 4, 2, 5, 1, 2, 6, 7]) == [[1, 8]]


def test_indices_of_an_empty_subarray_is_empty():
    assert outputs("indices([])", [1, 2]) == [[]]


def test_strindices_of_a_non_string_is_a_runtime_error():
    assert error_value('_strindices("abc")', 123) == (
        'number (123) cannot be searched, as it is not a string'
    )


def test_strindices_with_a_non_string_needle_is_a_runtime_error():
    assert error_value("_strindices(123)", "abc") == "number (123) is not a string"


# --------------------------------------------------------------------------------------------
# join
# --------------------------------------------------------------------------------------------


def test_join_writes_null_as_empty_and_numbers_and_booleans_compactly():
    assert outputs('join(",")', ["1", 2, True, False, 3.4, None]) == ["1,2,true,false,3.4,"]


def test_join_of_an_empty_array_is_an_empty_string():
    assert outputs('join(",")', []) == [""]


def test_join_with_multi_output_separator_yields_one_result_per_separator():
    assert outputs('join(",", "/")', ["a", "b"]) == ["a,b", "a/b"]


def test_join_of_an_object_element_is_an_addition_error():
    assert error_value('join(",")', ["1", {"a": 1}]).startswith("string (\"1,\") and object")


# --------------------------------------------------------------------------------------------
# Case
# --------------------------------------------------------------------------------------------


def test_ascii_case_changes_only_ascii_letters():
    assert outputs("[ascii_downcase, ascii_upcase]", "aÉz") == [["aÉz", "AÉZ"]]


def test_ascii_downcase_of_a_non_string_is_a_runtime_error():
    assert error_value("ascii_downcase", 1) == "ascii_downcase input must be a string"


# --------------------------------------------------------------------------------------------
# explode and implode
# --------------------------------------------------------------------------------------------


def test_explode_returns_codepoints():
    assert outputs("explode", "a\U0001f600") == [[97, 0x1F600]]


def test_implode_replaces_out_of_range_and_surrogate_codepoints():
    assert outputs("implode", [-1, 0, 1, 2, 1114111, 1114112, 55296, 57344]) == [
        "\ufffd\x00\x01\x02\U0010ffff\ufffd\ufffd\ue000"
    ]


def test_implode_truncates_fractions_toward_zero():
    assert outputs("implode", [65.9, 66.1]) == ["AB"]


def test_implode_of_a_non_array_is_a_runtime_error():
    assert error_value("implode", "a") == "implode input must be an array"


def test_implode_of_a_non_numeric_element_names_it():
    assert error_value("implode", ["a"]) == "string (\"a\") can't be imploded, unicode codepoint needs to be numeric"


def test_implode_of_nan_is_a_runtime_error():
    assert error_value("[nan] | implode") == (
        "number (null) can't be imploded, unicode codepoint needs to be numeric"
    )


def test_implode_inverts_explode_on_valid_codepoints():
    assert outputs("implode | explode", [65, 0x1F600]) == [[65, 0x1F600]]
