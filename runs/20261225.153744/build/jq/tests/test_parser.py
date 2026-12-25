"""Parser (jqi.parser.parse and parse_library): AST shape, precedence and syntax errors.

Each test parses program text, reads the AST back and compares it with the expected node, or
expects CompileError as the declared failure signal. No test compares message wording.
"""

import pytest

from jqi.lexer import CompileError
from jqi.nodes import (
    Alternative, And, Array, ArrayPattern, Assign, BinOp, Bind, Break, Call, Comma, Def, Format,
    Foreach, Identity, If, Import, Index, Iterate, Label, Literal, Neg, Object, ObjectPattern,
    ObjectPatternEntry, Or, Param, Pipe, Recurse, Reduce, Slice, Try, Var, VarPattern,
)
from jqi.parser import parse, parse_library


def field(name):
    return Index(Identity(), Literal(name))


def body(source):
    return parse(source).body


# ----- declared acceptance behaviour (mirrors the Programmatic Acceptance in FEATURE-Parser.md) ---


def test_parser_precedence_nests_every_binary_level_in_grammar_order():
    tree = body(".a | .b, .c // .d // .e = .f or .g and .h == .i + .j * .k")
    right = Or(field("f"), And(field("g"), BinOp("==", field("h"), BinOp("+", field("i"), BinOp("*", field("j"), field("k"))))))
    expected = Pipe(field("a"), Comma(field("b"), Alternative(field("c"), Alternative(field("d"), Assign("=", field("e"), right)))))
    assert tree == expected


def test_parser_subtraction_is_left_associative():
    assert body("1 - 2 - 3") == BinOp("-", BinOp("-", Literal(1.0), Literal(2.0)), Literal(3.0))


def test_parser_pipe_is_right_associative():
    assert body(".a | .b | .c") == Pipe(field("a"), Pipe(field("b"), field("c")))


def test_parser_def_extends_rightwards_over_the_pipe():
    call = Call("f")
    assert body("def f: .; f | f, f") == Def("f", (), Identity(), Pipe(call, Comma(call, call)))


def test_parser_as_binds_the_whole_preceding_operator_expression():
    assert body("1 + 2 as $x | $x, $x") == Bind(BinOp("+", Literal(1.0), Literal(2.0)), (VarPattern("x"),), Comma(Var("x"), Var("x")))


def test_parser_label_extends_rightwards_and_break_names_the_label():
    assert body("label $out | ., break $out") == Label("out", Comma(Identity(), Break("out")))


def test_parser_try_takes_a_single_term_on_the_right_of_a_binary_operator():
    expected = BinOp("+", BinOp("+", Literal(1.0), Try(Literal(2.0), Literal(3.0))), Literal(4.0))
    assert body("1 + try 2 catch 3 + 4") == expected


def test_parser_try_without_catch_binds_tighter_than_alternative():
    assert body("try error(0) // 1") == Alternative(Try(Call("error", (Literal(0.0),))), Literal(1.0))


def test_parser_unary_minus_takes_a_term_with_its_suffixes():
    assert body("-.?") == Neg(Try(Identity()))


def test_parser_suffix_chain_keeps_order_and_optional_flags():
    inner = Index(Index(Index(Identity(), Literal("a")), Literal("b"), True), Literal(0.0))
    assert body(".a.b?[0][1:][]?") == Iterate(Slice(inner, Literal(1.0), Literal(None)), True)


def test_parser_dotted_string_and_bracket_suffixes():
    assert body('."a".["b"].[]') == Iterate(Index(Index(Identity(), Literal("a")), Literal("b")))


def test_parser_unary_minus_applies_to_a_variable_field():
    assert body("-$x.a") == Neg(Index(Var("x"), Literal("a")))


def test_parser_format_applies_to_interpolations_only():
    expected = BinOp("+", BinOp("+", Literal("x"), Pipe(field("a"), Format("base64"))), Literal("y"))
    assert body(r'@base64 "x\(.a)y"') == expected


def test_parser_string_interpolation_without_leading_text_starts_from_empty_literal():
    assert body(r'"\(.a)"') == BinOp("+", Literal(""), Pipe(field("a"), Format("text")))


