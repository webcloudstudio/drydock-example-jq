"""LANG-002: parsing jq tokens into an abstract syntax tree (jqi.parser).

Each test calls ``parse`` and compares the returned tree with the expected tree. Nothing here
inspects a message.
"""

import pytest

from jqi.errors import CompileError
from jqi.parser import (
    Alternative,
    And,
    Array,
    Assign,
    BinOp,
    Bind,
    Break,
    Call,
    Comma,
    Format,
    FuncDef,
    Foreach,
    Identity,
    If,
    Import,
    Index,
    Interpolation,
    Iterate,
    Label,
    Literal,
    Loc,
    Module,
    Negate,
    Object,
    ObjectEntry,
    Or,
    PatternArray,
    PatternEntry,
    PatternObject,
    PatternVar,
    Pipe,
    Reduce,
    Slice,
    Try,
    Var,
    parse,
)
from jqi.values import JNum


def num(text: str) -> Literal:
    """The literal node for a number spelled ``text``."""
    return Literal(JNum(float(text), text))


def field(target, name: str, optional: bool = False) -> Index:
    return Index(target, Literal(name), optional)


# --- acceptance: parser-precedence ---------------------------------------------------------------


def test_pipe_binds_loosest_and_comma_groups_inside_it() -> None:
    assert parse(".a, .b | .c") == Pipe(
        Comma(field(Identity(), "a"), field(Identity(), "b")), field(Identity(), "c")
    )


def test_multiplication_binds_tighter_than_addition() -> None:
    node = parse("1 + 2 * 3")
    assert node.op == "+" and node.right.op == "*"


def test_subtraction_is_left_associative() -> None:
    node = parse("1 - 2 - 3")
    assert node.op == "-" and node.left.op == "-"


def test_alternative_is_right_associative() -> None:
    node = parse(".a // .b // .c")
    assert isinstance(node, Alternative) and isinstance(node.right, Alternative)


def test_assignment_binds_tighter_than_alternative() -> None:
    node = parse(".a // .b = 1")
    assert isinstance(node, Alternative) and isinstance(node.right, Assign)


def test_update_assignment_takes_an_or_expression_as_value() -> None:
    node = parse(".x |= 1 or 2")
    assert node == Assign("|=", field(Identity(), "x"), Or(num("1"), num("2")))


def test_try_ends_before_a_binary_operator() -> None:
    node = parse("try .a + 1")
    assert isinstance(node, BinOp) and isinstance(node.left, Try)
    assert node.left.handler is None


def test_negation_applies_to_the_suffixed_term() -> None:
    assert parse("-.a") == Negate(field(Identity(), "a"))


def test_as_source_is_the_whole_sum_and_body_is_the_rest_of_the_query() -> None:
    node = parse("1 + 2 as $x | $x, 3")
    assert isinstance(node, Bind)
    assert isinstance(node.source, BinOp)
    assert isinstance(node.body, Comma)


# --- acceptance: parser-term-forms ---------------------------------------------------------------


def test_suffix_chain_with_trailing_optional_iterate() -> None:
    node = parse(".a.b[0][]?")
    assert node == Iterate(
        Index(field(field(Identity(), "a"), "b"), num("0"), False), True
    )
    assert node.target.target.key.value == "b"


def test_slice_with_omitted_end_has_none_end() -> None:
    assert parse(".[1:]") == Slice(Identity(), num("1"), None, False)


def test_object_shorthands_and_keyword_keys() -> None:
    node = parse('{a, "b", $c, if: 1, ("d"): .e | .f}')
    assert isinstance(node, Object) and len(node.entries) == 5
    assert node.entries[0].value is None and node.entries[1].value is None
    assert isinstance(node.entries[2].value, Var)
    assert node.entries[3].key.value == "if"
    assert isinstance(node.entries[4].value, Pipe)


def test_destructuring_alternatives_collect_every_pattern() -> None:
    node = parse(". as {as: $kw, $a: [$b]} ?// [$c] ?// $d | $d")
    assert isinstance(node, Bind) and len(node.patterns) == 3


def test_reduce_source_is_an_expression() -> None:
    node = parse("reduce .[] / .[] as $i (0; . + $i)")
    assert isinstance(node, Reduce) and isinstance(node.source, BinOp)


