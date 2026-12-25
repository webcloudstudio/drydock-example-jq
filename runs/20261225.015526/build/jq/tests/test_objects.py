"""CORE-003: object construction (jqi.ops.objects) through the compiler.

Each test compiles a program, runs it on an input, and compares the returned values with the
expected values. Key order is observed through ``list(obj)``, because dict equality ignores it.
Error tests check the exception type, never a message.
"""

import pytest

from jqi.compiler import compile_program
from jqi.errors import CompileError, JqError


def run(program, value=None):
    return list(compile_program(program)(value))


# --- keys ------------------------------------------------------------------------------------


def test_identifier_key_with_value():
    assert run("{a: 1}", None) == [{"a": 1}]


def test_keyword_key_with_value():
    assert run("{if: 0, and: 1}", None) == [{"if": 0, "and": 1}]


def test_string_key_with_value():
    assert run('{"b c": 2}', None) == [{"b c": 2}]


def test_parenthesized_key_uses_the_query_result():
    assert run("{(.k): 1}", {"k": "x"}) == [{"x": 1}]


def test_parenthesized_key_may_be_a_literal_string():
    assert run('{("z"): 1}', None) == [{"z": 1}]


def test_variable_key_without_binding_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("{$x}")


def test_variable_key_with_value_without_binding_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("{$x: 1}")


# --- shorthand -------------------------------------------------------------------------------


def test_identifier_shorthand_indexes_the_input():
    assert run("{a}", {"a": 5}) == [{"a": 5}]


def test_string_shorthand_indexes_the_input():
    source = {"a": "p", "b c": "q"}
    assert run('{"b c"}', source) == [{"b c": "q"}]


def test_keyword_shorthand_indexes_the_input():
    assert run("{if}", {"if": 9}) == [{"if": 9}]


def test_shorthand_on_a_missing_field_gives_null():
    assert run("{a}", {"b": 1}) == [{"a": None}]


def test_shorthand_on_null_input_gives_null_values():
    assert run("{a}", None) == [{"a": None}]


def test_shorthand_on_a_non_object_raises():
    with pytest.raises(JqError):
        run("{a}", 3)


def test_shorthand_and_explicit_pairs_mix_in_order():
    assert run("{a, b: .c}", {"a": 1, "c": 2}) == [{"a": 1, "b": 2}]


# --- values and nesting ----------------------------------------------------------------------


def test_value_is_a_full_pipeline_against_the_input():
    assert run("{out: .a | .b}", {"a": {"b": "v"}}) == [{"out": "v"}]


def test_nested_object_value():
    assert run("{a: {b: .x}}", {"x": 4}) == [{"a": {"b": 4}}]


def test_key_and_value_both_receive_the_object_input():
    assert run("{(.k): .v}", {"k": "name", "v": 7}) == [{"name": 7}]


def test_empty_value_produces_no_object():
    assert run("{a: empty}", None) == []


def test_empty_key_produces_no_object():
    assert run("{(empty): 1}", None) == []


def test_empty_in_one_pair_suppresses_the_whole_object():
    assert run("{a: empty, b: 1}", None) == []


# --- multi-output product --------------------------------------------------------------------


def test_multi_output_value_yields_one_object_per_value():
    assert run("{a: (1, 2)}", None) == [{"a": 1}, {"a": 2}]


def test_multi_output_key_yields_one_object_per_key():
    assert run('{("a", "b"): 1}', None) == [{"a": 1}, {"b": 1}]


def test_key_varies_slower_than_value_within_a_pair():
    assert run('{("a", "b"): (1, 2)}', None) == [
        {"a": 1},
        {"a": 2},
        {"b": 1},
        {"b": 2},
    ]


def test_leftmost_pair_varies_slowest():
    assert run("{a: (1, 2), b: (3, 4)}", None) == [
        {"a": 1, "b": 3},
        {"a": 1, "b": 4},
        {"a": 2, "b": 3},
        {"a": 2, "b": 4},
    ]


def test_product_over_keys_and_values_matches_the_cartesian_order():
    data = {"k": ["a", "b"], "f": ["p", "q"]}
    expected = [
        {"a": "p", "c": "x"},
        {"a": "p", "c": "y"},
        {"a": "q", "c": "x"},
        {"a": "q", "c": "y"},
        {"b": "p", "c": "x"},
        {"b": "p", "c": "y"},
        {"b": "q", "c": "x"},
        {"b": "q", "c": "y"},
    ]
    assert run('{(.k[]): .f[], c: ("x", "y")}', data) == expected


# --- duplicates and order --------------------------------------------------------------------


def test_later_duplicate_key_wins_and_keeps_first_position():
    result = run("{a: 1, b: 2, a: 3}", None)
    assert result == [{"a": 3, "b": 2}]
    assert list(result[0]) == ["a", "b"]


def test_duplicate_key_from_shorthand_and_explicit_pair():
    result = run("{a, a: 9}", {"a": 1})
    assert result == [{"a": 9}]


def test_keys_keep_insertion_order_on_output():
    result = run("{b: 1, a: 2, c: 3}", None)
    assert list(result[0]) == ["b", "a", "c"]


def test_empty_object_constructor_is_empty_object():
    assert run("{}", None) == [{}]


# --- non-string keys -------------------------------------------------------------------------


@pytest.mark.parametrize("bad_key", [1, None, True, [1], {"x": 1}])
def test_non_string_key_raises(bad_key):
    with pytest.raises(JqError):
        run("{(.k): 1}", {"k": bad_key})


def test_non_string_key_raises_after_a_valid_output_was_produced():
    outputs = []
    with pytest.raises(JqError):
        for item in compile_program("{(.k[]): 1}")({"k": ["a", 2]}):
            outputs.append(item)
    assert outputs == [{"a": 1}]


# --- laziness and partial output -------------------------------------------------------------


def test_outputs_before_a_later_runtime_error_are_produced():
    outputs = []
    with pytest.raises(JqError):
        for item in compile_program("{a: (1, .a)}")(5):
            outputs.append(item)
    assert outputs == [{"a": 1}]


def test_object_is_built_lazily_one_output_at_a_time():
    program = compile_program("{a: (1, 2)}")
    stream = program(None)
    assert next(stream) == {"a": 1}
    assert next(stream) == {"a": 2}
    with pytest.raises(StopIteration):
        next(stream)


# --- immutability ----------------------------------------------------------------------------


def test_input_object_is_not_mutated():
    source = {"a": 1, "b": 2}
    run("{a: 9, c: .b}", source)
    assert source == {"a": 1, "b": 2}


def test_each_output_is_a_fresh_object():
    first, second = run("{a: (1, 2)}", None)
    first["extra"] = True
    assert second == {"a": 2}