def test_parser_string_escapes_decode_and_constant_strings_are_one_literal():
    assert body(r'"a\tb"') == Literal("a" + chr(9) + "b")


def test_parser_bare_format_is_a_format_node():
    assert body("@json") == Format("json")


def test_parser_object_key_forms_including_shorthands_keywords_and_loc():
    tree = body('{a, "b", $c, d: 1 | 2, (.e): 3, if: 4,\n$__loc__,}')
    expected = Object((
        (Literal("a"), field("a")),
        (Literal("b"), None),
        (Literal("c"), Var("c")),
        (Literal("d"), Pipe(Literal(1.0), Literal(2.0))),
        (field("e"), Literal(3.0)),
        (Literal("if"), Literal(4.0)),
        (Literal("__loc__"), Literal({"file": "<top-level>", "line": 2})),
    ))
    assert tree == expected


def test_parser_destructuring_alternatives_reduce_foreach_and_elif():
    tree = body(". as [$a, {b: $c, $d}] ?// $e | .")
    entries = (ObjectPatternEntry(Literal("b"), None, VarPattern("c")), ObjectPatternEntry(Literal("d"), "d", None))
    patterns = (ArrayPattern((VarPattern("a"), ObjectPattern(entries))), VarPattern("e"))
    assert tree == Bind(Identity(), patterns, Identity())
    source, x = Iterate(Identity()), (VarPattern("x"),)
    assert body("reduce .[] as $x (0; $x)") == Reduce(source, x, Literal(0.0), Var("x"))
    assert body("foreach .[] as $x (0; $x)") == Foreach(source, x, Literal(0.0), Var("x"))
    assert body("foreach .[] as $x (0; $x; .)") == Foreach(source, x, Literal(0.0), Var("x"), Identity())
    assert body("if . then 1 elif . then 2 end") == If(Identity(), Literal(1.0), If(Identity(), Literal(2.0), Identity()))
    assert body("$$$$v") == Var("v")


def test_parser_module_import_and_include_directives():
    program = parse('module {}; import "m" as $d; include "n"; .')
    assert program.body == Identity()
    assert program.module == Object(())
    assert program.imports == (Import(Literal("m"), "d", True, None), Import(Literal("n"), None, False, None))


def test_parser_library_returns_definitions_with_value_and_filter_params():
    definitions = parse_library("def a: 1; def b($x; g): g;")
    assert [d.name for d in definitions] == ["a", "b"]
    assert definitions[1].params == (Param("x", True), Param("g", False))


@pytest.mark.parametrize("source", ["{", "}", "%::wat", ". as [] | null", ". as {} | null",
                                    "{1+2:3}", "{a:1, 2}", ".foo::bar", "break", "if . then 1",
                                    ". == . == .", ". = . = .", "(.]", '"abc'])
def test_parser_rejects_syntax_errors_with_compile_error(source):
    with pytest.raises(CompileError):
        parse(source)


# ----- finer coverage of each syntactic form -----------------------------------------------


def test_parser_empty_program_has_no_body_and_no_directives():
    program = parse("")
    assert program.body is None and program.imports == () and program.module is None


def test_parser_identity_recurse_and_literals():
    assert body(".") == Identity()
    assert body("..") == Recurse()
    assert body("null") == Literal(None)
    assert body("true") == Literal(True)
    assert body("false") == Literal(False)
    assert body("42") == Literal(42.0)


def test_parser_field_suffix_applies_to_a_parenthesised_literal():
    assert body("(1).a") == Index(Literal(1.0), Literal("a"))


def test_parser_field_suffix_applies_to_recurse_with_a_space():
    assert body(".. .a") == Index(Recurse(), Literal("a"))


def test_parser_keyword_names_are_valid_field_suffixes():
    assert body(".and") == field("and")


def test_parser_bracket_index_takes_a_full_query_key():
    assert body(".[.a | .b]") == Index(Identity(), Pipe(field("a"), field("b")))


def test_parser_slice_with_only_a_start_and_only_an_end():
    assert body(".[2:]") == Slice(Identity(), Literal(2.0), Literal(None))
    assert body(".[:3]") == Slice(Identity(), Literal(None), Literal(3.0))


