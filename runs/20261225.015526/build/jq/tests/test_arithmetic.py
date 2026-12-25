"""CORE-004: arithmetic operators and negation by type (jqi.ops.arithmetic, jqi.errors.describe).

Each test compiles a program, runs it on an input and compares the returned values with the expected
values. Failure tests check the exception type and, where the message is declared, the value it
carries. Nothing here reads standard output.
"""

import math

import pytest

from jqi.compiler import compile_program
from jqi.errors import JqError, describe
from jqi.ops.arithmetic import (
    BINARY_OPERATORS,
    add,
    divide,
    is_number,
    modulo,
    multiply,
    subtract,
    values_equal,
)
from jqi.values import JNum


def run(program, value=None):
    return list(compile_program(program)(value))


def raises(program, value=None) -> JqError:
    with pytest.raises(JqError) as caught:
        run(program, value)
    return caught.value


# --- addition --------------------------------------------------------------------------------


def test_addition_of_two_numbers_is_their_sum():
    assert run(". + 1", 1.0) == [2]


def test_addition_of_number_literals_is_a_plain_double():
    (only,) = run("1 + 1")
    assert only == 2
    assert type(only) is float


def test_null_on_the_left_of_addition_yields_the_right_operand():
    assert run("null + .", "x") == ["x"]


def test_null_on_the_right_of_addition_yields_the_left_operand():
    assert run(". + null", {"a": 1}) == [{"a": 1}]


def test_null_plus_null_is_null():
    assert run("null + null") == [None]


def test_strings_concatenate():
    assert run('"ab" + "cd"') == ["abcd"]


def test_arrays_concatenate_in_order():
    assert run("[1, 2] + [3]") == [[1, 2, 3]]


def test_objects_merge_shallowly_and_the_right_side_wins():
    assert run('{"a": 1, "b": {"x": 1}} + {"b": 2, "c": 3}') == [{"a": 1, "b": 2, "c": 3}]


def test_addition_of_a_boolean_and_a_number_raises():
    assert isinstance(raises("true + 1").value, str)


def test_addition_of_a_string_and_a_number_raises():
    raises('"a" + 1')


def test_addition_of_arrays_and_objects_raises():
    raises("[1] + {}")


def test_addition_of_a_boolean_and_null_is_the_boolean_because_null_is_the_identity():
    assert run("true + null") == [True]


def test_addition_of_two_booleans_raises():
    raises("true + false")


def test_add_helper_adds_numbers():
    assert add(2.0, 3.0) == 5.0


# --- subtraction -----------------------------------------------------------------------------


def test_subtraction_of_numbers_is_their_difference():
    assert run("5 - 2") == [3]


def test_subtraction_of_a_negative_literal():
    assert run("2 - (-1)") == [3]


def test_array_difference_keeps_left_order_and_every_non_matching_element():
    assert run("[1, 2, 3, 2, 1] - [2]") == [[1, 3, 1]]


def test_array_difference_removes_nothing_when_the_right_is_empty():
    assert run("[3, 1] - []") == [[3, 1]]


def test_array_difference_compares_structurally():
    assert run('[[1], {"a": 2}, "x"] - [[1], {"a": 2}]') == [["x"]]


def test_array_difference_does_not_treat_a_boolean_as_the_number_it_resembles():
    assert run("[1, 0] - [true, false]") == [[1, 0]]


def test_subtraction_of_a_string_raises():
    raises('"a" - "a"')


def test_subtraction_of_null_raises():
    raises("null - 1")


def test_subtraction_of_an_array_and_a_number_raises():
    raises("[1] - 1")


def test_subtract_helper_is_array_difference_for_arrays():
    assert subtract([1.0, 2.0], [1.0]) == [2.0]


def test_values_equal_separates_a_number_from_a_boolean():
    assert not values_equal(1.0, True)
    assert not values_equal(0.0, False)


def test_values_equal_treats_a_number_and_its_literal_spelling_as_the_same():
    assert values_equal(JNum(1.0, "1.0"), 1.0)


def test_values_equal_on_null_is_only_null():
    assert values_equal(None, None)
    assert not values_equal(None, False)


def test_values_equal_on_objects_ignores_key_order():
    assert values_equal({"a": 1.0, "b": 2.0}, {"b": 2.0, "a": 1.0})


# --- multiplication --------------------------------------------------------------------------


def test_multiplication_of_numbers_is_their_product():
    assert run(". * 3", 4.0) == [12]


def test_multiplication_by_zero_is_zero():
    assert run("0 * 5") == [0]


def test_string_repeated_by_a_number_on_the_right():
    assert run('"ab" * 3') == ["ababab"]


def test_string_repeated_by_a_number_on_the_left():
    assert run('3 * "ab"') == ["ababab"]