def test_foreach_without_extract_has_none_extract() -> None:
    node = parse("foreach .[] as $x (0; .)")
    assert isinstance(node, Foreach) and node.extract is None


def test_elif_nests_in_otherwise() -> None:
    node = parse("if . then 1 elif . then 2 end")
    assert isinstance(node, If) and isinstance(node.otherwise, If)
    assert node.otherwise.otherwise is None


def test_def_with_value_and_filter_parameters() -> None:
    node = parse("def f($a; b): a; f(1; 2)")
    assert isinstance(node, FuncDef) and node.params == ("$a", "b")
    assert isinstance(node.rest, Call) and len(node.rest.args) == 2


def test_label_and_break_share_a_name() -> None:
    assert parse("label $if | break $if") == Label("if", Break("if"))


def test_format_string_with_interpolation_records_its_format() -> None:
    node = parse('@base64 "x\\(.)y"')
    assert isinstance(node, Interpolation) and node.format == "base64"


def test_loc_records_its_line() -> None:
    assert parse("$__loc__") == Loc(1)


# --- acceptance: parser-rejects ------------------------------------------------------------------


@pytest.mark.parametrize(
    "program",
    [
        "(", "[1", "{", "}", ".a ..", "1 < 2 < 3", ".a = .b = .c",
        ". as [] | .", ". as {} | .", "f()", "def f: .;", "if . then .",
        "%::wat", "{1+2:3}", ". foo",
        "module (.+1); 0", "module []; 0",
        'include "a" (.+1); 0', 'include "a" []; 0',
        r'include "\ "; 0', r'include "\(a)"; 0',
    ],
)
def test_program_is_rejected_with_compile_error(program: str) -> None:
    with pytest.raises(CompileError):
        parse(program)


def test_valid_import_and_module_directives_parse() -> None:
    assert parse('import "m" as m; .') == Module(
        None, (Import("m", "m", False, False, None),), Identity()
    )
    node = parse('module {"a": 1}; .')
    assert isinstance(node, Module) and node.imports == ()


# --- finer: precedence and associativity ---------------------------------------------------------


def test_comma_is_left_associative() -> None:
    assert parse("1, 2, 3") == Comma(Comma(num("1"), num("2")), num("3"))


def test_pipe_is_right_associative() -> None:
    assert parse("1 | 2 | 3") == Pipe(num("1"), Pipe(num("2"), num("3")))


def test_or_binds_looser_than_and() -> None:
    assert parse("1 or 2 and 3") == Or(num("1"), And(num("2"), num("3")))


def test_comparison_is_non_associative() -> None:
    with pytest.raises(CompileError):
        parse("1 == 2 == 3")


def test_multiplicative_is_left_associative() -> None:
    assert parse("8 / 4 / 2") == BinOp("/", BinOp("/", num("8"), num("4")), num("2"))


def test_negated_term_then_binary_operator() -> None:
    assert parse("-1 * 2") == BinOp("*", Negate(num("1")), num("2"))


def test_double_negation_nests() -> None:
    assert parse("--1") == Negate(Negate(num("1")))


def test_unary_minus_applies_to_a_bracket_suffix_before_multiplication() -> None:
    assert parse("-.[0] * 2") == BinOp("*", Negate(Index(Identity(), num("0"), False)), num("2"))


def test_comparison_operands_are_additive() -> None:
    assert parse("1 + 1 == 2") == BinOp("==", BinOp("+", num("1"), num("1")), num("2"))


# --- finer: terms and suffixes -------------------------------------------------------------------


def test_identity_is_a_term() -> None:
    assert parse(".") == Identity()


def test_field_name_is_the_key() -> None:
    assert parse(".foo") == field(Identity(), "foo")


def test_quoted_field_suffix_is_an_index_with_string_key() -> None:
    assert parse('."a b"') == Index(Identity(), Literal("a b"), False)


def test_quoted_field_suffix_after_a_term() -> None:
    assert parse('.a."b"') == Index(field(Identity(), "a"), Literal("b"), False)


def test_bracket_index_on_identity() -> None:
    assert parse(".[0]") == Index(Identity(), num("0"), False)


def test_dot_bracket_index_after_a_term() -> None:
    assert parse(".a.[0]") == Index(field(Identity(), "a"), num("0"), False)


