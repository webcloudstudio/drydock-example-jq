import pytest

from jq_interpreter.errors import RuntimeError
from jq_interpreter.evaluator import evaluate
from jq_interpreter.parser import parse


def results(program, value):
    return list(evaluate(parse(program), value))


def test_reduce_accumulates_source_values_in_order():
    assert results("reduce .[] as $x (0; . + $x)", [1, 2, 4]) == [7]


def test_reduce_keeps_multiple_initializer_and_update_states():
    assert results("reduce .[] as $x (0, 10; ., . + $x)", [1]) == [0, 1, 10, 11]


def test_foreach_emits_each_intermediate_accumulator():
    assert results("foreach .[] as $x (0; . + $x)", [1, 2, 3]) == [1, 3, 6]


def test_foreach_extracts_each_intermediate_state():
    assert results("foreach .[] as $x (0; . + $x; . * 2)", [1, 2]) == [2, 6]


def test_label_break_stops_targeted_generator_and_preserves_prior_values():
    assert results("label $done | .[] | if . > 1 then break $done else . end", [0, 1, 2, 3]) == [0, 1]


@pytest.mark.parametrize(
    ("program", "expected"),
    [
        ("limit(3; .[])", [1, 2, 3]),
        ("skip(2; .[])", [3, 4]),
        ("first(.[])", [1]),
        ("last(.[])", [4]),
        ("nth(2; .[])", [3]),
    ],
)
def test_bounded_generator_consumers(program, expected):
    assert results(program, [1, 2, 3, 4]) == expected


def test_bounded_consumers_do_not_evaluate_unneeded_source_values():
    assert results('first(1, error("unneeded"))', None) == [1]
    assert results('nth(1; 0, 1, error("unneeded"))', None) == [1]
    assert results("limit(0; error)", None) == []


@pytest.mark.parametrize("program", ["limit(-1; .)", "skip(-1; .)", "nth(-1; .)"])
def test_bounded_consumers_reject_negative_counts(program):
    with pytest.raises(RuntimeError):
        results(program, 1)