def test_parser_optional_index_and_try_are_distinct():
    assert body(".a?") == Index(Identity(), Literal("a"), True)
    assert body(".a??") == Try(Index(Identity(), Literal("a"), True))


def test_parser_iterate_applies_to_a_bracketed_term_and_an_optional_flag():
    assert body(".[]?") == Iterate(Identity(), True)
    assert body("f[]") == Iterate(Call("f"))


def test_parser_quoted_key_with_optional_marker():
    assert body('."a"?') == Index(Identity(), Literal("a"), True)


def test_parser_comma_is_left_associative_and_below_alternative():
    assert body("1, 2, 3") == Comma(Comma(Literal(1.0), Literal(2.0)), Literal(3.0))
    assert body("1, 2 // 3") == Comma(Literal(1.0), Alternative(Literal(2.0), Literal(3.0)))


def test_parser_pipe_is_lowest_and_comma_groups_under_it():
    assert body("1, 2 | 3") == Pipe(Comma(Literal(1.0), Literal(2.0)), Literal(3.0))


def test_parser_alternative_is_right_associative():
    assert body("1 // 2 // 3") == Alternative(Literal(1.0), Alternative(Literal(2.0), Literal(3.0)))


def test_parser_assignment_binds_tighter_than_alternative():
    assert body(".a = 1 // 2") == Alternative(Assign("=", field("a"), Literal(1.0)), Literal(2.0))
    assert body(".a // .b = 1") == Alternative(field("a"), Assign("=", field("b"), Literal(1.0)))


@pytest.mark.parametrize("op", ["=", "|=", "+=", "-=", "*=", "/=", "%=", "//="])
def test_parser_every_assignment_operator_builds_assign(op):
    assert body(f".a {op} 1") == Assign(op, field("a"), Literal(1.0))


def test_parser_or_and_and_are_left_associative():
    assert body("1 or 2 or 3") == Or(Or(Literal(1.0), Literal(2.0)), Literal(3.0))
    assert body("1 and 2 and 3") == And(And(Literal(1.0), Literal(2.0)), Literal(3.0))


def test_parser_or_binds_looser_than_and():
    assert body("1 or 2 and 3") == Or(Literal(1.0), And(Literal(2.0), Literal(3.0)))


@pytest.mark.parametrize("op", ["==", "!=", "<", ">", "<=", ">="])
def test_parser_every_comparison_operator_builds_binop(op):
    assert body(f"1 {op} 2") == BinOp(op, Literal(1.0), Literal(2.0))


def test_parser_multiplicative_binds_tighter_than_additive():
    assert body("1 + 2 * 3") == BinOp("+", Literal(1.0), BinOp("*", Literal(2.0), Literal(3.0)))
    assert body("8 / 4 % 3") == BinOp("%", BinOp("/", Literal(8.0), Literal(4.0)), Literal(3.0))


def test_parser_comparison_binds_looser_than_additive():
    assert body("1 + 2 == 3") == BinOp("==", BinOp("+", Literal(1.0), Literal(2.0)), Literal(3.0))


def test_parser_unary_minus_on_a_parenthesised_query():
    assert body("-(1 + 2)") == Neg(BinOp("+", Literal(1.0), Literal(2.0)))


def test_parser_array_forms():
    assert body("[]") == Array(None)
    assert body("[.a, .b]") == Array(Comma(field("a"), field("b")))


def test_parser_object_empty_and_trailing_comma():
    assert body("{}") == Object(())
    assert body("{a: 1,}") == Object(((Literal("a"), Literal(1.0)),))


def test_parser_object_value_is_a_pipe_of_non_comma_expressions():
    assert body("{a: 1 | 2 | 3}") == Object(((Literal("a"), Pipe(Literal(1.0), Pipe(Literal(2.0), Literal(3.0)))),))


def test_parser_object_string_keys_with_values_and_shorthand():
    assert body('{"a": 1, "b"}') == Object(((Literal("a"), Literal(1.0)), (Literal("b"), None)))


