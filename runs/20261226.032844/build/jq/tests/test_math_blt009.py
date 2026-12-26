"""BLT-009: math builtins, classification, and numeric edge behaviour.

Each test runs a program in-process and reads back the outputs it yields or the ``JqError`` it
raises. Values are compared as Python numbers, with NaN checked by ``math.isnan``. The executable
is exercised through a subprocess only where the exit status is the behaviour.
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Any

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import compile_program
from jqlang.values import Number, dumps, parse_json_text

JQ = Path(__file__).resolve().parents[1] / "jq"
INF = math.inf


def outputs(program: str, value: Any = None) -> list:
    return list(compile_program(program).run(value))


def one(program: str, value: Any = None) -> Any:
    results = outputs(program, value)
    assert len(results) == 1, results
    return results[0]


def error_value(program: str, value: Any = None) -> Any:
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


def same_number(actual: Any, expected: float) -> bool:
    """Equal doubles, with NaN equal to NaN and signed infinities compared by sign."""
    if math.isnan(expected):
        return isinstance(actual, float) and math.isnan(actual)
    return actual == expected


# --------------------------------------------------------------------------------------------
# Zero-argument functions applied to the input
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "name, argument, expected",
    [
        ("sqrt", 4.0, 2.0),
        ("floor", 1.9, 1.0),
        ("floor", -1.1, -2.0),
        ("ceil", 1.1, 2.0),
        ("trunc", -1.9, -1.0),
        ("fabs", -2.5, 2.5),
        ("cbrt", -8.0, -2.0),
        ("exp2", 3.0, 8.0),
        ("log2", 8.0, 3.0),
        ("log10", 1000.0, 3.0),
        ("log1p", 0.0, 0.0),
        ("expm1", 0.0, 0.0),
        ("atan", 1.0, math.pi / 4),
        ("sin", 0.0, 0.0),
        ("cos", 0.0, 1.0),
        ("tan", 0.0, 0.0),
        ("asin", 1.0, math.pi / 2),
        ("acos", 1.0, 0.0),
        ("sinh", 0.0, 0.0),
        ("cosh", 0.0, 1.0),
        ("tanh", 0.0, 0.0),
        ("asinh", 0.0, 0.0),
        ("acosh", 1.0, 0.0),
        ("atanh", 0.0, 0.0),
        ("erf", 0.0, 0.0),
        ("erfc", 0.0, 1.0),
        ("exp", 0.0, 1.0),
        ("exp10", 2.0, 100.0),
        ("gamma", 1.0, 0.0),
        ("lgamma", 1.0, 0.0),
        ("tgamma", 5.0, 24.0),
        ("significand", 8.0, 1.0),
        ("significand", 0.75, 1.5),
        ("logb", 8.0, 3.0),
        ("logb", 0.75, -1.0),
        ("rint", 2.5, 2.0),
        ("rint", 3.5, 4.0),
        ("nearbyint", -2.5, -2.0),
        ("round", 2.5, 3.0),
        ("round", -2.5, -3.0),
        ("round", 0.49999999999999994, 0.0),
    ],
)
def test_unary_math_matches_the_c_library(name, argument, expected):
    assert math.isclose(one(name, argument), expected, rel_tol=1e-12, abs_tol=1e-15)


@pytest.mark.parametrize("argument", [-1.0, -0.5])
def test_sqrt_of_a_negative_number_is_nan(argument):
    assert math.isnan(one("sqrt", argument))


def test_log_of_zero_is_negative_infinity():
    assert one("log", 0.0) == -INF


def test_log_of_a_negative_number_is_nan():
    assert math.isnan(one("log", -1.0))


def test_log2_and_log10_of_zero_are_negative_infinity():
    assert one("log2", 0.0) == -INF
    assert one("log10", 0.0) == -INF


def test_log1p_of_minus_one_is_negative_infinity():
    assert one("log1p", -1.0) == -INF


def test_atanh_of_one_is_positive_infinity_and_of_minus_one_is_negative():
    assert one("atanh", 1.0) == INF
    assert one("atanh", -1.0) == -INF


@pytest.mark.parametrize("name", ["sin", "cos", "tan"])
def test_trigonometry_of_infinity_is_nan(name):
    assert math.isnan(one(name, INF))


def test_exp_overflow_is_positive_infinity():
    assert one("exp", 1000.0) == INF


def test_exp10_overflow_is_positive_infinity():
    assert one("exp10", 400.0) == INF


def test_cosh_overflow_is_positive_infinity():
    assert one("cosh", 1000.0) == INF


def test_sinh_overflow_keeps_the_sign_of_the_input():
    assert one("sinh", 1000.0) == INF
    assert one("sinh", -1000.0) == -INF


def test_tgamma_of_zero_keeps_the_sign_of_zero():
    assert one("tgamma", 0.0) == INF
    assert one("tgamma", -0.0) == -INF


def test_tgamma_of_a_negative_integer_is_nan():
    assert math.isnan(one("tgamma", -2.0))


def test_tgamma_overflow_is_positive_infinity():
    assert one("tgamma", 200.0) == INF


def test_lgamma_of_a_pole_is_positive_infinity():
    assert one("lgamma", 0.0) == INF
    assert one("lgamma", -3.0) == INF
    assert one("gamma", -3.0) == INF


def test_gamma_is_the_log_gamma_function():
    assert math.isclose(one("gamma", 10.0), math.lgamma(10.0), rel_tol=1e-12)


def test_logb_of_zero_is_negative_infinity_and_of_infinity_is_infinity():
    assert one("logb", 0.0) == -INF
    assert one("logb", INF) == INF


@pytest.mark.parametrize("name", ["floor", "ceil", "trunc", "round", "rint", "nearbyint"])
def test_rounding_passes_nan_and_infinities_through(name):
    assert math.isnan(one(name, math.nan))
    assert one(name, INF) == INF
    assert one(name, -INF) == -INF


def test_round_halves_go_away_from_zero_and_rint_halves_go_to_even():
    assert one("round", 0.5) == 1.0
    assert one("round", -0.5) == -1.0
    assert one("rint", 0.5) == 0.0
    assert one("rint", 1.5) == 2.0


def test_ceil_of_a_small_negative_number_keeps_negative_zero_sign():
    result = one("ceil", -0.5)
    assert result == 0.0
    assert math.copysign(1.0, result) == -1.0


def test_frexp_yields_fraction_and_exponent():
    assert one("frexp", 8.0) == [0.5, 4.0]


def test_frexp_of_zero_is_zero():
    assert one("frexp", 0.0) == [0.0, 0.0]


def test_modf_yields_fraction_and_integer_part():
    assert one("modf", 3.5) == [0.5, 3.0]
    assert one("modf", -3.5) == [-0.5, -3.0]


def test_modf_of_infinity_has_zero_fraction():
    assert one("modf", INF) == [0.0, INF]


# --------------------------------------------------------------------------------------------
# Multi-argument functions
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, expected",
    [
        ("pow(2; 10)", 1024.0),
        ("atan2(1; 2)", math.atan2(1.0, 2.0)),
        ("copysign(3; -1)", -3.0),
        ("fdim(5; 3)", 2.0),
        ("fdim(3; 5)", 0.0),
        ("fmax(1; 2)", 2.0),
        ("fmin(1; 2)", 1.0),
        ("fmod(7.5; 2)", 1.5),
        ("hypot(3; 4)", 5.0),
        ("ldexp(1; 10)", 1024.0),
        ("scalb(3; 2)", 12.0),
        ("scalbln(3; 2)", 12.0),
        ("nextafter(1; 2)", math.nextafter(1.0, 2.0)),
        ("nexttoward(1; 2)", math.nextafter(1.0, 2.0)),
        ("remainder(10; 4)", 2.0),
        ("drem(10; 4)", 2.0),
        ("fma(2; 3; 4)", 10.0),
    ],
)
def test_binary_and_ternary_functions_agree_with_the_c_library(program, expected):
    assert same_number(one(program, None), expected)


def test_pow_of_a_zero_base_to_a_negative_power_is_a_pole():
    assert one("pow(0; -1)") == INF
    assert one("pow(-0.0; -1)") == -INF
    assert one("pow(-0.0; -2)") == INF


def test_pow_of_a_negative_base_to_a_fractional_power_is_nan():
    assert math.isnan(one("pow(-8; 0.5)"))


def test_pow_overflow_keeps_the_sign_that_the_result_would_have():
    assert one("pow(10; 400)") == INF
    assert one("pow(-10; 401)") == -INF
    assert one("pow(-10; 400)") == INF


def test_fmod_by_zero_is_nan():
    assert math.isnan(one("fmod(1; 0)"))


def test_remainder_by_zero_is_nan():
    assert math.isnan(one("remainder(1; 0)"))


def test_fmax_and_fmin_return_the_other_argument_when_one_is_nan():
    assert one("fmax(nan; 3)") == 3.0
    assert one("fmin(3; nan)") == 3.0


def test_fdim_with_nan_is_nan():
    assert math.isnan(one("fdim(nan; 1)"))


def test_scalb_with_a_non_integer_exponent_is_nan():
    assert math.isnan(one("scalb(1; 0.5)"))


def test_ldexp_overflow_is_a_signed_infinity():
    assert one("ldexp(1; 100000)") == INF
    assert one("ldexp(-1; 100000)") == -INF


def test_ldexp_underflow_is_zero():
    assert one("ldexp(1; -100000)") == 0.0


def test_fma_rounds_once_so_the_product_error_survives():
    # 0.1 is 0.1000000000000000055511151231257827...; times 10 is exact, minus 1 leaves the error.
    # A separate multiply then add would round the product to 1.0 and return 0.
    assert one("fma(0.1; 10; -1)") == pytest.approx(5.5511151231257827e-17, rel=1e-12)


def test_fma_overflow_is_infinity():
    assert one("fma(1e308; 10; 0)") == INF


def test_multi_argument_functions_ignore_the_input():
    assert one("pow(2; 3)", "not a number") == 8.0


def test_multi_argument_functions_take_the_cartesian_product_of_arguments():
    assert outputs("pow(1, 2; 10, 20)") == [1.0, 1.0, 1024.0, 1048576.0]


def test_multi_argument_functions_take_the_first_argument_as_the_outer_loop():
    assert outputs("[pow(2, 3; 1, 2)]") == [[2.0, 4.0, 3.0, 9.0]]


# --------------------------------------------------------------------------------------------
# Bessel functions are defined and raise
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("program", ["j0", "j1", "y0", "y1", "jn(1; 2)", "yn(1; 2)"])
def test_bessel_functions_raise_a_catchable_error(program):
    error_value(program, 1)


def test_bessel_error_is_catchable_with_try():
    assert one(f"try j0 catch 7", 1) == 7


def test_uncaught_bessel_call_exits_with_run_time_status():
    result = subprocess.run([str(JQ), "-c", "j0"], input="1\n", capture_output=True, text=True)
    assert result.returncode == 5


# --------------------------------------------------------------------------------------------
# Domain errors and non-number arguments
# --------------------------------------------------------------------------------------------


def test_a_string_input_to_a_math_function_raises_in_jq_form():
    assert error_value("floor", "a") == 'string ("a") number required'


def test_a_non_number_argument_to_a_binary_function_raises_in_jq_form():
    assert error_value("pow(2; \"x\")") == 'string ("x") number required'


def test_a_boolean_input_is_not_a_number():
    assert error_value("sqrt", True) == "boolean (true) number required"


@pytest.mark.parametrize("name", ["sqrt", "log", "floor", "exp", "fabs"])
def test_math_never_raises_a_python_exception_on_a_number(name):
    for value in (0.0, -1.0, INF, -INF, math.nan, 1e308, -1e308):
        one(name, value)


# --------------------------------------------------------------------------------------------
# Classification and constants
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, value, expected",
    [
        ("infinite", None, INF),
        ("infinite", "ignored", INF),
        ("isinfinite", "infinite", None),
        ("infinite | isinfinite", None, True),
        ("-infinite | isinfinite", None, True),
        ("nan | isinfinite", None, False),
        ("1 | isinfinite", None, False),
        ("nan | isnan", None, True),
        ("1 | isnan", None, False),
        ("\"x\" | isnan", None, False),
        ("1 | isnormal", None, True),
        ("0 | isnormal", None, False),
        ("nan | isnormal", None, False),
        ("infinite | isnormal", None, False),
        ("5e-324 | isnormal", None, False),
        ("null | isnormal", None, False),
        ("nan | isfinite", None, True),
        ("infinite | isfinite", None, False),
        ("1 | isfinite", None, True),
        ("\"x\" | isfinite", None, False),
        ("have_decnum", None, False),
        ("have_literal_numbers", None, False),
    ],
)
def test_classification_and_constants(program, value, expected):
    result = one(program, value)
    if expected is None:
        assert result is False
    elif isinstance(expected, bool):
        assert result is expected
    else:
        assert same_number(result, expected)


def test_isinfinite_of_a_string_input_is_false():
    assert one("isinfinite", "x") is False


def test_infinite_is_a_number():
    assert isinstance(one("infinite"), float)


def test_nan_is_a_number_and_not_equal_to_itself():
    value = one("nan")
    assert isinstance(value, float)
    assert math.isnan(value)


def test_normals_select_only_normal_numbers():
    assert one("[.[] | normals]", [0, 1, -1, INF, math.nan]) == [1, -1]


def test_finites_select_numbers_that_are_not_infinite_including_nan():
    selected = one("[.[] | finites]", [0, 1, INF, -INF, math.nan])
    assert len(selected) == 3
    assert selected[:2] == [0, 1]
    assert math.isnan(selected[2])


def test_abs_of_a_number_is_its_absolute_value():
    assert one("abs", -10.0) == 10.0
    assert one("abs", 1.1) == 1.1


def test_abs_of_a_string_passes_through_unchanged():
    assert one("abs", "abc") == "abc"


def test_abs_of_negative_zero_compares_equal_to_zero():
    assert one("abs", -0.0) == 0


def test_abs_equals_length_for_each_number():
    assert outputs("map(abs == length) | unique", [-10, -1.1, -1e-1, 1000000000000000002]) == [
        [True]
    ]


def test_abs_of_an_array_of_numbers_maps_each():
    assert one("map(abs)", [-0, 0, -10, -1.1]) == [0, 0, 10, 1.1]


def test_fabs_of_an_array_of_numbers_maps_each():
    assert one("map(fabs)", [-0, 0, -10, -1.1]) == [0, 0, 10, 1.1]


def test_abs_of_an_overflowing_literal_is_positive_infinity():
    assert one("[1E+1000, -1E+1000 | abs | tojson] | unique") == ["1.7976931348623157e+308"]


def test_length_of_an_overflowing_literal_is_positive_infinity():
    assert one("[1E+1000, -1E+1000 | length | tojson] | unique") == [
        "1.7976931348623157e+308"
    ]


# --------------------------------------------------------------------------------------------
# Non-finite values as indices and as JSON
# --------------------------------------------------------------------------------------------


def test_fromjson_accepts_nan_and_is_nan():
    assert one("fromjson | isnan", "nan") is True


def test_fromjson_error_for_a_nan_with_payload_names_the_column():
    assert error_value("fromjson", "NaN1") == (
        "Invalid numeric literal at EOF at line 1, column 4 (while parsing 'NaN1')"
    )


def test_a_computed_nan_is_written_as_null():
    result = subprocess.run(
        [str(JQ), "-c", "nan"], input="null\n", capture_output=True, text=True
    )
    assert result.returncode == 0
    assert json.loads(result.stdout) is None


def test_a_computed_infinity_is_written_as_the_double_maximum():
    result = subprocess.run(
        [str(JQ), "-c", "infinite"], input="null\n", capture_output=True, text=True
    )
    assert result.returncode == 0
    assert json.loads(result.stdout) == 1.7976931348623157e308


def test_a_computed_negative_infinity_is_written_with_its_sign():
    result = subprocess.run(
        [str(JQ), "-c", "-(infinite)"], input="null\n", capture_output=True, text=True
    )
    assert json.loads(result.stdout) == -1.7976931348623157e308


def test_del_of_a_nan_index_changes_nothing():
    assert one("del(.[nan])", [1, 2, 3]) == [1, 2, 3]


def test_has_of_nan_is_false():
    assert one("has(nan)", [0, 1, 2]) is False


def test_reading_a_nan_index_yields_null():
    assert one(".[nan]", [0, 1, 2]) is None


def test_setting_a_nan_index_raises():
    assert error_value(".[nan] = 9", [0, 1, 2]) == "Cannot set array element at NaN index"


def test_nan_repetition_yields_null_for_each_product():
    assert outputs("[. * (nan,-nan)]", "abc") == [[None, None]]


# --------------------------------------------------------------------------------------------
# Literal preservation and double arithmetic
# --------------------------------------------------------------------------------------------


def test_unmodified_large_literal_keeps_its_digits_at_depth():
    text = "100000000000000000001"
    value = parse_json_text(f"[{{\"k\": [{text}]}}]")
    assert dumps(value) == f'[{{"k":[{text}]}}]'


def test_unmodified_large_literal_round_trips_as_json():
    result = subprocess.run(
        [str(JQ), "-c", "[.]"],
        input="100000000000000000001\n",
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert json.loads(result.stdout) == [100000000000000000001]


@pytest.mark.parametrize(
    "literal, canonical",
    [
        ("9E999999999", "9E+999999999"),
        ("9999999999E999999990", "9.999999999E+999999999"),
        ("1E-999999999", "1E-999999999"),
        ("0.000000001E-999999990", "1E-999999999"),
    ],
)
def test_literal_outside_the_double_range_is_written_in_canonical_decimal_form(literal, canonical):
    assert Number(literal).literal == canonical


def test_literal_outside_the_double_range_is_a_signed_infinity_for_arithmetic():
    assert one("1E+1000 | . * 1") == INF
    assert one("-1E+1000 | . * 1") == -INF


def test_literal_underflow_is_zero_for_arithmetic():
    assert one("1E-999999999 * 1") == 0.0


def test_tojson_writes_the_double_value_of_a_literal():
    assert one("1E+1000 | tojson") == "1.7976931348623157e+308"


def test_tojson_of_a_large_integer_literal_uses_the_double_digits():
    assert one("13911860366432393 | tojson") == "13911860366432392"


def test_arithmetic_on_a_large_literal_uses_the_double_value():
    assert one(". - 10", 13911860366432393) == 13911860366432382


def test_negation_of_a_literal_uses_the_double_value():
    assert one("-. | tojson", 13911860366432393) == "-13911860366432392"


def test_tostring_of_a_literal_uses_the_double_value():
    assert one(".[0] | tostring", [13911860366432393]) == "13911860366432392"


def test_comparison_of_literals_uses_double_values():
    assert one("13911860366432393 == 13911860366432392") is True


def test_interpolation_writes_the_double_value():
    assert one('"\\(13911860366432393)"') == "13911860366432392"


def test_error_message_writes_the_double_value_truncated_with_an_ellipsis():
    assert error_value("123456789012345678901234567890 + \"x\"") == (
        'number (12345678901234568000000000...) and string ("x") cannot be added'
    )


@pytest.mark.parametrize(
    "value, expected",
    [
        (1e17, "1e+17"),
        (13911860366432392, "13911860366432392"),
        (12345678909876543000000, "12345678909876543000000"),
        (0.12345678901234568, "0.12345678901234568"),
        (0.0001, "0.0001"),
    ],
)
def test_double_to_text_uses_shortest_round_trip_digits(value, expected):
    assert dumps(value, doubles=True) == expected
