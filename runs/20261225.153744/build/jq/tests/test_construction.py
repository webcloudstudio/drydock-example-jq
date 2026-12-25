"""Construction (jqi.interp): arrays, objects, ``@text`` and interpolated strings.

Each test acts on the system (compile and run a program), reads the outputs back as parsed JSON,
and compares them with the expected value. Failure is observed through the declared signals:
CompileError for a rejected program, JqError (with its value) for a runtime failure, and the
absence of any output when an error is raised before the first value.
"""

import json

import pytest

from jqi.interp import CompileError, JqError, compile_program, error_value
from jqi.jsonio import dumps, parse_stream


def doc(value):
    """Parse a JSON text into a jq value through the shipped reader."""
    return next(iter(parse_stream(json.dumps(value))))


def run(program, value):
    """Outputs of ``program`` on ``value`` as parsed JSON."""
    return [json.loads(dumps(out)) for out in compile_program(program).run(doc(value))]


def paths_of(program, value):
    """Path-mode outputs as parsed JSON; a non-path output is None."""
    out = []
    for path, _ in compile_program(program).paths(doc(value)):
        out.append(None if path is None else json.loads(dumps(path)))
    return out


def runtime_error(program, value):
    """The JqError value raised by ``program`` on ``value``, consuming all outputs."""
    with pytest.raises(JqError) as caught:
        list(compile_program(program).run(doc(value)))
    return error_value(caught.value)


# ----- declared acceptance behaviour (mirrors the Programmatic Acceptance in FEATURE-Construction.md)


def test_declared_array_collects_every_output_and_object_multiplies_out():
    source = {"user": "u1", "projects": ["p1", "p2"]}
    assert run("[.user, .projects[]]", source) == [["u1", "p1", "p2"]]
    pairs = {"a": [1, 2], "b": [3, 4]}
    assert run("{a: .a[], b: .b[]}", pairs) == [
        {"a": 1, "b": 3},
        {"a": 1, "b": 4},
        {"a": 2, "b": 3},
        {"a": 2, "b": 4},
    ]
    assert run("{user, (.user): .projects}", source) == [{"user": "u1", "u1": ["p1", "p2"]}]
    assert run("{if: .user, and: 2}", source) == [{"if": "u1", "and": 2}]
    assert run("[], {}", None) == [[], {}]
    assert run("{$__loc__}", None) == [{"__loc__": {"file": "<top-level>", "line": 1}}]


def test_declared_interpolation_rightmost_is_outer_and_non_strings_are_json():
    doc_xy = {"xs": [1, 2], "ys": [3, 4]}
    assert run(r'"\(.xs[]),\(.ys[])"', doc_xy) == ["1,3", "2,3", "1,4", "2,4"]
    assert run(r'"\(.)"', {"a": [1, True, None]}) == ['{"a":[1,true,null]}']
    assert run(r'"\(.)"', "plain text") == ["plain text"]


def test_declared_computed_non_string_key_is_a_runtime_error_with_no_output():
    with pytest.raises(JqError):
        list(compile_program("{(.a): 1}").run(doc({"a": 5})))
    assert runtime_error("{(.a): 1}", {"a": 5}) == "Cannot use number (5) as object key"


# ----- arrays -------------------------------------------------------------------------------------


def test_empty_array_body_yields_the_empty_array():
    assert run("[]", 7) == [[]]


def test_array_of_no_outputs_is_the_empty_array():
    assert run("[empty]", None) == [[]]


def test_array_of_one_output():
    assert run("[.a]", {"a": 1}) == [[1]]


def test_array_collects_many_outputs_in_order():
    assert run("[.[]]", [3, 1, 2]) == [[3, 1, 2]]


def test_array_of_a_comma_stream_keeps_order_and_multiplicity():
    assert run("[(.,1)]", 2) == [[2, 1]]


def test_array_body_is_itself_a_nested_array():
    assert run("[[2]]", None) == [[[2]]]


def test_array_error_inside_body_yields_no_array():
    assert runtime_error("[1, .a]", 5) == 'Cannot index number with string ("a")'


def test_array_error_after_some_outputs_yields_no_array():
    with pytest.raises(JqError):
        list(compile_program("[.[]]").run(doc(5)))


def test_array_in_path_mode_is_not_a_path():
    assert paths_of("[.a]", {"a": 1}) == [None]


# ----- objects ------------------------------------------------------------------------------------


def test_empty_object_yields_the_empty_object():
    assert run("{}", None) == [{}]


def test_single_pair_object():
    assert run("{a: 1}", None) == [{"a": 1}]


def test_name_shorthand_reads_the_field():
    assert run("{a}", {"a": 1, "b": 2}) == [{"a": 1}]


def test_string_shorthand_reads_the_field_named_by_the_string():
    assert run('{"a b"}', {"a b": 1}) == [{"a b": 1}]


def test_string_shorthand_on_a_non_object_input_is_an_error():
    assert runtime_error('{"a"}', 5) == 'Cannot index number with string ("a")'


def test_string_shorthand_on_null_input_is_null_valued():
    assert run('{"a"}', None) == [{"a": None}]


def test_keyword_keys_are_text_keys():
    assert run("{if: 1, then: 2}", None) == [{"if": 1, "then": 2}]


def test_string_key_with_a_literal_value():
    assert run('{"k": 1}', None) == [{"k": 1}]