def test_parser_object_interpolated_string_key_is_an_expression():
    assert body(r'{"a\(1)": 2}').entries[0][0] == BinOp("+", Literal("a"), Pipe(Literal(1.0), Format("text")))


def test_parser_object_variable_key_uses_its_value_as_the_key():
    assert body("{$x: 1}") == Object(((Var("x"), Literal(1.0)),))


def test_parser_object_keyword_shorthand_indexes_the_input():
    assert body("{if}") == Object(((Literal("if"), field("if")),))


def test_parser_object_parenthesised_key_with_string_constant_is_accepted():
    assert body('{("a"): 1}') == Object(((Literal("a"), Literal(1.0)),))


def test_parser_reduce_source_is_an_operator_expression():
    assert body("reduce 1 + 2 as $x (0; $x)") == Reduce(BinOp("+", Literal(1.0), Literal(2.0)), (VarPattern("x"),), Literal(0.0), Var("x"))


def test_parser_reduce_accepts_alternative_patterns_separated_by_optional_destructuring():
    tree = body("reduce .[] as [$a] ?// $b (0; $a)")
    assert tree.patterns == (ArrayPattern((VarPattern("a"),)), VarPattern("b"))


def test_parser_if_without_else_uses_identity():
    assert body("if . then 1 end") == If(Identity(), Literal(1.0), Identity())


def test_parser_if_with_else():
    assert body("if . then 1 else 2 end") == If(Identity(), Literal(1.0), Literal(2.0))


def test_parser_try_with_catch_and_without():
    assert body("try 1 catch 2") == Try(Literal(1.0), Literal(2.0))
    assert body("try 1") == Try(Literal(1.0))


def test_parser_try_body_includes_its_suffixes():
    assert body("try .a.b") == Try(Index(Index(Identity(), Literal("a")), Literal("b")))


def test_parser_try_handler_is_a_single_term():
    assert body("try 1 catch 2 + 3") == BinOp("+", Try(Literal(1.0), Literal(2.0)), Literal(3.0))


def test_parser_bare_identifier_is_a_call_with_no_arguments():
    assert body("length") == Call("length", ())


def test_parser_call_arguments_are_separated_by_semicolons():
    assert body("f(1; .a, .b)") == Call("f", (Literal(1.0), Comma(field("a"), field("b"))))


def test_parser_definition_with_several_parameters_and_nesting():
    tree = body("def f($a; g): def h: g; h; f(1; .)")
    assert tree == Def("f", (Param("a", True), Param("g", False)), Def("h", (), Call("g"), Call("h")), Call("f", (Literal(1.0), Identity())))


def test_parser_definition_only_program_has_no_body():
    program = parse("def f: 1;")
    assert program.body is None


def test_parser_definitions_followed_by_query_nest_as_def_chain():
    tree = body("def a: 1; def b: 2; a, b")
    assert tree == Def("a", (), Literal(1.0), Def("b", (), Literal(2.0), Comma(Call("a"), Call("b"))))


def test_parser_library_definitions_have_no_rest():
    definitions = parse_library("def f: 1; def g(x): x;")
    assert all(d.rest is None for d in definitions)


def test_parser_library_accepts_empty_source():
    assert parse_library("") == ()


def test_parser_library_rejects_a_main_expression():
    with pytest.raises(CompileError):
        parse_library("def f: 1; .")


def test_parser_break_requires_a_label_variable():
    assert body("break $x") == Break("x")


def test_parser_label_body_takes_the_rest_of_the_query():
    assert body("label $x | 1, 2 | 3") == Label("x", Pipe(Comma(Literal(1.0), Literal(2.0)), Literal(3.0)))


def test_parser_bind_body_takes_the_rest_of_the_query():
    assert body(". as $x | 1 | $x") == Bind(Identity(), (VarPattern("x"),), Pipe(Literal(1.0), Var("x")))


def test_parser_object_destructuring_pattern_entries():
    tree = body(". as {a: $x, $b, (\"c\"): [$d]} | .")
    entries = (
        ObjectPatternEntry(Literal("a"), None, VarPattern("x")),
        ObjectPatternEntry(Literal("b"), "b", None),
        ObjectPatternEntry(Literal("c"), None, ArrayPattern((VarPattern("d"),))),
    )
    assert tree.patterns == (ObjectPattern(entries),)


