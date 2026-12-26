"""BLT-006: literal splitting and the regular expression builtins.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises. The executable is exercised through a subprocess for the exit status.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import compile_program
from jqlang.regex import translate

JQ = Path(__file__).resolve().parents[1] / "jq"


def outputs(program: str, value: Any = None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value: Any = None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


def match_object(offset, string, captures):
    return {"offset": offset, "length": len(string), "string": string, "captures": captures}


def capture_object(offset, string, name):
    if string is None:
        return {"offset": -1, "length": 0, "string": None, "name": name}
    return {"offset": offset, "length": len(string), "string": string, "name": name}


# --------------------------------------------------------------------------------------------
# Acceptance assertions (AC regex-split-literal, AC regex-match-examples, AC regex-scan-split-sub,
# AC regex-unsupported-flag)
# --------------------------------------------------------------------------------------------


def test_split_on_an_empty_separator_yields_one_string_per_codepoint():
    assert outputs('split("")', "ab") == [["a", "b"]]


def test_split_on_a_literal_separator():
    assert outputs('split(",")', "a,b") == [["a", "b"]]


def test_split_of_an_empty_input_is_empty():
    assert outputs('split(",")', "") == [[]]


def test_split_of_a_non_string_input_raises_with_exit_five():
    result = subprocess.run([str(JQ), "-c", 'split(",")'], input="5\n", capture_output=True, text=True)
    assert result.returncode == 5


def test_test_with_extended_flag_ignores_whitespace_and_comments():
    program = r'.[] | test("a b c # spaces are ignored"; "ix")'
    assert outputs(program, ["xabcd", "ABC"]) == [True, True]


def test_inline_option_group_applies_to_the_rest_of_its_group():
    program = r'.[] | test("(?i)te(?-i)st")'
    assert outputs(program, ["test", "TEst", "teST", "TEST"]) == [True, True, False, False]


def test_match_with_global_flag_yields_one_object_per_match():
    word = "abc"
    text = " ".join([word, word])
    expected = [
        match_object(start, word, [capture_object(start, word, None)]) for start in (0, 4)
    ]
    assert outputs('match("(abc)+"; "g")', text) == expected


def test_match_reports_an_unmatched_named_group_with_offset_minus_one():
    text = "foo bar foo foo  foo"
    first = match_object(0, "foo bar foo", [capture_object(4, "bar", "bar123")])
    second = match_object(12, "foo  foo", [capture_object(-1, None, "bar123")])
    assert outputs('match("foo (?<bar123>bar)? foo"; "ig")', text) == [first, second]


def test_capture_builds_an_object_of_named_groups():
    assert outputs('capture("(?<a>[a-z]+)-(?<n>[0-9]+)")', "xyzzy-14") == [{"a": "xyzzy", "n": "14"}]


def test_scan_returns_each_match_with_its_groups():
    assert outputs(r'scan("(a+)(b+)")', "aabbaaabbb") == [["aa", "bb"], ["aaa", "bbb"]]


def test_split_with_a_regex_and_null_flags():
    assert outputs('split(", *"; null)', "ab, cd,ef") == [["ab", "cd", "ef"]]


def test_splits_with_a_regex_and_default_flags():
    assert outputs('[splits(", *")]', "ab,cd,   ef, gh") == [["ab", "cd", "ef", "gh"]]


def test_splits_with_empty_matches_ignored_by_the_n_flag():
    assert outputs('[splits(",? *"; "n")]', "ab,cd ef,  gh") == [["ab", "cd", "ef", "gh"]]


def test_sub_replaces_the_first_match_with_named_captures():
    assert outputs(r'sub("[^a-z]*(?<x>[a-z]+)"; "Z\(.x)"; "g")', "123abc456def") == [
        "ZabcZdef"
    ]


def test_sub_with_multiple_replacements_yields_one_result_each():
    assert outputs(r'[sub("(?<a>.)"; "\(.a|ascii_upcase)", "\(.a|ascii_downcase)")]', "aB") == [
        ["AB", "aB"]
    ]


def test_gsub_replaces_every_match():
    assert outputs(r'gsub("(?<x>.)[^a]*"; "+\(.x)-")', "Abcabc") == ["+A-+a-"]


def test_gsub_with_two_replacements_yields_two_results():
    assert outputs('[gsub("p"; "a", "b")]', "p") == [["a", "b"]]


def test_flag_l_raises_a_run_time_error_with_exit_five():
    result = subprocess.run(
        [str(JQ), "-c", 'test("a"; "l")'], input=json.dumps("a"), capture_output=True, text=True
    )
    assert result.returncode == 5


# --------------------------------------------------------------------------------------------
# split/1
# --------------------------------------------------------------------------------------------


def test_split_keeps_empty_fields_between_separators():
    assert outputs('split(",")', "a,,b,") == [["a", "", "b", ""]]


def test_split_of_a_non_string_separator_raises():
    assert error_value("split(1)", "a") == "split input and separator must be strings"


def test_split_counts_codepoints_for_an_empty_separator():
    assert outputs('split("")', "a\u00e9\U0001f600") == [["a", "\u00e9", "\U0001f600"]]


# --------------------------------------------------------------------------------------------
# _match_impl through test, match and capture
# --------------------------------------------------------------------------------------------


def test_test_without_flags_is_false_when_nothing_matches():
    assert outputs('test("x")', "abc") == [False]


def test_test_with_an_array_argument_takes_the_flags_from_the_second_element():
    assert outputs('test(["A", "i"])', "abc") == [True]


def test_match_without_global_flag_yields_only_the_first_match():
    assert outputs('match("a")', "banana") == [match_object(1, "a", [])]


def test_match_with_an_empty_match_and_global_flag_yields_every_position():
    assert [m["offset"] for m in outputs('match(""; "g")', "ab")] == [0, 1, 2]


def test_match_with_the_n_flag_skips_empty_matches():
    assert outputs('[match(""; "gn")]', "ab") == [[]]


def test_match_offsets_count_codepoints():
    assert outputs('match("b")', "\u00e9b")[0]["offset"] == 1


def test_match_captures_report_each_group_in_order():
    captures = outputs('match("(a)(b)?")', "a")[0]["captures"]
    assert captures == [capture_object(0, "a", None), capture_object(-1, None, None)]


def test_multiline_default_lets_caret_match_after_a_newline():
    assert outputs('test("^b")', "a\nb") == [True]


def test_flag_s_restricts_caret_to_the_start_of_the_string():
    assert outputs('test("^b"; "s")', "a\nb") == [False]


def test_flag_m_lets_dot_match_newline():
    assert outputs('test("a.b"; "m")', "a\nb") == [True]
    assert outputs('test("a.b")', "a\nb") == [False]


def test_flag_p_combines_s_and_m():
    assert outputs('test("a.b"; "p")', "a\nb") == [True]
    assert outputs('test("^b"; "p")', "a\nb") == [False]


def test_unknown_flag_raises():
    assert error_value('test("a"; "q")', "a") == "q is not a valid modifier string"


def test_test_of_a_non_string_input_raises():
    assert error_value('test("a")', 5) == "number (5) cannot be matched, as it is not a string"


def test_test_with_a_non_string_flags_argument_raises():
    assert error_value('test("a"; 1)', "a") == "number (1) is not a string"


def test_invalid_regex_raises_a_run_time_error_not_a_compile_error():
    with pytest.raises(JqError):
        outputs('test("(")', "a")


def test_posix_class_outside_the_supported_set_raises():
    assert "not supported" in error_value('test("[[:alpha:]]")', "a")


def test_h_escape_matches_a_hex_digit():
    assert outputs(r'test("\\h")', "f") == [True]


def test_named_back_reference_matches_the_same_text():
    assert outputs(r'test("(?<x>a)\\k<x>")', "aa") == [True]


# --------------------------------------------------------------------------------------------
# Pattern translation
# --------------------------------------------------------------------------------------------


def test_translate_rewrites_named_groups_to_python_syntax():
    assert translate("(?<n>a)", extended=False) == "(?P<n>a)"


def test_translate_leaves_lookbehind_untouched():
    assert translate("(?<=a)b", extended=False) == "(?<=a)b"


def test_translate_scopes_an_inline_option_to_its_enclosing_group():
    assert translate("(a(?i)b|c)d", extended=False) == "(a(?i:b|c))d"


def test_translate_expands_the_digit_posix_class():
    assert translate("[[:digit:]]", extended=False) == "[0-9]"


def test_translate_keeps_escaped_brackets_literal():
    assert translate(r"\[(?i)x\]", extended=False) == r"\[(?i:x\])"


# --------------------------------------------------------------------------------------------
# Offsets and types
# --------------------------------------------------------------------------------------------


def test_match_of_a_regex_argument_of_the_wrong_type_raises():
    assert error_value("match(1)", "a") == "number not a string or array"
