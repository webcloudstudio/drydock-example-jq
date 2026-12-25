"""Generator evaluator core (jqi.interp): compile, run, paths, indexing, slicing, registries.

Each test acts on the system (compile and run a program), reads the outputs back as parsed JSON,
and compares them with the expected value. Failure is observed through the declared signals:
CompileError for a rejected program, JqError (with its value) for a runtime failure, and a lazy
iterator that never reaches a later failure. The four declared acceptance assertions of
FEATURE-EvalCore.md are mirrored first.
"""

import json

import pytest

from jqi import interp, nodes
from jqi.interp import (
    CompileError,
    Context,
    JqError,
    compile_program,
    error_value,
    register_builtin,
    register_node,
)
from jqi.jsonio import dumps, parse_stream


def doc(value):
    """Parse a JSON text into a jq value through the shipped reader."""
    return next(iter(parse_stream(json.dumps(value))))


def run(program, value, context=None):
    """Outputs of ``program`` on ``value`` as parsed JSON."""
    return [json.loads(dumps(out)) for out in compile_program(program).run(doc(value), context)]


def paths_of(program, value):
    """Path-mode outputs as parsed JSON; a non-path output is None."""
    out = []
    for path, _ in compile_program(program).paths(doc(value)):
        out.append(None if path is None else json.loads(dumps(path)))
    return out


@pytest.fixture
def clean_registries(monkeypatch):
    """Restore the builtin and node registries after a test that registers into them."""
    monkeypatch.setattr(interp, "_BUILTINS", dict(interp._BUILTINS))
    monkeypatch.setattr(interp, "_COMPILERS", dict(interp._COMPILERS))


# ----- declared acceptance behaviour (mirrors the Programmatic Acceptance in FEATURE-EvalCore.md)


def test_declared_streams_pipe_comma_empty_indexing_iteration_recursion():
    assert run(".", {"k": [1]}) == [{"k": [1]}]
    assert run(".a, empty, .b", {"a": 1, "b": 2}) == [1, 2]
    assert run(".[] | .n", [{"n": 1}, {"n": 2}]) == [1, 2]
    assert run(".[4,2]", [10, 11, 12, 13, 14]) == [14, 12]
    assert run(".m[][.k[]]", {"m": [[1, 2], [3, 4]], "k": [0, 1]}) == [1, 3, 2, 4]
    assert run(".xs[.i]", {"xs": [1, 2, 3], "i": -2}) == [2]
    assert run(".. | .a?", [[{"a": 1}]]) == [1]
    assert run(".[]?", 5) == []
    assert run(".a.b", None) == [None]


def test_declared_slices_omitted_negative_and_fractional_bounds():
    items = list(range(10))
    text = "abcdefghi"
    assert run(".[2:4]", items) == [items[2:4]]
    assert run(".[2:4]", text) == [text[2:4]]
    assert run(".[:3]", items) == [items[:3]]
    assert run(".[1.5:3.5]", items) == [items[1:4]]
    assert run(".xs[.i:]", {"xs": items, "i": -2}) == [items[-2:]]
    assert run(".[3:2]", items) == [[]]


def test_declared_lazy_outputs_and_wrong_type_access_raise():
    stream = iter(compile_program("1, .a").run(doc(5)))
    assert json.loads(dumps(next(stream))) == 1
    with pytest.raises(JqError) as caught:
        next(stream)
    assert isinstance(error_value(caught.value), str)

    for program, value in ((".[]", 123), (".[1.5]", "foobar"), (".a", [1])):
        with pytest.raises(JqError):
            list(compile_program(program).run(doc(value)))

    with pytest.raises(CompileError):
        compile_program("no_such_function_here")


def test_declared_path_mode_reports_paths_and_marks_computed_values():
    assert paths_of(".a[0].b", None) == [["a", 0, "b"]]
    assert paths_of(".[]", {"x": 1, "y": 2}) == [["x"], ["y"]]
    assert paths_of(".a, .b | .c", {}) == [["a", "c"], ["b", "c"]]
    assert paths_of("1", {}) == [None]