def test_iterate_on_identity() -> None:
    assert parse(".[]") == Iterate(Identity(), False)


def test_question_mark_after_a_field_makes_the_index_optional() -> None:
    assert parse(".a?") == field(Identity(), "a", optional=True)


def test_question_mark_after_a_slice_makes_the_slice_optional() -> None:
    assert parse(".[1:2]?") == Slice(Identity(), num("1"), num("2"), True)


def test_question_mark_after_a_parenthesised_term_is_try() -> None:
    assert parse("(.a)?") == Try(field(Identity(), "a"), None)


def test_double_question_mark_wraps_optional_index_in_try() -> None:
    assert parse(".a??") == Try(field(Identity(), "a", optional=True), None)


def test_question_mark_after_identity_is_try() -> None:
    assert parse(".?") == Try(Identity(), None)


def test_empty_brackets_after_a_term_iterate() -> None:
    assert parse("[1][]") == Iterate(Array(num("1")), False)


def test_slice_with_omitted_start() -> None:
    assert parse(".[:2]") == Slice(Identity(), None, num("2"), False)


def test_slice_with_both_bounds() -> None:
    assert parse(".[1:2]") == Slice(Identity(), num("1"), num("2"), False)


def test_empty_slice_brackets_are_rejected() -> None:
    with pytest.raises(CompileError):
        parse(".[:]")


def test_recurse_operator_is_a_call_to_recurse() -> None:
    assert parse("..") == Call("recurse", ())


def test_recurse_operator_takes_suffixes() -> None:
    assert parse("..[0]") == Index(Call("recurse", ()), num("0"), False)


def test_bare_identifier_is_a_zero_argument_call() -> None:
    assert parse("length") == Call("length", ())


def test_call_with_arguments_keeps_each_argument_as_a_query() -> None:
    assert parse("f(.a; 1 + 2)") == Call(
        "f", (field(Identity(), "a"), BinOp("+", num("1"), num("2")))
    )


def test_true_false_null_are_literals() -> None:
    assert parse("true") == Literal(True)
    assert parse("false") == Literal(False)
    assert parse("null") == Literal(None)


def test_bool_literal_is_not_a_number() -> None:
    assert parse("true").value is True


def test_number_literal_keeps_its_spelling() -> None:
    node = parse("1.000")
    assert node == Literal(JNum(1.0, "1.000"))
    assert node.value.literal == "1.000"


def test_variable_is_named_without_its_dollar() -> None:
    assert parse("$foo") == Var("foo")


def test_bare_format_is_a_format_node() -> None:
    assert parse("@base64") == Format("base64")


def test_array_construction_and_empty_array() -> None:
    assert parse("[]") == Array(None)
    assert parse("[1, 2]") == Array(Comma(num("1"), num("2")))


def test_parenthesised_query_has_no_node_of_its_own() -> None:
    assert parse("(1 + 2) * 3") == BinOp("*", BinOp("+", num("1"), num("2")), num("3"))


def test_break_needs_a_label_name() -> None:
    with pytest.raises(CompileError):
        parse("break")


def test_label_body_extends_to_the_end_of_the_query() -> None:
    assert parse("label $out | 1, break $out") == Label(
        "out", Comma(num("1"), Break("out"))
    )


def test_try_with_catch_handler() -> None:
    assert parse("try error catch .") == Try(Call("error", ()), Identity())


def test_try_body_is_a_term_so_catch_belongs_to_try() -> None:
    assert parse("try .a catch .b | .c") == Pipe(
        Try(field(Identity(), "a"), field(Identity(), "b")), field(Identity(), "c")
    )


def test_plain_try_has_no_handler() -> None:
    assert parse("try .a") == Try(field(Identity(), "a"), None)


def test_reduce_without_extract_is_reduce_node() -> None:
    assert parse("reduce .[] as $x (0; . + $x)") == Reduce(
        Iterate(Identity(), False),
        (PatternVar("x"),),
        num("0"),
        BinOp("+", Identity(), Var("x")),
    )


def test_foreach_with_extract_keeps_the_extract() -> None:
    node = parse("foreach .[] as $x (0; . + $x; [., $x])")
    assert isinstance(node, Foreach) and isinstance(node.extract, Array)


def test_if_without_else_has_none_otherwise() -> None:
    assert parse("if . then 1 end") == If(Identity(), num("1"), None)


