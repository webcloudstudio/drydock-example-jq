"""Parser behaviour: precedence, associativity, binding extent, and every major syntactic form."""

from __future__ import annotations

import pytest

from jqlang import syntax as s
from jqlang.errors import CompileError
from jqlang.parser import parse


def body(source: str) -> s.Node:
    return parse(source).body


def lit(value):
    return s.Literal(value)


def ident():
    return s.Identity()


# --------------------------------------------------------------------------------------------
# Whole-program shape
# --------------------------------------------------------------------------------------------


def test_identity_program():
    assert parse(".") == s.Program(None, (), s.Identity())


@pytest.mark.parametrize("source", ["", "   ", "\n# only a comment\n"])
def test_empty_program_is_a_compile_error(source):
    with pytest.raises(CompileError):
        parse(source)


def test_defs_only_program_is_a_compile_error():
    with pytest.raises(CompileError):
        parse("def f: 1;")


def test_module_metadata_is_recorded():
    program = parse("module {}; .")
    assert program.module == s.Module(s.Object(()))


def test_module_grammar_errors_are_compile_errors():
    for source in ["module (.+1); 0", "module []; 0", "module {a: .b}; 0"]:
        with pytest.raises(CompileError):
            parse(source)


@pytest.mark.parametrize(
    "source",
    ['include "a" (.+1); 0', 'include "a" []; 0', 'include "\\ "; 0', 'include "\\(a)"; 0'],
)
def test_include_grammar_errors_are_compile_errors(source):
    with pytest.raises(CompileError):
        parse(source)


def test_import_records_alias_and_binding():
    program = parse('import "a" as $x; import "b" as y; .')
    assert program.imports == (
        s.Import("a", "x", False, True, None),
        s.Import("b", "y", False, False, None),
    )


def test_include_has_no_alias():
    program = parse('include "c"; .')
    assert program.imports == (s.Import("c", None, True, False, None),)


# --------------------------------------------------------------------------------------------
# Precedence and associativity
# --------------------------------------------------------------------------------------------


def test_multiplication_binds_tighter_than_addition():
    assert body("1 + 2 * 3") == s.Binary("+", lit(1), s.Binary("*", lit(2), lit(3)))


def test_additive_operators_are_left_associative():
    assert body("1 - 2 - 3") == s.Binary("-", s.Binary("-", lit(1), lit(2)), lit(3))


def test_alternative_is_right_associative():
    assert body("1 // 2 // 3") == s.Binary("//", lit(1), s.Binary("//", lit(2), lit(3)))


def test_alternative_is_looser_than_or_and_and():
    assert body("1 or 2 // 3") == s.Binary("//", s.Binary("or", lit(1), lit(2)), lit(3))
    assert body("1 and 2 or 3") == s.Binary("or", s.Binary("and", lit(1), lit(2)), lit(3))


def test_assignment_binds_tighter_than_alternative():
    assert body(".a = 1 // 2") == s.Binary(
        "//", s.Assign("=", s.Index(ident(), lit("a")), lit(1)), lit(2)
    )


def test_comparison_is_non_associative():
    with pytest.raises(CompileError):
        parse("1 == 2 == 3")


def test_assignment_is_non_associative():
    with pytest.raises(CompileError):
        parse(".a = .b = 1")


def test_pipe_is_right_associative_and_loosest():
    assert body("1, 2 | 3 | 4") == s.Pipe(
        s.Comma(lit(1), lit(2)), s.Pipe(lit(3), lit(4))
    )


def test_comma_is_left_associative():
    assert body("1, 2, 3") == s.Comma(s.Comma(lit(1), lit(2)), lit(3))


def test_try_body_and_handler_bind_tighter_than_binary_operators():
    assert body("1 + try 2 catch 3 + 4") == s.Binary(
        "+", s.Binary("+", lit(1), s.Try(lit(2), lit(3))), lit(4)
    )


def test_unary_minus_applies_to_a_term():
    assert body("-1") == s.Negate(lit(1))
    assert body("-.a[0]") == s.Negate(s.Index(s.Index(ident(), lit("a")), lit(0)))
    assert body("1 - -1") == s.Binary("-", lit(1), s.Negate(lit(1)))