def test_declared_registered_builtin_compiles_by_name_and_arity(clean_registries):
    def twice(value, args, context):
        yield value
        yield value

    def each(value, args, context):
        yield from args[0].values(value)

    register_builtin("probe_twice", 0, twice)
    register_builtin("probe_each", 1, each)
    assert run("probe_twice", 7) == [7, 7]
    assert run("probe_each(.a, .b)", {"a": 1, "b": 2}) == [1, 2]


# ----- identity, literals, pipe, comma, empty ------------------------------------------------


@pytest.mark.parametrize(
    "value", [None, True, False, 0, -3, 1.5, "text", [1, [2]], {"a": {"b": []}}]
)
def test_identity_returns_its_input_unchanged(value):
    assert run(".", value) == [value]


@pytest.mark.parametrize(
    "program, expected",
    [("null", [None]), ("true", [True]), ("false", [False]), ("42", [42]), ("1.5", [1.5]),
     ('"hi"', ["hi"]), ('"a\\nb"', ["a\nb"])],
)
def test_literals_yield_their_constant_value(program, expected):
    assert run(program, None) == expected


def test_literal_in_path_mode_is_not_a_path():
    assert paths_of("42", {"a": 1}) == [None]


def test_pipe_runs_right_once_for_each_output_of_left():
    assert run(".[] | .n", [{"n": "x"}, {"n": "y"}]) == ["x", "y"]
    assert run(".a | .b", {"a": {"b": 9}}) == [9]
    assert run(".[] | .[0]", [[1, 2], [3]]) == [1, 3]


def test_comma_yields_all_of_left_then_all_of_right():
    assert run(".a, .b", {"a": 1, "b": 2}) == [1, 2]
    assert run(".a, .a", {"a": 1}) == [1, 1]


def test_empty_yields_nothing_and_has_no_path_outputs():
    assert run("empty", {"a": 1}) == []
    assert paths_of("empty", {"a": 1}) == []


def test_comma_binds_tighter_than_pipe():
    # (.a, .b) | .c : the comma's outputs each feed the right side.
    assert run(".a, .b | .c", {"a": {"c": 1}, "b": {"c": 2}}) == [1, 2]
    assert run(".[] | (.a, .b)", [{"a": 1, "b": 2}]) == [1, 2]


# ----- indexing ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, value, expected",
    [
        (".a", {"a": 1}, [1]),
        (".missing", {"a": 1}, [None]),
        (".a", None, [None]),
        (".[0]", [10, 11], [10]),
        (".xs[.k]", {"xs": [10, 11], "k": -1}, [11]),
        (".xs[.k]", {"xs": [10, 11], "k": -3}, [None]),
        (".[5]", [10, 11], [None]),
        (".[1.9]", [10, 11], [11]),
        (".xs[.k]", {"xs": [10, 11], "k": -0.5}, [10]),
        (".[1]", None, [None]),
        (".[\"a\"]", None, [None]),
        (".[2:3]", None, [None]),
        (".a[1]", {"a": [7, 8]}, [8]),
        (".xs[.k]", {"xs": [1, 2, 3, 2], "k": [2]}, [[1, 3]]),
        (".xs[.k]", {"xs": [1, 2], "k": [9]}, [[]]),
    ],
)
def test_indexing_follows_the_table(program, value, expected):
    assert run(program, value) == expected


def test_index_by_nan_is_null():
    # The key is the first element of the input, which is NaN (the reader accepts the spelling).
    assert run(".[.[0]]", [float("nan"), 1]) == [None]


def test_index_by_infinity_is_null():
    assert run(".[.[0]]", [float("inf"), 1]) == [None]


def test_index_by_subarray_finds_contiguous_matches_only():
    assert run(".xs[.k]", {"xs": [1, 2, 1, 2, 1], "k": [1, 2]}) == [[0, 2]]
    assert run(".xs[.k]", {"xs": [1, 2, 1], "k": [2, 1]}) == [[1]]


def test_index_by_empty_subarray_yields_no_positions():
    assert run(".xs[.k]", {"xs": [1, 2], "k": []}) == [[]]


