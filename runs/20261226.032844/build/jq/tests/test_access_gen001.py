"""GEN-001: field access, index, iteration, optional forms, pipe and comma as ordered streams.

Each test runs a program in-process and reads back the outputs it yields, or the ``JqError`` it
raises. Outputs are compared as parsed JSON values, never as text.
"""

from __future__ import annotations

import math

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import _element, compile_program


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value=None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


# --------------------------------------------------------------------------------------------
# Field access and string keys
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program",
    [".foo", '."foo"', '.["foo"]'],
)
def test_field_forms_are_equivalent_on_objects(program):
    assert outputs(program, {"foo": 42}) == [42]


def test_missing_key_yields_null():
    assert outputs(".nope", {"foo": 1}) == [None]


def test_field_chains_apply_left_to_right():
    assert outputs(".foo.bar", {"foo": {"bar": 42}}) == [42]


def test_quoted_field_chains_apply_left_to_right():
    assert outputs('."foo"."bar"', {"foo": {"bar": 42}}) == [42]


def test_field_on_null_yields_null():
    assert outputs(".a.b", None) == [None]


def test_string_key_on_null_yields_null():
    assert outputs('."a"', None) == [None]


def test_field_on_a_number_raises_with_jq_message():
    message = error_value(".a", 1)
    assert message == 'Cannot index number with string ("a")'


def test_field_on_an_array_raises():
    assert error_value(".a", [1]) == 'Cannot index array with string ("a")'


def test_field_on_a_boolean_raises():
    assert error_value(".a", True) == 'Cannot index boolean with string ("a")'


def test_error_message_truncates_a_long_key_like_describe():
    key = "k" * 60
    message = error_value("." + key, 1)
    assert message.startswith("Cannot index number with string (")
    assert "..." in message
    assert len(message) < 80


# --------------------------------------------------------------------------------------------
# Index
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, value, expected",
    [
        (".[0]", [1, 2, 3], [1]),
        (".[2]", [1, 2, 3], [3]),
        (".[-1]", [1, 2, 3], [3]),
        (".[-3]", [1, 2, 3], [1]),
        (".[-2]", [1, 2, 3], [2]),
        (".[3]", [1, 2, 3], [None]),
        (".[-4]", [1, 2, 3], [None]),
        (".[]", [], []),
        (".[1.7]", [1, 2, 3], [2]),
        (".[-1.5]", [1, 2, 3], [3]),
        (".[0]", [], [None]),
    ],
)
def test_array_index_rules(program, value, expected):
    assert outputs(program, value) == expected


def test_index_on_null_yields_null():
    assert outputs(".[0]", None) == [None]


def test_number_index_on_an_object_raises():
    assert error_value(".[0]", {}) == "Cannot index object with number (0)"


def test_string_index_on_an_array_raises():
    assert error_value('.["a"]', [1]) == 'Cannot index array with string ("a")'


def test_index_on_a_string_raises():
    assert error_value(".[0]", "abc") == 'Cannot index string with number (0)'


def test_element_of_nan_index_yields_null():
    assert _element([1, 2], math.nan) is None


def test_element_of_infinite_index_yields_null():
    assert _element([1, 2], math.inf) is None
    assert _element([1, 2], -math.inf) is None


def test_index_expression_is_evaluated_against_the_whole_input():
    assert outputs(".foo[.baz]", {"foo": {"bar": 4}, "baz": "bar"}) == [4]


def test_index_key_on_an_absent_key_yields_null():
    assert outputs(".foo[.baz]", {"foo": {"bar": 4}, "baz": "x"}) == [None]


# --------------------------------------------------------------------------------------------
# Generator keys and targets: key is the outer loop, target the inner
# --------------------------------------------------------------------------------------------


def test_generator_key_yields_one_result_per_key_in_order():
    assert outputs(".[4,2]", ["a", "b", "c", "d", "e"]) == ["e", "c"]


def test_generator_target_and_key_order_is_key_outer():
    value = {"a": [1, 2], "b": [3, 4]}
    assert outputs("(.a,.b)[0,1]", value) == [1, 3, 2, 4]


def test_generator_target_with_single_key():
    assert outputs("(.a,.b)[0]", {"a": [1], "b": [2]}) == [1, 2]


# --------------------------------------------------------------------------------------------
# Iteration
# --------------------------------------------------------------------------------------------