def test_computed_key_from_a_stream_is_one_object_per_key():
    assert run("{(.k[]): 0}", {"k": ["x", "y"]}) == [{"x": 0}, {"y": 0}]


def test_computed_key_with_no_outputs_yields_nothing():
    assert run("{(empty): 1}", None) == []


def test_computed_key_null_is_a_runtime_error():
    assert runtime_error("{(.a): 1}", {"a": None}) == "Cannot use null (null) as object key"


def test_computed_key_boolean_is_a_runtime_error():
    assert runtime_error("{(.a): 1}", {"a": True}) == "Cannot use boolean (true) as object key"


def test_computed_key_array_is_a_runtime_error():
    assert runtime_error("{(.a): 1}", {"a": [1]}) == "Cannot use array ([1]) as object key"


def test_earlier_pair_is_the_outer_loop_for_objects():
    assert run("{a: (1,2), b: (3,4)}", None) == [
        {"a": 1, "b": 3},
        {"a": 1, "b": 4},
        {"a": 2, "b": 3},
        {"a": 2, "b": 4},
    ]


def test_key_is_the_outer_loop_within_a_pair():
    assert run("{(\"x\",\"y\"): (1,2)}", None) == [
        {"x": 1},
        {"x": 2},
        {"y": 1},
        {"y": 2},
    ]


def test_later_duplicate_key_replaces_the_earlier_value():
    assert run("{a: 1, a: 2}", None) == [{"a": 2}]


def test_variable_location_object_has_the_top_level_location():
    assert run("{$__loc__}", None) == [{"__loc__": {"file": "<top-level>", "line": 1}}]


def test_object_with_an_empty_value_stream_yields_nothing():
    assert run("{a: empty}", None) == []


def test_object_in_path_mode_is_not_a_path():
    assert paths_of("{a: .a}", {"a": 1}) == [None]


def test_object_string_shorthand_in_path_mode_is_not_a_path():
    assert paths_of('{"a"}', {"a": 1}) == [None]


# ----- @text --------------------------------------------------------------------------------------


def test_text_format_on_a_string_is_the_string_unchanged():
    assert run("@text", "a\"b") == ["a\"b"]


def test_text_format_on_a_non_string_is_compact_json():
    assert run("@text", {"a": 1}) == ['{"a":1}']


def test_text_format_on_null_is_null_text():
    assert run("@text", None) == ["null"]


def test_text_format_in_path_mode_is_not_a_path():
    assert paths_of("@text", 1) == [None]


def test_unknown_format_compiles_and_fails_when_it_runs():
    # FEATURE-Formats: an unknown @name is a run-time error, so the program still compiles.
    program = compile_program("@nope")
    with pytest.raises(JqError) as caught:
        list(program.run(None))
    assert caught.value.value == "nope is not a valid format"


# ----- interpolated strings -----------------------------------------------------------------------


def test_interpolated_number_is_json_text():
    assert run(r'"x\(1)y"', None) == ["x1y"]


def test_interpolated_null_and_boolean_are_json_text():
    assert run(r'"\(null)|\(true)"', None) == ["null|true"]


def test_interpolated_array_is_compact_json_text():
    assert run(r'"\([1,2])"', None) == ["[1,2]"]


def test_interpolated_string_is_inserted_unchanged():
    assert run(r'"<\("a\"b")>"', None) == ['<a"b>']


def test_interpolation_with_several_outputs_rightmost_is_outer():
    assert run(r'"\(1,2)-\(3,4)"', None) == ["1-3", "2-3", "1-4", "2-4"]


def test_interpolated_text_only_string_is_a_constant_string():
    assert run('"abc"', None) == ["abc"]


def test_interpolation_with_no_outputs_yields_nothing():
    assert run(r'"a\(empty)b"', None) == []


def test_interpolation_error_propagates():
    assert runtime_error(r'"\(.a.b)"', 5) == 'Cannot index number with string ("a")'


def test_interpolation_in_path_mode_is_not_a_path():
    assert paths_of(r'"x\(.a)"', {"a": 1}) == [None]


def test_interpolated_object_key_is_a_string_key():
    assert run(r'{"k\(1)": 2}', None) == [{"k1": 2}]


def test_interpolated_object_shorthand_reads_the_string_named_key():
    assert run(r'{"k\(1)"}', {"k1": 9}) == [{"k1": 9}]


def test_interpolated_key_shorthand_yields_one_pair_per_key_output():
    assert run(r'{"\(1,2)"}', {"1": "a", "2": "b"}) == [{"1": "a"}, {"2": "b"}]


# ----- what stays out of this story ---------------------------------------------------------------


# The operators story (EVAL-003) delivers general ``+``; these two cases were the boundary
# this story used to enforce and now run through jqi.ops.


def test_numeric_addition_compiles_and_runs():
    assert run("1 + 2", None) == [3]


def test_addition_of_a_string_field_compiles_and_runs():
    assert run('.a + "x"', {"a": "y"}) == ["yx"]


def test_non_text_format_inside_a_string_applies_the_format_to_the_interpolation_only():
    # FEATURE-Formats: the literal "x" is copied unchanged; only the interpolated result is encoded.
    assert run(r'@base64 "x\(.a)"', {"a": "y"}) == ["xeQ=="]


def test_string_addition_of_two_constants_compiles_as_concatenation():
    assert run('"a" + "b"', None) == ["ab"]