@pytest.mark.parametrize(
    "program, value, message",
    [
        (".a", [1], 'Cannot index array with string ("a")'),
        (".a", 1, 'Cannot index number with string ("a")'),
        (".[0]", {"a": 1}, "Cannot index object with number (0)"),
        (".[1.5]", "foobar", "Cannot index string with number (1.5)"),
        (".[\"a\"]", "x", 'Cannot index string with string ("a")'),
        (".[true]", [1], "Cannot index array with boolean"),
        (".[0]", 3, "Cannot index number with number (0)"),
    ],
)
def test_invalid_index_pairs_raise_with_jq_message(program, value, message):
    with pytest.raises(JqError) as caught:
        list(compile_program(program).run(doc(value)))
    assert error_value(caught.value) == message


def test_index_with_multiple_keys_yields_in_key_order():
    assert run(".[0,1]", [10, 20]) == [10, 20]
    assert run(".[1,0]", [10, 20]) == [20, 10]


def test_key_expression_sees_the_original_input_not_the_target():
    assert run(".m[.i]", {"m": [5, 6, 7], "i": 2}) == [7]


def test_nested_access_yields_in_source_order():
    assert run(".a.b.c", {"a": {"b": {"c": 3}}}) == [3]


# ----- slicing -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, value, expected",
    [
        (".[1:3]", [0, 1, 2, 3], [[1, 2]]),
        (".[:2]", [0, 1, 2, 3], [[0, 1]]),
        (".[2:]", [0, 1, 2, 3], [[2, 3]]),
        (".[1:100]", [0, 1, 2, 3], [[1, 2, 3]]),
        (".[1.2:2.2]", [0, 1, 2, 3], [[1, 2]]),
        (".[1.9:2.1]", [0, 1, 2, 3], [[1, 2]]),
        (".[3:1]", [0, 1, 2, 3], [[]]),
        (".[0:0]", [0, 1], [[]]),
        (".[null:null]", [0, 1], [[0, 1]]),
        (".xs[.a:.b]", {"xs": [0, 1, 2, 3], "a": -2, "b": 4}, [[2, 3]]),
        (".xs[.a:]", {"xs": [0, 1, 2, 3], "a": -2}, [[2, 3]]),
        (".xs[:.b]", {"xs": [0, 1, 2, 3], "b": -1}, [[0, 1, 2]]),
        (".xs[.a:.b]", {"xs": [0, 1, 2, 3], "a": -10, "b": 2}, [[0, 1]]),
        (".xs[.a:.b]", {"xs": [0, 1, 2, 3], "a": 1, "b": float("nan")}, [[1, 2, 3]]),
        (".xs[.a:.b]", {"xs": [0, 1, 2, 3], "a": float("nan"), "b": 2}, [[0, 1]]),
    ],
)
def test_array_slices(program, value, expected):
    assert run(program, value) == expected


def test_string_slices_count_codepoints():
    assert run(".[1:3]", "a\U0001F600bc") == ["\U0001F600b"]
    assert run(".s[.a:]", {"s": "héllo", "a": -2}) == ["lo"]


def test_slice_on_null_is_null():
    assert run(".[1:2]", None) == [None]


def test_slice_with_non_numeric_bound_raises():
    with pytest.raises(JqError):
        list(compile_program('.["a":2]').run(doc([1, 2, 3])))
    with pytest.raises(JqError):
        list(compile_program(".[1:true]").run(doc("abc")))


def test_slice_of_wrong_type_raises():
    with pytest.raises(JqError) as caught:
        list(compile_program(".[1:2]").run(doc(5)))
    assert error_value(caught.value) == "Cannot index number with object"


def test_slice_start_is_outer_loop_then_end():
    # S = 0,1 (outer); F = 1,2 (inner). Expected order: (0,1), (0,2), (1,1), (1,2).
    assert run(".[0,1:1,2]", [1, 2]) == [[1], [1, 2], [], [2]]


def test_slice_target_is_the_inner_loop():
    # E = .[] yields two arrays; for each, the slice [0:1] is produced in order.
    assert run(".[][0:1]", [[1, 2], [3, 4]]) == [[1], [3]]


def test_key_outer_target_inner_for_index():
    # K = 0,1 is the outer loop; E = .[] is the inner loop, evaluated against the input.
    assert run(".[][0,1]", [[1, 2], [3, 4]]) == [1, 3, 2, 4]


# ----- iteration ---------------------------------------------------------------------------


def test_iterate_array_yields_elements_in_order():
    assert run(".[]", [3, 1, 2]) == [3, 1, 2]