def test_string_repeated_zero_times_is_empty():
    assert run('"ab" * 0') == [""]


def test_string_repeated_by_a_fraction_truncates_to_zero_and_is_empty():
    assert run('"ab" * 0.5') == [""]


def test_string_repeated_by_a_fraction_truncates_toward_zero():
    assert run('"ab" * 2.9') == ["abab"]


def test_string_repeated_by_a_negative_count_is_null():
    assert run('"ab" * -1') == [None]


def test_string_repeated_by_a_nan_count_is_null():
    assert run('"ab" * .', math.nan) == [None]


def test_empty_string_repeated_any_number_of_times_is_empty():
    assert run('"" * 1000000000') == [""]


def test_empty_string_repeated_by_infinity_is_empty():
    assert run('"" * .', math.inf) == [""]


def test_string_repeated_by_infinity_raises_because_the_result_is_too_long():
    assert raises('"a" * .', math.inf).value == "Repeat string result too long"


def test_string_repeat_past_the_byte_limit_raises_without_allocating():
    error = raises('"abc" * 1000000000')
    assert error.value == "Repeat string result too long"


def test_string_repeat_length_counts_utf8_bytes_not_codepoints():
    # One codepoint of three UTF-8 bytes, repeated so the byte total reaches the limit.
    error = raises('"\u2606" * 1000000000')
    assert error.value == "Repeat string result too long"


def test_object_multiplication_merges_recursively():
    assert run('{"a": {"b": 1, "c": 2}, "d": 1} * {"a": {"b": 3}, "d": {"x": 1}}') == [
        {"a": {"b": 3, "c": 2}, "d": {"x": 1}}
    ]


def test_object_multiplication_keeps_left_keys_then_adds_new_keys():
    assert run('{"a": 1, "b": 2} * {"c": 3, "a": 4}') == [{"a": 4, "b": 2, "c": 3}]


def test_object_multiplication_with_an_object_on_one_side_only_raises():
    raises('{"a": 1} * 2')


def test_multiplication_of_null_raises():
    raises(". * null", 1)


def test_multiplication_of_two_strings_raises():
    raises('"a" * "b"')


def test_multiply_helper_multiplies_floats():
    assert multiply(2.0, 4.0) == 8.0


# --- division --------------------------------------------------------------------------------


def test_division_of_numbers_is_their_quotient():
    assert run(". / 4", 2.0) == [0.5]


def test_division_by_a_zero_divisor_raises_a_runtime_error():
    raises("1 / .", 0)


def test_division_by_negative_zero_raises():
    raises("1 / -0")


def test_division_by_a_zero_literal_raises_because_it_is_a_runtime_error():
    raises("1/0")


def test_division_of_a_string_by_a_string_splits_on_every_occurrence():
    assert run('"a,b,,c" / ","') == [["a", "b", "", "c"]]


def test_division_of_an_empty_string_yields_an_empty_array():
    assert run('"" / ","') == [[]]


def test_division_by_an_empty_separator_yields_the_codepoints():
    assert run('"a\u2606" / ""') == [["a", "\u2606"]]


def test_division_by_a_separator_absent_from_the_string_yields_one_field():
    assert run('"abc" / "x"') == [["abc"]]


def test_division_of_a_number_by_a_string_raises():
    raises('1 / "a"')


def test_division_of_null_raises():
    raises("null / 1")


def test_divide_helper_splits_strings():
    assert divide("a-b", "-") == ["a", "b"]


def test_quotient_overflowing_a_double_is_infinity_not_an_internal_failure():
    (only,) = run("1e308 / 1e-10")
    assert math.isinf(only)


# --- remainder -------------------------------------------------------------------------------


def test_remainder_of_positive_integers():
    assert run("25 % 7") == [4]


def test_remainder_of_large_integers():
    assert run("49732 % 472") == [172]


def test_remainder_takes_the_sign_of_a_negative_dividend():
    assert run("-7 % 3") == [-1]


def test_remainder_takes_the_sign_of_a_positive_dividend_with_a_negative_divisor():
    assert run("7 % -3") == [1]


def test_remainder_of_two_negatives_is_negative_with_the_dividend_sign():
    assert run("-7 % -3") == [-1]


def test_remainder_truncates_operands_toward_zero_before_dividing():
    assert run("7.9 % 2.9") == [1]


def test_remainder_by_a_divisor_that_truncates_to_zero_raises():
    raises("1 % 0.5")


def test_remainder_by_zero_raises():
    raises("1 % .", 0)


def test_remainder_by_minus_one_is_zero():
    assert run("7 % -1") == [0]


def test_remainder_of_a_nan_operand_is_nan():
    (only,) = run(". % 2", math.nan)
    assert math.isnan(only)


