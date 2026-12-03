from jq_interpreter.evaluator import evaluate
from jq_interpreter.parser import parse


def results(program, value):
    return list(evaluate(parse(program), value))


def test_index_implicit_stream_indexes_each_input_element():
    assert results("INDEX(.id)", [{"id": 1}, {"id": 2}]) == [
        {"1": {"id": 1}, "2": {"id": 2}}
    ]


def test_index_explicit_stream_preserves_index_expression_results():
    assert results('INDEX(range(3); [., "x\\(.)"] | .[0])', None) == [
        {"0": 0, "1": 1, "2": 2}
    ]


def test_join_two_arguments_collects_pairs_and_uses_null_for_missing_keys():
    assert results("JOIN({\"1\":\"one\"}; .id|tostring)", [{"id": 1}, {"id": 2}]) == [
        [[{"id": 1}, "one"], [{"id": 2}, None]]
    ]


def test_join_three_and_four_arguments_stream_and_transform_pairs():
    program = 'JOIN({"1":"one"}; .[]; .id|tostring; .[0].id)'
    assert results(program, [{"id": 1}, {"id": 2}]) == [1, 2]


def test_in_one_and_two_argument_forms_use_jq_equality():
    assert results("IN(range(3))", 2) == [True]
    assert results("IN(range(3))", 4) == [False]
    assert results("IN(range(1;3); range(5))", None) == [True]


def test_builtins_emits_name_arity_inventory():
    inventory = results("builtins", None)[0]
    assert "INDEX/1" in inventory
    assert "INDEX/2" in inventory
    assert "JOIN/4" in inventory
    assert "IN/2" in inventory
    assert all("/" in entry and int(entry.rsplit("/", 1)[1]) >= 0 for entry in inventory)
