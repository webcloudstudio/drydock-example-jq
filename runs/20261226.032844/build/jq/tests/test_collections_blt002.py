"""BLT-002: map_values, entry conversion, add and the type selector builtins.

Each test runs a program in-process and reads back the outputs it yields or the ``JqError`` it
raises. Values are compared as parsed JSON structures, never as text.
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
# add
# --------------------------------------------------------------------------------------------


def test_add_sums_numbers():
    assert outputs("add", [1, 2, 3]) == [6]


def test_add_of_empty_array_is_null():
    assert outputs("add", []) == [None]


def test_add_concatenates_strings():
    assert outputs("add", ["a", "b", "c"]) == ["abc"]


def test_add_of_an_object_sums_its_values():
    assert outputs("add", {"a": 1, "b": 2}) == [3]


def test_add_f_reduces_the_outputs_of_f():
    assert outputs("add(.[] | . * 2)", [1, 2]) == [6]


def test_add_f_with_no_outputs_is_null():
    assert outputs("add(empty)", [1, 2]) == [None]


def test_add_f_builds_an_object_key_set():
    assert outputs("add({(.[]):1}) | keys", ["a", "b", "a"]) == [["a", "b"]]


def test_add_f_on_a_scalar_input_reduces_that_single_value():
    assert outputs("add(.)", 1) == [1]


def test_add_of_mixed_types_is_a_runtime_error():
    with pytest.raises(JqError):
        outputs("add", [1, "a"])


# --------------------------------------------------------------------------------------------
# map_values
# --------------------------------------------------------------------------------------------


def test_map_values_applies_f_to_each_array_element():
    assert outputs("map_values(. + 1)", [1, 2]) == [[2, 3]]


def test_map_values_applies_f_to_each_object_value():
    assert outputs("map_values(. * 10)", {"a": 1, "b": 2}) == [{"a": 10, "b": 20}]


def test_map_values_of_empty_array_is_empty_array():
    assert outputs("map_values(. + 1)", []) == [[]]


def test_map_values_keeps_only_the_first_output_per_value():
    assert outputs("map_values(., . + 1)", [1]) == [[1]]


def test_map_values_drops_entries_with_no_output():
    assert outputs("map_values(empty)", [1]) == [[]]


def test_map_values_drops_only_the_empty_object_entries():
    assert outputs("map_values(. // empty)", {"a": None, "b": True, "c": False}) == [
        {"b": True}
    ]


def test_map_values_on_an_object_drops_every_entry_when_f_is_empty():
    assert outputs("map_values(empty)", {"a": 1}) == [{}]


# --------------------------------------------------------------------------------------------
# to_entries / from_entries / with_entries
# --------------------------------------------------------------------------------------------


def test_to_entries_on_an_object_yields_key_value_pairs():
    assert outputs("to_entries", {"a": 1}) == [[{"key": "a", "value": 1}]]


def test_to_entries_of_empty_object_is_empty_array():
    assert outputs("to_entries", {}) == [[]]


def test_to_entries_preserves_insertion_order_of_keys():
    result = outputs("to_entries", {"b": 1, "a": 2})
    assert [entry["key"] for entry in result[0]] == ["b", "a"]


def test_from_entries_reads_key_and_value():
    assert outputs("from_entries", [{"key": "a", "value": 1}]) == [{"a": 1}]


def test_from_entries_of_empty_array_is_empty_object():
    assert outputs("from_entries", []) == [{}]


def test_from_entries_accepts_capitalised_key_and_value():
    assert outputs("from_entries", [{"Key": "a", "Value": 1}]) == [{"a": 1}]


def test_from_entries_accepts_name_field_as_key():
    assert outputs("from_entries", [{"name": "a", "value": 1}]) == [{"a": 1}]


def test_from_entries_accepts_capitalised_name_field_as_key():
    assert outputs("from_entries", [{"Name": "a", "Value": 1}]) == [{"a": 1}]


def test_from_entries_prefers_value_when_present_even_if_null():
    assert outputs("from_entries", [{"key": "a", "value": None}]) == [{"a": None}]


def test_from_entries_takes_key_from_the_first_present_key_field():
    assert outputs("from_entries", [{"key": "a", "name": "b", "value": 1}]) == [{"a": 1}]


def test_from_entries_later_entries_overwrite_earlier_ones():
    entries = [{"key": "a", "value": 1}, {"key": "a", "value": 2}]
    assert outputs("from_entries", entries) == [{"a": 2}]


def test_with_entries_identity_round_trips_an_object():
    assert outputs("with_entries(.)", {"a": 1}) == [{"a": 1}]


def test_with_entries_can_rename_keys():
    assert outputs('with_entries(.key |= "x_" + .)', {"a": 1}) == [{"x_a": 1}]


def test_with_entries_can_drop_entries():
    assert outputs("with_entries(select(.value > 1))", {"a": 1, "b": 2}) == [{"b": 2}]


# --------------------------------------------------------------------------------------------
# type selectors
# --------------------------------------------------------------------------------------------

MIXED = [1, "a", None, True, [], {}, 2]


@pytest.mark.parametrize(
    ("selector", "expected"),
    [
        ("arrays", [[]]),
        ("objects", [{}]),
        ("iterables", [[], {}]),
        ("booleans", [True]),
        ("numbers", [1, 2]),
        ("strings", ["a"]),
        ("nulls", [None]),
        ("values", [1, "a", True, [], {}, 2]),
        ("scalars", [1, "a", None, True, 2]),
    ],
)
def test_selector_emits_only_matching_values_in_order(selector, expected):
    assert outputs(f"[.[] | {selector}]", MIXED) == [expected]


def test_numbers_does_not_treat_booleans_as_numbers():
    assert outputs("[.[] | numbers]", [True, False, 0]) == [[0]]


def test_values_excludes_null_but_keeps_false():
    assert outputs("[.[] | values]", [None, False]) == [[False]]


def test_nulls_selects_only_null():
    assert outputs("[.[] | nulls]", [None, False, 0]) == [[None]]


def test_selector_on_a_single_value_emits_it_or_nothing():
    assert outputs("numbers", 3) == [3]
    assert outputs("numbers", "3") == []


def test_selector_over_an_empty_array_collects_no_values():
    assert outputs("[.[] | arrays]", []) == [[]]


# --------------------------------------------------------------------------------------------
# map stays a plain array comprehension
# --------------------------------------------------------------------------------------------


def test_map_applies_f_to_each_element():
    assert outputs("map(. + 1)", [1, 2]) == [[2, 3]]


def test_map_with_multiple_outputs_flattens_into_one_array():
    assert outputs("map(., .)", [1, 2]) == [[1, 1, 2, 2]]


def test_map_of_an_empty_array_is_empty_array():
    assert outputs("map(. + 1)", []) == [[]]