def test_iteration_yields_array_elements_in_order():
    assert outputs(".[]", [1, "two", None]) == [1, "two", None]


def test_iteration_yields_object_values_in_insertion_order():
    assert outputs(".[]", {"z": 1, "a": 2}) == [1, 2]


def test_iteration_over_empty_containers_yields_nothing():
    assert outputs(".[]", []) == []
    assert outputs(".[]", {}) == []


def test_iteration_of_null_raises():
    assert error_value(".[]", None) == "Cannot iterate over null (null)"


def test_iteration_of_a_number_raises_with_describe_form():
    assert error_value(".[]", 1) == "Cannot iterate over number (1)"


def test_iteration_of_a_string_raises():
    assert error_value(".[]", "ab") == 'Cannot iterate over string ("ab")'


def test_iteration_stream_can_be_stopped_early():
    stream = compile_program(".[]").run([1, 2, 3])
    assert next(stream) == 1


# --------------------------------------------------------------------------------------------
# Optional forms
# --------------------------------------------------------------------------------------------


def test_optional_iteration_of_a_non_container_yields_nothing():
    assert outputs(".[]?", 5) == []


def test_optional_field_on_a_non_object_yields_nothing():
    assert outputs(".a?", 5) == []


def test_optional_field_on_an_object_yields_the_value():
    assert outputs(".a?", {"a": 1}) == [1]


def test_optional_index_on_a_number_key_for_a_non_array_yields_nothing():
    assert outputs(".[0]?", {}) == []


def test_optional_suffix_on_a_field_skips_the_failing_element_and_keeps_the_rest():
    assert outputs(".[].a?", [{"a": 1}, 2, {"a": 3}]) == [1, 3]


def test_optional_iteration_then_unsuppressed_field_raises_after_earlier_outputs():
    stream = compile_program(".[]? | .a").run([{"a": 1}, 2, {"a": 3}])
    assert next(stream) == 1
    with pytest.raises(JqError):
        next(stream)


def test_optional_suffix_does_not_suppress_an_error_in_the_key():
    # The key `.a` is evaluated against the array and raises while it is computed; that error is
    # not the index operation's own, so the ``?`` does not suppress it.
    assert error_value(".[.a]?", [1]) == 'Cannot index array with string ("a")'


def test_optional_suffix_does_not_suppress_an_error_in_the_target():
    # ``.a`` on a number is the target of ``.b``; its error is not suppressed by ``.b?``.
    assert error_value(".a.b?", 1) == 'Cannot index number with string ("a")'


def test_optional_suffix_applies_to_the_following_operation_only():
    assert error_value(".a?.b", {"a": 1}) == 'Cannot index number with string ("b")'


def test_double_optional_suffix_is_accepted():
    assert outputs(".a??", 5) == []


# --------------------------------------------------------------------------------------------
# Pipe and comma
# --------------------------------------------------------------------------------------------


def test_pipe_runs_the_right_side_once_per_left_output_in_order():
    assert outputs(".[] | .a", [{"a": 1}, {"a": 2}]) == [1, 2]


def test_pipe_multiplies_generator_outputs():
    assert outputs("(.a,.b) | .[0]", {"a": [1], "b": [2]}) == [1, 2]


def test_pipe_keeps_outputs_produced_before_a_run_time_error():
    stream = compile_program(".[] | .a").run([{"a": 1}, 2, {"a": 3}])
    assert next(stream) == 1
    with pytest.raises(JqError):
        next(stream)


def test_comma_yields_all_left_outputs_then_all_right_outputs():
    assert outputs("1,1") == [1, 1]
    assert outputs("1,.", None) == [1, None]


def test_comma_of_accesses_keeps_order_and_multiplicity():
    assert outputs(".a, .[0]", None) == [None, None]
    assert outputs(".[5], .[-5]", [1]) == [None, None]


def test_comma_is_lazy_and_stops_after_the_first_output():
    stream = compile_program(".[], 99").run([1, 2])
    assert next(stream) == 1


def test_error_on_the_left_of_a_comma_prevents_the_right_side():
    with pytest.raises(JqError):
        outputs(".[], .a", 1)


def test_pipe_and_comma_nest_with_correct_precedence():
    assert outputs(".[] | .a, .b", [{"a": 1, "b": 2}]) == [1, 2]