def test_if_with_else() -> None:
    assert parse("if . then 1 else 2 end") == If(Identity(), num("1"), num("2"))


def test_if_condition_and_branches_are_full_queries() -> None:
    node = parse("if .a, .b then 1 | 2 end")
    assert isinstance(node.cond, Comma) and isinstance(node.then, Pipe)


def test_if_without_end_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse("if . then 1")


def test_def_scopes_over_the_rest_of_the_query() -> None:
    assert parse("def f: 1; f | 2") == FuncDef(
        "f", (), num("1"), Pipe(Call("f", ()), num("2"))
    )


def test_def_inside_a_comma_scopes_over_the_remaining_query() -> None:
    node = parse("1, def f: 2; f, 3")
    assert isinstance(node, Comma) and isinstance(node.right, FuncDef)
    assert node.right.rest == Comma(Call("f", ()), num("3"))


def test_program_of_only_definitions_is_an_error() -> None:
    with pytest.raises(CompileError):
        parse("def f: .;")


def test_nested_defs_keep_their_order() -> None:
    node = parse("def f: 1; def g: 2; f")
    assert isinstance(node, FuncDef) and isinstance(node.rest, FuncDef)


def test_as_binds_each_pattern_to_its_source() -> None:
    assert parse(". as [$a, $b] | $a") == Bind(
        Identity(),
        (PatternArray((PatternVar("a"), PatternVar("b"))),),
        Var("a"),
    )


def test_as_with_object_pattern_entries() -> None:
    assert parse(". as {a: $x, $y} | $x") == Bind(
        Identity(),
        (
            PatternObject((
                PatternEntry(Literal("a"), None, PatternVar("x")),
                PatternEntry(Literal("y"), "y", None),
            )),
        ),
        Var("x"),
    )


def test_as_with_nested_pattern_under_a_binding() -> None:
    node = parse(". as {$a: [$b]} | $b")
    assert node.patterns == (
        PatternObject((PatternEntry(Literal("a"), "a", PatternArray((PatternVar("b"),))),)),
    )


def test_as_with_parenthesised_object_key() -> None:
    node = parse('. as {("k"): $v} | $v')
    assert node.patterns == (PatternObject((PatternEntry(Literal("k"), None, PatternVar("v")),)),)


def test_pattern_variable_name_may_be_a_keyword() -> None:
    assert parse(". as $if | $if") == Bind(Identity(), (PatternVar("if"),), Var("if"))


def test_empty_pattern_array_is_an_error() -> None:
    with pytest.raises(CompileError):
        parse(". as [] | .")


def test_pattern_object_entry_without_colon_is_an_error() -> None:
    with pytest.raises(CompileError):
        parse(". as {a} | .")


# --- finer: objects ------------------------------------------------------------------------------


def test_empty_object() -> None:
    assert parse("{}") == Object(())


def test_object_with_trailing_comma_is_accepted() -> None:
    assert parse("{a: 1,}") == Object((ObjectEntry(Literal("a"), num("1")),))


def test_object_value_may_pipe_but_not_comma() -> None:
    with pytest.raises(CompileError):
        parse("{a: 1, 2}")


def test_object_value_pipe_is_a_pipe_node() -> None:
    node = parse("{a: .x | .y}")
    assert node.entries[0].value == Pipe(field(Identity(), "x"), field(Identity(), "y"))


def test_object_variable_shorthand_is_literal_key_with_variable_value() -> None:
    assert parse("{$x}") == Object((ObjectEntry(Literal("x"), Var("x")),))


def test_object_variable_key_with_value() -> None:
    assert parse("{$x: 1}") == Object((ObjectEntry(Var("x"), num("1")),))


def test_object_loc_entry_is_literal_loc_key() -> None:
    assert parse("{$__loc__}") == Object((ObjectEntry(Literal("__loc__"), Loc(1)),))


def test_object_string_key_without_value_indexes_the_input() -> None:
    assert parse('{"a"}') == Object((ObjectEntry(Literal("a"), None),))


def test_object_interpolated_string_key() -> None:
    node = parse('{"a\\(1)": 2}')
    assert isinstance(node.entries[0].key, Interpolation)


def test_object_keyword_key_with_value() -> None:
    assert parse("{reduce: 1}") == Object((ObjectEntry(Literal("reduce"), num("1")),))


