from jq_interpreter.evaluator import evaluate
from jq_interpreter.parser import parse


def result(program, value=None):
    return list(evaluate(parse(program), value))


def test_pipe_applies_to_every_value_in_comma_expression_inside_array():
    assert result("[1, 2 | tostring]") == [["1", "2"]]


def test_nan_modulo_preserves_nan_for_either_operand():
    assert result("[nan % 1, 1 % nan | isnan]") == [[True, True]]


def test_nondecnum_overflow_is_clamped_before_serialization():
    assert result("[1E+1000,-1E+1000 | tojson]") == [[
        "1.7976931348623157e+308", "-1.7976931348623157e+308"
    ]]


def test_input_integer_uses_jq_non_decimal_number_precision():
    import io

    from jq_interpreter.command import main

    output = io.StringIO()
    status = main(
        ["-c", ". | tostring"],
        stdin=io.StringIO("13911860366432393\n"),
        stdout=output,
        stderr=io.StringIO(),
    )
    assert status == 0
    assert output.getvalue() == '"13911860366432392"\n'


def test_abs_preserves_large_input_integer_without_arithmetic():
    import io

    from jq_interpreter.command import main

    output = io.StringIO()
    status = main(
        ["-c", "map(abs)"],
        stdin=io.StringIO("[0.1,1000000000000000002]\n"),
        stdout=output,
        stderr=io.StringIO(),
    )
    assert status == 0
    assert output.getvalue() == "[0.1,1000000000000000002]\n"


def test_input_integer_subclasses_keep_numeric_sorting_and_comparison():
    assert result("sort", [3, 1, 2]) == [[1, 2, 3]]
    assert result(". < 100", 1) == [True]