def test_remainder_with_an_infinite_dividend_uses_the_saturated_integer():
    # Infinity saturates to 2**63 - 1, which is 1 modulo 2.
    assert run(". % 2", math.inf) == [1]


def test_remainder_with_an_infinite_divisor_uses_the_saturated_integer():
    assert run("5 % .", math.inf) == [5]


def test_remainder_of_a_string_raises():
    raises('"a" % 2')


def test_modulo_helper_is_zero_for_minus_one():
    assert modulo(9.0, -1.0) == 0.0


# --- negation (CORE-004 keeps the unary rule for every type) --------------------------------


def test_negation_of_a_number_inside_arithmetic():
    assert run("-(2 * 3)") == [-6]


def test_negation_of_a_boolean_raises_because_a_boolean_is_not_a_number():
    raises("-true")


# --- operand order: the right operand is the outer loop --------------------------------------


def test_right_operand_is_the_outer_loop_for_subtraction():
    assert run("(10, 20) - (1, 2)") == [9, 19, 8, 18]


def test_right_operand_is_the_outer_loop_for_multiplication():
    assert run("(1, 2) * (10, 20)") == [10, 20, 20, 40]


def test_array_of_cartesian_operands_keeps_right_outer_order():
    assert run("[(.[0][]) - (.[1][])]", [[10.0, 20.0], [1.0, 2.0]]) == [[9, 19, 8, 18]]


def test_both_operands_see_the_same_input():
    assert run("(.a, .b) + (.a, .b)", {"a": 1.0, "b": 10.0}) == [2, 11, 11, 20]


def test_binary_outputs_are_yielded_lazily_before_a_later_error():
    outputs = compile_program("1, (1 / .)")(0)
    assert next(outputs) == 1
    with pytest.raises(JqError):
        next(outputs)


def test_binary_operator_table_covers_the_five_arithmetic_tokens():
    assert set(BINARY_OPERATORS) == {"+", "-", "*", "/", "%"}


def test_error_message_embeds_a_describe_of_each_operand():
    assert raises("{} - 1").value == "object ({}) and number (1) cannot be subtracted"


def test_error_carries_a_string_value():
    assert isinstance(raises("[] % []").value, str)


# --- describe --------------------------------------------------------------------------------


def test_describe_shows_a_number_in_its_double_form():
    assert describe(0.0) == "number (0)"


def test_describe_writes_a_number_from_its_double_not_its_literal():
    assert describe(JNum(1.0, "1.000")) == "number (1)"


def test_describe_shows_a_short_string_whole():
    assert describe("abc") == 'string ("abc")'


def test_describe_shows_null_true_and_false():
    assert describe(None) == "null (null)"
    assert describe(True) == "boolean (true)"
    assert describe(False) == "boolean (false)"


def test_describe_shows_a_dump_of_exactly_29_bytes_whole():
    value = "a" * 27  # dump is 27 letters plus two quotes: 29 bytes
    assert describe(value) == 'string ("' + "a" * 27 + '")'


def test_describe_cuts_a_long_string_on_its_25_byte_budget_keeping_the_quote():
    # The 25 bytes include the opening quote, so 24 letters survive the cut.
    text = describe("a" * 40)
    assert text == 'string ("' + "a" * 24 + '...")'


def test_describe_keeps_the_longest_whole_codepoint_prefix_for_a_wide_string():
    text = describe("x" * 4 + "\u2606" * 8)
    assert text == 'string ("xxxx' + "\u2606" * 6 + '...")'


def test_describe_cuts_a_long_array_on_its_budget_and_keeps_the_bracket():
    text = describe([1] * 20)
    assert text.endswith("...])")
    assert text.startswith("array ([1,1,")


def test_describe_cuts_a_long_object_and_keeps_the_brace():
    text = describe({f"k{index}": index for index in range(10)})
    assert text.startswith("object ({")
    assert text.endswith("...})")


def test_describe_cuts_a_long_number_on_the_26_byte_scalar_budget_without_a_closing_character():
    # 1.2345678901234567e30 dumps as 31 digits: over 29 bytes, and a number has no closing character.
    text = describe(1.2345678901234567e30)
    assert text == "number (" + "12345678901234567000000000" + "...)"
    assert len("12345678901234567000000000".encode("utf-8")) == 26


def test_describe_scalar_budget_is_26_bytes_before_the_ellipsis():
    shown = describe(1.2345678901234567e30).removeprefix("number (").removesuffix("...)")
    assert len(shown.encode("utf-8")) == 26


def test_describe_uses_the_type_name_of_a_boolean_not_number():
    assert describe(True).startswith("boolean")


def test_is_number_excludes_booleans():
    assert not is_number(True)
    assert is_number(JNum(1.0, "1"))
