"""BLT-001: type, length, keys, membership and containment builtins.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises. The executable is exercised once through a subprocess for the exit status.
"""

from __future__ import annotations

import json
import subprocess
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


def nest(depth: int) -> list:
    """An array nested ``depth`` levels deep, built without recursion so that Python's own
    recursion limit never applies to the test data."""
    value: list = []
    for _ in range(depth - 1):
        value = [value]
    return value


# --------------------------------------------------------------------------------------------
# type
# --------------------------------------------------------------------------------------------


def test_type_names_every_kind_of_value():
    assert outputs("[.[] | type]", [0, False, [], {}, None, "hello"]) == [
        ["number", "boolean", "array", "object", "null", "string"]
    ]


# --------------------------------------------------------------------------------------------
# length
# --------------------------------------------------------------------------------------------


def test_length_counts_codepoints_of_a_string():
    assert outputs("length", "a\u00e9") == [2]


def test_length_of_a_number_is_its_absolute_value():
    assert outputs("length", -5) == [5]


def test_length_of_an_array_and_an_object_is_their_size():
    assert outputs("[.[] | length]", [[1, 2], {"a": 2}]) == [[2, 1]]


def test_length_of_null_is_zero():
    assert outputs("length", None) == [0]


def test_length_of_a_boolean_raises():
    assert error_value("length", True) == "boolean (true) has no length"


# --------------------------------------------------------------------------------------------
# utf8bytelength
# --------------------------------------------------------------------------------------------


def test_utf8bytelength_counts_bytes_not_codepoints():
    assert outputs("utf8bytelength", "a\u00e9\u20ac") == [6]


def test_utf8bytelength_of_the_empty_string_is_zero():
    assert outputs("utf8bytelength", "") == [0]


def test_utf8bytelength_of_a_non_string_raises_with_its_description():
    assert error_value("utf8bytelength", 1) == "number (1) only strings have UTF-8 byte length"


# --------------------------------------------------------------------------------------------
# keys and keys_unsorted
# --------------------------------------------------------------------------------------------


def test_keys_are_sorted_in_codepoint_order():
    assert outputs("keys", {"b": 1, "a": 2, "B": 3}) == [["B", "a", "b"]]


def test_keys_unsorted_keeps_insertion_order():
    assert outputs("keys_unsorted", {"b": 1, "a": 2}) == [["b", "a"]]


def test_keys_of_an_array_are_its_indices():
    assert outputs("keys", ["x", "y"]) == [[0, 1]]


def test_keys_of_an_empty_object_is_empty():
    assert outputs("keys", {}) == [[]]


def test_keys_of_a_number_raises_with_its_description():
    assert error_value("keys", 1) == "number (1) has no keys"


def test_keys_unsorted_of_a_string_raises():
    assert error_value("keys_unsorted", "a") == 'string ("a") has no keys'


# --------------------------------------------------------------------------------------------
# has
# --------------------------------------------------------------------------------------------


def test_has_checks_a_string_key_on_an_object():
    assert outputs('[has("a"), has("b")]', {"a": None}) == [[True, False]]


def test_has_checks_an_index_on_an_array():
    assert outputs("[has(0), has(2), has(-1)]", [0, 1]) == [[True, False, False]]


def test_has_is_false_for_a_nan_index():
    assert outputs('has("nan" | fromjson)', [0, 1]) == [False]


def test_has_on_null_is_false():
    assert outputs('has("a")', None) == [False]


def test_has_with_a_key_of_the_wrong_type_raises():
    assert error_value('has("a")', 1) == "Cannot check whether number has a string key"


def test_has_of_an_object_with_a_number_key_raises():
    assert error_value("has(0)", {}) == "Cannot check whether object has a number key"


# --------------------------------------------------------------------------------------------
# in and inside
# --------------------------------------------------------------------------------------------


def test_in_tests_membership_of_the_input_in_an_object():
    assert outputs('[.[] | in({"foo": 42})]', ["foo", "bar"]) == [[True, False]]


def test_inside_tests_containment_of_the_input_in_the_argument():
    assert outputs('inside("foobar")', "bar") == [True]


# --------------------------------------------------------------------------------------------
# contains
# --------------------------------------------------------------------------------------------


def test_string_contains_a_substring():
    assert outputs('contains("bar")', "foobar") == [True]


def test_string_containment_works_with_an_embedded_nul():
    assert outputs('contains("\\u0000")', "a\u0000b") == [True]


def test_an_empty_string_is_contained_in_any_string():
    assert outputs('contains("")', "abc") == [True]


def test_array_contains_each_element_of_the_argument_in_some_element():
    assert outputs('contains(["bar"])', ["baz", "bar", "foo"]) == [True]


def test_array_does_not_contain_an_element_it_lacks():
    assert outputs('contains(["a"])', [1, 2]) == [False]


def test_nested_array_of_a_different_kind_is_not_contained():
    assert outputs('contains([["a"]])', [[1]]) == [False]


def test_object_contains_a_nested_object_argument():
    assert outputs('contains({"foo": {"baz": 1}})', {"foo": {"baz": 1, "bar": 2}}) == [True]


def test_object_does_not_contain_a_key_it_lacks():
    assert outputs('contains({"x": 1})', {"foo": 1}) == [False]


def test_scalars_are_contained_when_equal():
    assert outputs("contains(1)", 1) == [True]


def test_top_level_operands_of_different_types_raise():
    assert error_value("contains(1)", "a") == (
        'string ("a") and number (1) cannot have their containment checked'
    )


def test_top_level_true_and_false_are_different_kinds_and_raise():
    assert error_value("contains(false)", True) == (
        "boolean (true) and boolean (false) cannot have their containment checked"
    )


def test_containment_of_a_deep_value_at_shallow_depth_succeeds():
    assert outputs("[.] | contains([[]])", nest(10000)) == [True]


def test_comparing_a_value_deeper_than_the_limit_raises():
    assert error_value("[[.]] as $x | $x | contains($x)", nest(10000)) == (
        "Containment check too deep"
    )


# --------------------------------------------------------------------------------------------
# Exit status
# --------------------------------------------------------------------------------------------


def test_inspection_program_exits_zero_on_the_executable():
    result = subprocess.run(
        [str(JQ), "-c", "[.[] | type]"],
        input=json.dumps([1, "a"]),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0
    assert [json.loads(line) for line in result.stdout.splitlines()] == [["number", "string"]]


def test_runtime_inspection_error_exits_five_on_the_executable():
    result = subprocess.run(
        [str(JQ), "-c", "length"],
        input="true",
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 5