def test_as_binding_extends_as_far_right_as_possible():
    assert body("1 as $x | 2, 3") == s.Bind(
        lit(1), (s.PVariable("x"),), s.Comma(lit(2), lit(3))
    )


def test_label_extends_as_far_right_as_possible():
    assert body("label $out | 1, break $out") == s.Label(
        "out", s.Comma(lit(1), s.Break("out"))
    )


def test_def_extends_as_far_right_as_possible():
    assert body("def f: 1; f | g") == s.Def(
        "f", (), lit(1), s.Pipe(s.Call("f", ()), s.Call("g", ()))
    )


def test_pipe_after_as_binding_is_inside_the_binding():
    assert body(". as $x | $x | 1") == s.Bind(
        ident(), (s.PVariable("x"),), s.Pipe(s.Variable("x"), lit(1))
    )


# --------------------------------------------------------------------------------------------
# Terms and postfix forms
# --------------------------------------------------------------------------------------------


def test_literals_and_keyword_constants():
    assert body("true") == lit(True)
    assert body("false") == lit(False)
    assert body("null") == lit(None)
    assert body("[]") == s.Array(None)
    assert body("{}") == s.Object(())


def test_field_index_and_bracket_forms():
    assert body(".a.b") == s.Index(s.Index(ident(), lit("a")), lit("b"))
    assert body('.a."b"') == s.Index(s.Index(ident(), lit("a")), s.Str(("b",)))
    assert body('.a.["b"]') == s.Index(s.Index(ident(), lit("a")), s.Str(("b",)))
    assert body(".a[0]") == s.Index(s.Index(ident(), lit("a")), lit(0))


def test_optional_suffix_wraps_the_term_in_try():
    assert body(".a?") == s.Try(s.Index(ident(), lit("a")), None)


def test_slices_and_iterate():
    assert body(".[1:2]") == s.Slice(ident(), lit(1), lit(2))
    assert body(".[:1]") == s.Slice(ident(), None, lit(1))
    assert body(".[1:]") == s.Slice(ident(), lit(1), None)
    assert body(".[]") == s.Iterate(ident())


def test_recurse_descent():
    assert body("..") == s.Recurse()


def test_string_with_interpolation_and_format():
    assert body('@base64 "x\\(.)y"') == s.Str(("x", ident(), "y"), "base64")
    assert body("@uri") == s.Format("uri")


def test_string_escape_is_decoded_in_the_tree():
    assert body('"a\\tb"') == s.Str(("a\tb",))


def test_call_with_arguments_separated_by_semicolons():
    assert body("f(1; 2)") == s.Call("f", (lit(1), lit(2)))


def test_variable_and_location():
    assert body("$x") == s.Variable("x")
    assert body("$__loc__") == s.Location()


def test_parenthesised_query_groups_without_a_node():
    assert body("(1 + 2) * 3") == s.Binary("*", s.Binary("+", lit(1), lit(2)), lit(3))


def test_consume_variable_form():
    assert body("$$$$x") == s.ConsumeVariable("x")


# --------------------------------------------------------------------------------------------
# Control forms
# --------------------------------------------------------------------------------------------


def test_reduce_and_foreach_shapes():
    assert body("reduce .[] as $x (0; . + $x)") == s.Reduce(
        s.Iterate(ident()),
        (s.PVariable("x"),),
        lit(0),
        s.Binary("+", ident(), s.Variable("x")),
    )
    assert body("foreach .[] as $x (0; . + $x; .)") == s.Foreach(
        s.Iterate(ident()),
        (s.PVariable("x"),),
        lit(0),
        s.Binary("+", ident(), s.Variable("x")),
        ident(),
    )
    assert body("foreach .[] as $x (0; . + $x)").extract is None


def test_if_without_else_has_no_otherwise_branch():
    assert body("if . then 1 end") == s.If(ident(), lit(1), None)


def test_elif_chain_nests_conditionals():
    assert body("if . then 1 elif . then 2 else 3 end") == s.If(
        ident(), lit(1), s.If(ident(), lit(2), lit(3))
    )


def test_try_without_handler():
    assert body("try error") == s.Try(s.Call("error", ()), None)


def test_break_needs_a_label():
    assert body("label $out | break $out") == s.Label("out", s.Break("out"))
    with pytest.raises(CompileError):
        parse("break")