def test_iterate_object_yields_values_in_insertion_order():
    assert run(".[]", {"b": 1, "a": 2}) == [1, 2]


def test_iterate_empty_container_yields_nothing():
    assert run(".[]", []) == []
    assert run(".[]", {}) == []


@pytest.mark.parametrize("value", [123, None, "text", True])
def test_iterate_non_container_raises_with_jq_message(value):
    with pytest.raises(JqError) as caught:
        list(compile_program(".[]").run(doc(value)))
    assert error_value(caught.value).startswith("Cannot iterate over ")


def test_iterate_message_names_type_and_value():
    with pytest.raises(JqError) as caught:
        list(compile_program(".[]").run(doc(123)))
    assert error_value(caught.value) == "Cannot iterate over number (123)"


# ----- optional forms ----------------------------------------------------------------------


def test_optional_index_suppresses_only_that_access():
    assert run(".a?", [1]) == []
    assert run(".a?", {"a": 1}) == [1]


def test_optional_iterate_suppresses_non_container():
    assert run(".[]?", 5) == []
    assert run(".[]?", [1]) == [1]


def test_optional_slice_suppresses_wrong_type():
    assert run(".[1:2]?", 5) == []
    assert run(".[1:2]?", [0, 1, 2]) == [[1]]


def test_optional_access_is_per_input_so_the_outer_stream_continues():
    assert run(".[] | .a?", [{"a": 1}, 2, {"a": 3}]) == [1, 3]
    assert run(".[][]?", [[1], 2, [3]]) == [1, 3]


# ----- recursive descent -------------------------------------------------------------------


def test_recursive_descent_is_pre_order():
    assert run("..", [[1, {"a": 2}]]) == [[[1, {"a": 2}]], [1, {"a": 2}], 1, {"a": 2}, 2]


def test_recursive_descent_on_scalar_yields_only_input():
    assert run("..", 5) == [5]


def test_recursive_descent_matches_recurse_builtin():
    assert run("recurse", {"a": [1]}) == run("..", {"a": [1]})


def test_recursive_descent_handles_deep_nesting_without_python_recursion():
    depth = 5000
    value: list = []
    current = value
    for _ in range(depth):
        inner: list = []
        current.append(inner)
        current = inner
    outputs = list(compile_program("..").run(value))
    assert len(outputs) == depth + 1
    assert outputs[0] is value


# ----- path mode ---------------------------------------------------------------------------


def test_identity_keeps_the_path():
    assert paths_of(".", {"a": 1}) == [[]]


def test_access_and_iteration_append_components():
    assert paths_of(".a", {"a": 1}) == [["a"]]
    assert paths_of(".[1]", [5, 6]) == [[1]]
    assert paths_of(".[]", [5, 6]) == [[0], [1]]


def test_missing_key_still_has_a_path():
    assert paths_of(".z", {"a": 1}) == [["z"]]


def test_slice_component_is_a_start_end_object():
    assert paths_of(".[1:2]", [0, 1, 2]) == [[{"start": 1, "end": 2}]]
    assert paths_of(".[:2]", [0, 1, 2]) == [[{"start": None, "end": 2}]]


def test_recursive_descent_paths_are_pre_order():
    assert paths_of("..", {"a": [1]}) == [[], ["a"], ["a", 0]]


def test_pipe_and_comma_thread_paths():
    assert paths_of(".a | .[]", {"a": [1, 2]}) == [["a", 0], ["a", 1]]


def test_key_expression_is_evaluated_by_value_in_path_mode():
    assert paths_of(".[0,1]", ["x", "y"]) == [[0], [1]]


def test_index_on_a_non_path_raises_invalid_path_expression():
    with pytest.raises(JqError) as caught:
        list(compile_program("1 | .a").paths(doc(None)))
    assert error_value(caught.value) == (
        'Invalid path expression near attempt to access element "a" of 1'
    )


def test_iterate_on_a_non_path_raises_invalid_path_expression():
    with pytest.raises(JqError) as caught:
        list(compile_program("1 | .[]").paths(doc(None)))
    assert error_value(caught.value) == (
        "Invalid path expression near attempt to iterate through 1"
    )


def test_optional_access_on_a_non_path_is_suppressed():
    assert paths_of("1 | .a?", None) == []


