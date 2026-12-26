"""BLT-011: SQL-style operators (INDEX, JOIN, IN), walk and builtins.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises. The executable is exercised for its exit status and parsed output.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from jqlang.errors import CompileError, JqError
from jqlang.evaluator import compile_program

JQ = Path(__file__).resolve().parents[1] / "jq"


def outputs(program: str, value: Any = None) -> list:
    return list(compile_program(program).run(value))


def run_executable(program: str, value: Any) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(JQ), "-c", program],
        input=json.dumps(value) + "\n",
        capture_output=True,
        text=True,
        timeout=60,
    )


def executable_values(program: str, value: Any) -> list:
    result = run_executable(program, value)
    assert result.returncode == 0, result.stderr
    return [json.loads(line) for line in result.stdout.splitlines()]


ROWS = [{"id": 1, "v": "a"}, {"id": 2, "v": "b"}, {"id": 1, "v": "c"}]


# --------------------------------------------------------------------------------------------
# INDEX
# --------------------------------------------------------------------------------------------


def test_index_one_argument_keys_rows_by_string_form_of_index_expression():
    assert outputs("INDEX(.id)", ROWS) == [
        {"1": {"id": 1, "v": "c"}, "2": {"id": 2, "v": "b"}}
    ]


def test_index_later_row_replaces_earlier_row_with_same_key():
    assert outputs("INDEX(.id)", ROWS)[0]["1"] == {"id": 1, "v": "c"}


def test_index_over_empty_array_is_empty_object():
    assert outputs("INDEX(.id)", []) == [{}]


def test_index_stream_argument_uses_the_stream_as_rows():
    assert outputs("INDEX(range(3); . * 10)", None) == [{"0": 0, "10": 1, "20": 2}]


def test_index_stream_argument_with_empty_stream_is_empty_object():
    assert outputs("INDEX(empty; .)", None) == [{}]


def test_index_key_from_number_rows_is_their_string_form():
    assert outputs("INDEX(.[]; .)", [1, 2]) == [{"1": 1, "2": 2}]


def test_index_key_from_array_index_is_its_json_text():
    assert outputs("INDEX(.[]; [.])", [1]) == [{"[1]": 1}]


def test_index_stream_form_matches_builtin_jq_definition():
    program = 'INDEX(range(5)|[., "foo\\(.)"]; .[0])'
    assert outputs(program, None) == [{str(i): [i, f"foo{i}"] for i in range(5)}]


def test_index_one_argument_on_scalar_input_raises_run_time_error():
    with pytest.raises(JqError):
        outputs("INDEX(.id)", 5)


# --------------------------------------------------------------------------------------------
# JOIN
# --------------------------------------------------------------------------------------------


def test_join_two_argument_form_pairs_each_element_with_index_lookup():
    program = 'JOIN({"1": "one", "3": "three"}; tostring)'
    assert outputs(program, [1, 2, 3]) == [[[1, "one"], [2, None], [3, "three"]]]


def test_join_one_argument_form_pairs_each_element_with_lookup_of_its_key():
    program = 'JOIN({"a": 1, "b": 2}; .k)'
    assert outputs(program, [{"k": "a"}, {"k": "b"}]) == [
        [[{"k": "a"}, 1], [{"k": "b"}, 2]]
    ]


def test_join_three_argument_form_pairs_stream_items_with_lookup():
    program = 'JOIN({"0": "zero", "1": "one"}; range(2); tostring)'
    assert outputs(program, None) == [[0, "zero"], [1, "one"]]


def test_join_three_argument_form_with_empty_stream_is_empty():
    assert outputs('JOIN({"0": 1}; empty; tostring)', None) == []


def test_join_four_argument_form_applies_join_expression_to_each_pair():
    program = 'JOIN({"0": "zero"}; range(1); tostring; .[1] + "!")'
    assert outputs(program, None) == ["zero!"]


def test_join_four_argument_form_yields_once_per_join_output():
    program = 'JOIN({"0": "z"}; range(1); tostring; (.[1], .[1]))'
    assert outputs(program, None) == ["z", "z"]


def test_join_missing_key_gives_null_lookup():
    assert outputs('JOIN({}; [1]; "x"; .[1])', None) == [None]


# --------------------------------------------------------------------------------------------
# IN
# --------------------------------------------------------------------------------------------


def test_in_one_argument_true_when_input_is_among_the_stream():
    assert outputs("IN(1, 2)", 2) == [True]


def test_in_one_argument_false_when_input_is_absent_from_the_stream():
    assert outputs("IN(1, 2)", 5) == [False]


def test_in_one_argument_over_empty_stream_is_false():
    assert outputs("IN(empty)", 1) == [False]


def test_in_one_argument_yields_exactly_one_boolean_when_value_repeats():
    assert outputs("IN(1, 1, 1)", 1) == [True]


def test_in_two_argument_true_when_source_matches_a_stream_value():
    assert outputs("IN(.; 1, 2)", 2) == [True]


def test_in_two_argument_false_when_source_matches_nothing():
    assert outputs("IN(.; 1, 2)", 5) == [False]


def test_in_two_argument_true_when_stream_source_contains_the_value():
    assert outputs("IN(range(5); 3)", None) == [True]


def test_in_two_argument_false_when_stream_source_lacks_the_value():
    assert outputs("IN(range(3); 7)", None) == [False]


def test_in_compares_structurally_for_objects_and_arrays():
    assert outputs("IN({\"a\": [1]})", {"a": [1]}) == [True]


def test_in_compares_numbers_by_value():
    assert outputs("IN(1.0)", 1) == [True]


def test_in_over_a_sequence_of_inputs_yields_one_boolean_each():
    assert outputs("range(5;10)|IN(range(10))", None) == [True] * 5


def test_in_over_a_sequence_with_mixed_results():
    assert outputs("range(5;13)|IN(range(0;10;3))", None) == [
        False, True, False, False, True, False, False, False,
    ]


# --------------------------------------------------------------------------------------------
# walk
# --------------------------------------------------------------------------------------------


def test_walk_identity_returns_value_unchanged():
    value = {"a": [1, {"b": None}], "c": "x"}
    assert outputs("walk(.)", value) == [value]


def test_walk_sorts_inner_arrays_before_outer_ones():
    matrix = [[4, 1, 7], [8, 5, 2], [3, 6, 9]]
    program = 'walk(if type == "array" then sort else . end)'
    assert outputs(program, matrix) == [sorted(sorted(row) for row in matrix)]


def test_walk_applies_to_scalars_at_leaves():
    program = 'walk(if type == "number" then . + 1 else . end)'
    assert outputs(program, [1, [2, "x"]]) == [[2, [3, "x"]]]


def test_walk_visits_object_values_before_their_containers():
    program = 'walk(if type == "object" then .seen = true else . end)'
    assert outputs(program, {"a": {"b": 1}}) == [{"a": {"b": 1, "seen": True}, "seen": True}]


def test_walk_applies_f_to_container_after_its_children_are_walked():
    program = 'walk(if type == "array" then ["c"] + . else . end)'
    assert outputs(program, [1, [2]]) == [["c", 1, ["c", 2]]]


def test_walk_on_empty_array_applies_f_to_the_empty_array():
    assert outputs('walk(if type == "array" then length else . end)', []) == [0]


def test_walk_on_empty_object_applies_f_to_the_empty_object():
    assert outputs('walk(if type == "object" then length else . end)', {}) == [0]


def test_walk_on_scalar_applies_f_once():
    assert outputs("walk(. + 1)", 1) == [2]


def test_walk_multi_output_f_on_array_keeps_multiplicity_as_map_does():
    program = 'walk(if type == "number" then ., . * 10 else . end)'
    assert outputs(program, [1]) == [[1, 10]]


def test_walk_multi_output_on_scalar_yields_each_output():
    assert outputs("walk(., . + 1)", 1) == [1, 2]


def test_walk_multi_output_inside_array_collects_each_output_in_order():
    program = 'walk(if type == "number" then (., . + 10) else . end)'
    assert outputs(program, [1, 2]) == [[1, 11, 2, 12]]


def test_walk_empty_f_removes_elements_from_arrays():
    program = 'walk(if type == "number" then empty else . end)'
    assert outputs(program, [1, [2, 3], 4]) == [[[]]]


def test_walk_is_idempotent_when_applied_twice():
    program = 'walk(if type == "array" then sort else . end)'
    once = outputs(program, [[3, 1], [2]])[0]
    twice = outputs(program, once)[0]
    assert once == twice == [[1, 3], [2]]


def test_user_definition_shadows_prelude_walk():
    assert outputs("def walk(f): 7; walk(.)", 1) == [7]


# --------------------------------------------------------------------------------------------
# builtins
# --------------------------------------------------------------------------------------------


def builtin_names() -> list:
    values = outputs("builtins", None)
    assert len(values) == 1
    return values[0]


def test_builtins_yields_exactly_one_array():
    assert isinstance(builtin_names(), list)


def test_builtins_entries_are_name_slash_arity_strings():
    for entry in builtin_names():
        name, _, arity = entry.rpartition("/")
        assert name, entry
        assert arity.isdigit(), entry


def test_builtins_lists_each_entry_once():
    names = builtin_names()
    assert len(names) == len(set(names))


def test_builtins_omits_names_starting_with_underscore():
    assert not [name for name in builtin_names() if name.startswith("_")]


def test_builtins_omits_at_formats():
    assert not [name for name in builtin_names() if name.startswith("@")]


def test_builtins_lists_each_supported_arity_of_a_multi_arity_builtin():
    assert {"range/1", "range/2", "range/3"} <= set(builtin_names())


def test_builtins_includes_sql_helpers_and_walk():
    names = set(builtin_names())
    assert {"INDEX/1", "INDEX/2", "JOIN/2", "JOIN/3", "JOIN/4", "IN/1", "IN/2", "walk/1"} <= names


def test_builtins_includes_itself():
    assert "builtins/0" in builtin_names()


def test_builtins_includes_compiler_special_cased_builtins():
    assert {"not/0", "empty/0", "select/1", "error/0", "error/1", "path/1"} <= set(builtin_names())


def test_builtins_includes_native_and_prelude_builtins():
    names = set(builtin_names())
    assert {"length/0", "map/1", "pow/2", "fma/3", "halt_error/1", "modulemeta/0"} <= names


def test_builtins_output_is_stable_between_calls():
    assert builtin_names() == builtin_names()


@pytest.mark.parametrize("entry", builtin_names())
def test_every_listed_builtin_resolves_at_compile_time(entry: str):
    name, _, arity = entry.rpartition("/")
    count = int(arity)
    call = name if count == 0 else f"{name}({';'.join(['.'] * count)})"
    compile_program(f"if false then [{call}] else true end")


def test_unknown_name_fails_to_compile():
    with pytest.raises(CompileError):
        compile_program("not_a_builtin_xyz")


def test_builtins_rejects_an_arity_it_does_not_have():
    with pytest.raises(CompileError):
        compile_program("builtins(.)")


def test_user_definition_shadows_builtins_of_same_arity():
    assert outputs("def builtins: 9; builtins", None) == [9]


# --------------------------------------------------------------------------------------------
# Executable paths
# --------------------------------------------------------------------------------------------


def test_executable_join_pairs_stream_and_index():
    values = executable_values('JOIN({"1": "one", "3": "three"}; .[]; tostring)', [1, 2, 3])
    assert values == [[1, "one"], [2, None], [3, "three"]]


def test_executable_in_one_argument_true():
    assert executable_values("IN(1, 2)", 2) == [True]


def test_executable_in_two_argument_false():
    assert executable_values("IN(.; 1, 2)", 5) == [False]


def test_executable_index_keys_rows():
    assert executable_values("INDEX(.id)", [{"id": 2, "v": "b"}]) == [
        {"2": {"id": 2, "v": "b"}}
    ]


def test_executable_walk_sorts_nested_arrays():
    program = 'walk(if type == "array" then sort else . end)'
    assert executable_values(program, [[3, 1], [2]]) == [[[1, 3], [2]]]


def test_executable_builtins_has_more_than_ten_entries():
    assert executable_values("builtins|length > 10", None) == [True]


def test_executable_compile_error_exits_three():
    assert run_executable("INDEX(", None).returncode == 3


def test_executable_unknown_builtin_exits_three():
    assert run_executable("JOIN(.)", None).returncode == 3


def test_executable_builtins_program_exits_zero():
    assert run_executable("builtins", None).returncode == 0