def test_object_numeric_key_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse("{1: 2}")


def test_object_expression_key_must_be_parenthesised() -> None:
    assert parse("{(.a): 1}") == Object((ObjectEntry(field(Identity(), "a"), num("1")),))


# --- finer: strings ------------------------------------------------------------------------------


def test_plain_string_is_a_literal() -> None:
    assert parse('"abc"') == Literal("abc")


def test_empty_string_is_an_empty_literal() -> None:
    assert parse('""') == Literal("")


def test_escapes_decode_inside_a_literal_string() -> None:
    assert parse(r'"a\nb"') == Literal("a\nb")


def test_format_without_interpolation_is_a_literal() -> None:
    assert parse('@base64 "x"') == Literal("x")


def test_interpolation_records_text_and_nodes_in_order() -> None:
    node = parse('"a\\(1)b"')
    assert node == Interpolation("text", ("a", num("1"), "b"))


def test_interpolation_with_only_a_node() -> None:
    assert parse('"\\(.)"') == Interpolation("text", (Identity(),))


def test_nested_string_inside_interpolation() -> None:
    assert parse('"a\\("b")"') == Interpolation("text", ("a", Literal("b")))


def test_empty_interpolation_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse('"\\()"')


def test_unterminated_string_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse('"abc')


# --- finer: modules and imports ------------------------------------------------------------------


def test_program_without_directives_is_not_wrapped_in_a_module() -> None:
    assert parse(".") == Identity()


def test_include_has_no_alias_and_records_its_path() -> None:
    assert parse('include "a"; .') == Module(
        None, (Import("a", None, False, True, None),), Identity()
    )


def test_import_as_binding_is_data_import() -> None:
    node = parse('import "data" as $d; $d')
    assert node.imports == (Import("data", "d", True, False, None),)


def test_import_with_constant_metadata_records_the_metadata() -> None:
    node = parse('import "m" as m {search: "./"}; .')
    assert isinstance(node.imports[0].metadata, Object)


def test_module_metadata_records_the_object_node() -> None:
    node = parse('module {"a": 1}; .')
    assert node.metadata == Object((ObjectEntry(Literal("a"), num("1")),))


def test_module_metadata_may_be_an_operator_over_constants() -> None:
    node = parse("module {a: 1 + 2}; .")
    assert isinstance(node.metadata, Object)


def test_module_metadata_that_references_the_input_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse("module {a: .b}; .")


def test_module_metadata_that_is_not_an_object_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse("module 1; .")


def test_import_path_with_interpolation_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse('import "\\(1)" as m; .')


def test_import_path_that_is_not_a_string_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse("import 1 as m; .")


def test_import_after_a_definition_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse('def f: 1; import "m" as m; .')


def test_several_imports_are_kept_in_order() -> None:
    node = parse('import "a" as a; include "b"; .')
    assert [imp.path for imp in node.imports] == ["a", "b"]


def test_module_directive_before_imports() -> None:
    node = parse('module {}; import "a" as a; .')
    assert node.metadata == Object(()) and len(node.imports) == 1


def test_parse_does_not_read_the_filesystem_for_imports() -> None:
    # The path names a file that does not exist; parsing must still succeed.
    assert isinstance(parse('import "no/such/file" as m; .'), Module)


# --- finer: errors -------------------------------------------------------------------------------


@pytest.mark.parametrize("program", ["", " ", "|", ".a |", ", 1", "1 ,", "as $x | 1"])
def test_incomplete_program_is_rejected(program: str) -> None:
    with pytest.raises(CompileError):
        parse(program)


def test_stray_token_after_complete_query_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse("1 2")


def test_lexical_error_surfaces_as_compile_error() -> None:
    with pytest.raises(CompileError):
        parse("`")


def test_missing_closing_paren_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse("(1 + 2")


def test_call_with_empty_parentheses_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse("f()")


def test_if_with_missing_then_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse("if . 1 end")


def test_bare_dollar_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse("$")


def test_private_double_dollar_form_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse("$$$$x")


def test_dot_followed_by_identifier_with_space_is_rejected() -> None:
    with pytest.raises(CompileError):
        parse(". foo")


def test_parse_is_repeatable() -> None:
    program = ".a | .b, 1 + 2"
    assert parse(program) == parse(program)