def test_function_definition_parameters():
    assert body("def f(a; $b): a + $b; f(1; 2)") == s.Def(
        "f",
        (s.Param("a", False), s.Param("b", True)),
        s.Binary("+", s.Call("a", ()), s.Variable("b")),
        s.Call("f", (lit(1), lit(2))),
    )


# --------------------------------------------------------------------------------------------
# Object construction and keywords as keys
# --------------------------------------------------------------------------------------------


def test_object_shorthand_forms():
    assert body("{a, $b}") == s.Object((
        s.ObjectEntry(lit("a"), s.Index(ident(), lit("a"))),
        s.ObjectEntry(lit("b"), s.Variable("b")),
    ))


def test_object_with_every_key_form():
    tree = body('{a: 1, "b": 2, (.c): 3, if: 4, $__loc__, $d: 5}')
    assert tree == s.Object((
        s.ObjectEntry(lit("a"), lit(1)),
        s.ObjectEntry(s.Str(("b",)), lit(2)),
        s.ObjectEntry(s.Index(ident(), lit("c")), lit(3)),
        s.ObjectEntry(lit("if"), lit(4)),
        s.ObjectEntry(lit("__loc__"), s.Location()),
        s.ObjectEntry(s.Variable("d"), lit(5)),
    ))


def test_object_value_allows_pipe_but_not_comma():
    assert body("{a: 1 | 2}") == s.Object((s.ObjectEntry(lit("a"), s.Pipe(lit(1), lit(2))),))
    with pytest.raises(CompileError):
        parse("{a: 1, 2}")


def test_object_allows_trailing_comma():
    assert body("{a: 1,}") == s.Object((s.ObjectEntry(lit("a"), lit(1)),))


def test_keyword_is_usable_as_a_variable_name():
    assert body("$if") == s.Variable("if")
    assert body(". as $end | $end") == s.Bind(
        ident(), (s.PVariable("end"),), s.Variable("end")
    )


def test_constant_non_string_object_key_is_a_compile_error():
    with pytest.raises(CompileError):
        parse("{(1): 2}")


# --------------------------------------------------------------------------------------------
# Destructuring
# --------------------------------------------------------------------------------------------


def test_array_and_object_patterns():
    tree = body(". as [$a, {b: $c}] | $a")
    assert tree == s.Bind(
        ident(),
        (s.PArray((
            s.PVariable("a"),
            s.PObject((s.PObjectEntry(lit("b"), None, s.PVariable("c")),)),
        )),),
        s.Variable("a"),
    )


def test_alternative_patterns_are_all_kept():
    tree = body(". as [$a] ?// $d | $a")
    assert tree.patterns == (
        s.PArray((s.PVariable("a"),)),
        s.PVariable("d"),
    )


def test_object_pattern_binds_variable_and_destructures():
    tree = body(". as {$a: [$b]} | $a")
    assert tree.patterns == (
        s.PObject((s.PObjectEntry(lit("a"), "a", s.PArray((s.PVariable("b"),))),)),
    )


def test_object_pattern_with_string_and_expression_keys():
    tree = body('. as {"a": $x, (.k): $y} | $x')
    assert tree.patterns[0].entries == (
        s.PObjectEntry(s.Str(("a",)), None, s.PVariable("x")),
        s.PObjectEntry(s.Index(ident(), lit("k")), None, s.PVariable("y")),
    )


# --------------------------------------------------------------------------------------------
# Rejected programs
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "source",
    ["}", "(", "1 .", "%::wat", ".a b", "if . then 1", "try", "reduce .", "def f: 1",
     "{a 1}", "[1 2]", "$", "1 2", ". as [$a", "@", "{(1): 2}", "[1,]"],
)
def test_invalid_programs_are_compile_errors(source):
    with pytest.raises(CompileError) as excinfo:
        parse(source)
    assert excinfo.value.message


def test_parser_error_is_a_compile_error_not_another_exception():
    with pytest.raises(CompileError):
        parse("((((")


def test_deeply_nested_program_is_a_compile_error_not_a_crash():
    with pytest.raises(CompileError):
        parse("(" * 5000 + "1" + ")" * 5000)
