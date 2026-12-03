import pytest

from jq_interpreter.errors import RuntimeError
from jq_interpreter.evaluator import evaluate
from jq_interpreter.parser import parse


def results(program, value):
    return list(evaluate(parse(program), value))


def test_recurse_emits_depth_first_values_and_handles_scalars():
    assert results("recurse", {"a": [1, 2]}) == [{"a": [1, 2]}, [1, 2], 1, 2]
    assert results("..", 7) == [7]


def test_recurse_filter_and_condition_preserve_multiple_branches():
    assert results("recurse(.[]?)", [1, [2], 4]) == [[1, [2], 4], 1, [2], 2, 4]
    assert results("recurse(. + 1; . < 3)", 1) == [1, 2]


def test_walk_is_post_order_and_drops_empty_object_members():
    assert results("walk(if type == \"array\" then sort else . end)", [[3, 1], [2]]) == [[[1, 3], [2]]]
    assert results("walk(select(IN({}, []) | not))", {"a": 1, "b": []}) == [{"a": 1}]


def test_tostream_emits_leaf_and_close_events_in_document_order():
    value = [0, [1, {"a": 2}], {}]
    assert results("tostream", value) == [
        [[0], 0], [[1, 0], 1], [[1, 1, "a"], 2], [[1, 1]],
        [[1]], [[2], {}],
    ]


def test_fromstream_round_trip_and_truncate_stream():
    value = {"a": [1, {"b": 2}]}
    assert results(". as $v | fromstream($v|tostream)", value) == [value]
    assert results("1|truncate_stream([[0],\"a\"],[[1,0],\"b\"],[[1,0]],[[1]])", None) == [
        [[0], "b"], [[0]],
    ]


@pytest.mark.parametrize("program,value", [
    ("truncate_stream(-1; tostream)", []),
    ("fromstream(1)", None),
])
def test_stream_utilities_reject_invalid_stream_inputs(program, value):
    with pytest.raises(RuntimeError):
        results(program, value)
