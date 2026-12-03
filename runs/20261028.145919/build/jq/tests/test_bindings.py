from jq_interpreter.evaluator import evaluate
from jq_interpreter.parser import parse


def results(program, value=None):
    return list(evaluate(parse(program), value))


def test_lexical_bindings_keep_original_input_and_generator_order():
    assert results("1 as $x | 2 as $y | [$x, $y, $x]") == [[1, 2, 1]]


def test_array_and_object_patterns_fill_missing_values():
    assert results(". as [$a, {c:$b, b:$c}] | [$a,$b,$c]", [1, {"c": 3}]) == [[1, 3, None]]


def test_destructuring_alternatives_retry_after_pattern_failure():
    program = ". as {a:$a} ?// [$a] ?// $a | $a"
    assert results(program, {"a": 4}) == [4]
    assert results(program, [7]) == [7]
    assert results(program, "value") == ["value"]


def test_filter_and_value_parameters_use_their_distinct_scopes():
    assert results("def twice($x): $x + $x; twice(3)") == [6]
    assert results("def apply(f): f | f; apply(. + 1)", 2) == [4]


def test_functions_capture_lexical_scope_and_recurse():
    assert results("def fac: if . == 1 then 1 else . * (. - 1 | fac) end; fac", 5) == [120]
