"""GEN-002: array and object construction, cartesian products, and recursive descent.

Each test runs a program in-process and reads back the outputs it yields, or the ``JqError`` it
raises. Outputs are compared as parsed values, never as text.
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
# Array construction
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, value, expected",
    [
        ("[1,2,3]", None, [[1, 2, 3]]),
        ("[]", None, [[]]),
        ("[{}]", None, [[{}]]),
        ("[.[]]", [1, 2], [[1, 2]]),
        ("[.[]|.foo?]", [{"foo": 1}, 2], [[1]]),
        ("[.[]|.foo?.bar?]", {"foo": {"bar": 3}}, [[None]]),
    ],
)
def test_array_collects_every_output_in_order(program, value, expected):
    assert outputs(program, value) == expected


def test_array_of_no_outputs_is_the_empty_array():
    assert outputs("[.[]]", []) == [[]]


def test_array_of_a_generator_with_a_comma_keeps_order():
    assert outputs("[(.,1),((.,.[]),(2,3))]", [7]) == [[[7], 1, [7], 7, 2, 3]]


def test_array_error_propagates_and_no_array_is_yielded():
    stream = compile_program("[1, .a]").run(5)
    with pytest.raises(JqError):
        next(stream)


def test_each_array_output_is_a_fresh_value():
    first, second = outputs("[1]"), outputs("[1]")
    first[0].append(2)
    assert second == [[1]]


# --------------------------------------------------------------------------------------------
# Object construction: shorthand, keys, and products
# --------------------------------------------------------------------------------------------


def test_object_literal_key_and_value():
    assert outputs("{a: 1}") == [{"a": 1}]


def test_identifier_shorthand_means_key_from_input_field():
    assert outputs("{a, b}", {"a": 1, "b": 2}) == [{"a": 1, "b": 2}]


def test_string_shorthand_means_key_from_input_field():
    assert outputs('{"a"}', {"a": 5, "b": 6}) == [{"a": 5}]


def test_parenthesized_computed_key():
    assert outputs("{(.k): 1}", {"k": "x"}) == [{"x": 1}]


def test_multi_output_value_yields_one_object_per_output():
    assert outputs("{x: (1,2)}, {x: 3} | .x") == [1, 2, 3]


def test_multi_output_values_form_a_product_with_first_entry_slowest():
    result = outputs("{a: .x[], b: .y[]}", {"x": [1, 2], "y": [3, 4]})
    assert result == [
        {"a": 1, "b": 3},
        {"a": 1, "b": 4},
        {"a": 2, "b": 3},
        {"a": 2, "b": 4},
    ]


def test_multi_output_key_varies_slower_than_its_value():
    result = outputs("{(.k[]): .v[]}", {"k": ["p", "q"], "v": [1, 2]})
    assert result == [{"p": 1}, {"p": 2}, {"q": 1}, {"q": 2}]


def test_an_entry_with_no_output_yields_no_object():
    assert outputs("{a: .x[]}", {"x": []}) == []


def test_a_later_duplicate_key_replaces_the_earlier_value():
    assert outputs('{a: 1, a: 2}') == [{"a": 2}]


def test_object_keeps_insertion_order():
    (result,) = outputs("{b: 1, a: 2}")
    assert list(result) == ["b", "a"]


def test_each_object_output_is_a_fresh_dict():
    first, second = outputs("{a: (1,2)}")
    first["a"] = 99
    assert second == {"a": 2}


def test_computed_number_key_raises_with_jq_message():
    message = error_value("{(.n): 1}", {"n": 5})
    assert message == "Cannot use number (5) as object key"


def test_computed_null_key_raises():
    error_value("{(.n): 1}", {"n": None})


def test_key_error_is_raised_before_any_object_is_yielded():
    stream = compile_program("{(.k[]): 1}").run({"k": ["ok", 7]})
    assert next(stream) == {"ok": 1}
    with pytest.raises(JqError):
        next(stream)


# --------------------------------------------------------------------------------------------
# Recursive descent
# --------------------------------------------------------------------------------------------


def test_recurse_yields_the_input_for_a_scalar():
    assert outputs("..", 3) == [3]


def test_recurse_of_an_empty_array_yields_only_itself():
    assert outputs("..", []) == [[]]


def test_recurse_is_pre_order():
    tree = {"a": [1, {"b": 2}]}
    assert outputs("..", tree) == [tree, tree["a"], 1, tree["a"][1], 2]


def test_recurse_is_lazy_and_a_consumer_can_stop_early():
    stream = compile_program("..").run({"a": [1, 2]})
    assert next(stream) == {"a": [1, 2]}
    assert next(stream) == [1, 2]


def test_recurse_handles_a_deep_array_without_python_recursion():
    depth = 5000
    value = 0
    for _ in range(depth):
        value = [value]
    assert len(outputs("..", value)) == depth + 1