def test_parser_object_pattern_with_keyword_and_binding_pair():
    tree = body(". as {if: $x, $y: $z} | .")
    assert tree.patterns == (ObjectPattern((
        ObjectPatternEntry(Literal("if"), None, VarPattern("x")),
        ObjectPatternEntry(Literal("y"), "y", VarPattern("z")),
    )),)


def test_parser_loc_object_carries_the_token_line():
    assert body("\n\n$__loc__") == Literal({"file": "<top-level>", "line": 3})


def test_parser_double_dollar_pattern_needs_three_dollars_then_binding():
    with pytest.raises(CompileError):
        parse("$$v")


def test_parser_import_with_metadata_and_code_alias():
    program = parse('import "a" as a {search: "./"}; .')
    assert program.imports == (Import(Literal("a"), "a", False, Object(((Literal("search"), Literal("./")),))),)


def test_parser_include_with_metadata():
    program = parse('include "a" {x: 1}; .')
    assert program.imports == (Import(Literal("a"), None, False, Object(((Literal("x"), Literal(1.0)),))),)


def test_parser_module_metadata_is_retained_as_a_node():
    assert parse('module {version: 1}; .').module == Object(((Literal("version"), Literal(1.0)),))


def test_parser_imports_must_precede_the_query():
    with pytest.raises(CompileError):
        parse('. ; import "a" as a; .')


def test_parser_string_key_keyword_shorthand_in_pattern_requires_colon():
    with pytest.raises(CompileError):
        parse(". as {a} | .")


@pytest.mark.parametrize("source", ["{(0): 1}", "{(null): 1}", "{(true): 1}", ". as {(0): $x} | $x"])
def test_parser_rejects_a_literal_non_string_object_key(source):
    with pytest.raises(CompileError):
        parse(source)


def test_parser_trailing_comma_is_not_allowed_in_a_pattern():
    with pytest.raises(CompileError):
        parse(". as [$a,] | .")


def test_parser_empty_pattern_is_rejected():
    with pytest.raises(CompileError):
        parse(". as [] | .")


def test_parser_unterminated_if_is_rejected():
    with pytest.raises(CompileError):
        parse("if . then 1 else 2")


def test_parser_break_without_a_variable_is_rejected():
    with pytest.raises(CompileError):
        parse("break")


def test_parser_unclosed_parenthesis_is_rejected():
    with pytest.raises(CompileError):
        parse("(1 + 2")


def test_parser_invalid_character_is_rejected():
    with pytest.raises(CompileError):
        parse("!")


def test_parser_dangling_operator_is_rejected():
    with pytest.raises(CompileError):
        parse("1 +")


def test_parser_lone_pipe_is_rejected():
    with pytest.raises(CompileError):
        parse("|")


def test_parser_deep_nesting_raises_compile_error_not_recursion_error():
    source = "(" * 5000 + "1" + ")" * 5000
    with pytest.raises(CompileError):
        parse(source)


def test_parser_parses_every_non_failing_program_of_the_staged_corpus():
    """Corpus coverage for the front end: every valid case parses; every %%FAIL syntax case is rejected.

    Static-check cases (undefined names, constant-ness of module and import metadata) are not
    syntax errors and are excluded from this sweep; they belong to the static checks.
    """
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(root / "sources"))
    try:
        import run_conformance as harness
    finally:
        sys.path.remove(str(root / "sources"))
    cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
    static = {
        "module (.+1); 0", "module []; 0", "include \"a\" (.+1); 0", "include \"a\" []; 0",
        "include \"\\(a)\"; 0", "import \"syntaxerror\" as e; .", "{(0):1}", "{non_const:., (0):1}",
        ". as $foo | break $foo", ". as $foo | [$foo, $bar]", ". as {(true):$foo} | $foo",
    }
    for case in cases:
        if case.program in static:
            continue
        if case.expect_failure:
            with pytest.raises(CompileError):
                parse(case.program)
        else:
            parse(case.program)