def test_empty_after_a_literal_yields_no_path():
    assert paths_of("1 | empty", None) == []


def test_recursive_descent_on_a_non_path_yields_only_the_input():
    assert list(compile_program("1 | ..").paths(doc(None))) == [(None, 1)]


# ----- lazy evaluation ---------------------------------------------------------------------


def test_run_does_not_evaluate_until_consumed():
    compiled = compile_program(".a.b.c")
    stream = compiled.run(doc(5))  # creating the stream must not raise
    with pytest.raises(JqError):
        next(stream)


def test_consumer_that_stops_early_never_sees_a_later_error():
    stream = compile_program(".[] | .a, .a").run(doc([{"a": 1}, 2]))
    assert json.loads(dumps(next(stream))) == 1
    assert json.loads(dumps(next(stream))) == 1
    with pytest.raises(JqError):
        next(stream)


def test_run_returns_an_iterator_without_consuming_input():
    compiled = compile_program(".")
    stream = compiled.run(doc(7))
    assert iter(stream) is stream


def test_path_iterator_is_lazy_too():
    # The second output's access is invalid in path mode, but it is never reached.
    stream = compile_program(".a, (1 | .b)").paths(doc({"a": 1}))
    path, value = next(stream)
    assert path == ["a"]
    assert value == 1
    with pytest.raises(JqError):
        next(stream)


# ----- compile-time rejection and the builtin registry --------------------------------------


def test_syntax_error_raises_compile_error():
    with pytest.raises(CompileError):
        compile_program(".a |")


def test_undefined_function_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("nope(1)")


def test_builtin_with_wrong_arity_is_not_defined():
    with pytest.raises(CompileError):
        compile_program("empty(1)")


def test_builtin_fn_receives_bound_args_and_context(clean_registries):
    seen = {}

    def capture(value, args, context):
        seen["context"] = context
        yield from args[0].values(value)

    register_builtin("probe_capture", 1, capture)
    context = Context(env={"K": 1})
    outputs = compile_program("probe_capture(.a)").run(doc({"a": 4}), context)
    assert [json.loads(dumps(out)) for out in outputs] == [4]
    assert seen["context"] is context


def test_builtin_path_fn_serves_path_mode(clean_registries):
    def value_fn(value, args, context):
        yield value

    def path_fn(value, path, args, context):
        yield (path, value)

    register_builtin("probe_path", 0, value_fn, path_fn)
    assert paths_of("probe_path", {"a": 1}) == [[]]


def test_builtin_without_path_fn_yields_none_paths(clean_registries):
    def fn(value, args, context):
        yield 1
        yield 2

    register_builtin("probe_nopath", 0, fn)
    assert paths_of("probe_nopath", None) == [None, None]


def test_recurse_builtin_path_mode_matches_descent():
    assert paths_of("recurse", {"a": [1]}) == paths_of("..", {"a": [1]})


def test_register_node_adds_an_evaluator_without_rewriting_the_core(clean_registries):
    class _Constant(interp.Evaluator):
        def values(self, value, env, context):
            yield "format"

        def paths(self, value, path, env, context):
            yield (None, "format")

    register_node(nodes.Format, lambda node, compile_child: _Constant())
    assert run("@base64", None) == ["format"]


def test_unregistered_node_kind_is_a_compile_error():
    # Assignment is parsed but has no evaluator yet (a later story delivers it). label and break
    # were this check's example until the generator-control story registered them.
    with pytest.raises(CompileError):
        compile_program(".a = 1")


def test_compile_program_rejects_defs_only_programs():
    with pytest.raises(CompileError):
        compile_program("def f: 1;")


def test_program_paths_returns_a_list_path():
    (path, value), = list(compile_program(".a").paths(doc({"a": 1})))
    assert isinstance(path, list)
    assert path == ["a"]
    assert value == 1


def test_jq_error_is_not_a_break_or_halt_and_carries_its_value():
    error = JqError("boom")
    assert error_value(error) == "boom"
    assert not isinstance(error, (interp.Break, interp.Halt))


def test_halt_and_break_carry_their_fields():
    halt = interp.Halt(5, "bye")
    assert (halt.code, halt.message) == (5, "bye")
    brk = interp.Break("label-1")
    assert brk.label == "label-1"
