"""Static checks (jqi.checks.check): scope, constants, module metadata and import directives.

Each test parses program text, runs check, and reads the outcome back: a return of None means the
program was accepted, and CompileError is the declared failure signal. No test compares message
wording. The declared acceptance assertions of FEATURE-StaticChecks.md are mirrored first.
"""

import builtins
import io

import pytest

from jqi.checks import check
from jqi.lexer import CompileError
from jqi.parser import parse


def rejected(source, functions=frozenset(), variables=frozenset()):
    """True when check raises CompileError for the program; False when it accepts it."""
    try:
        check(parse(source), functions=functions, variables=variables)
    except CompileError:
        return True
    return False


def accepted(source, functions=frozenset(), variables=frozenset()):
    return not rejected(source, functions=functions, variables=variables)


# ----- declared acceptance behaviour (mirrors the Programmatic Acceptance in FEATURE-StaticChecks.md)


CORPUS_REJECTIONS = [
    r'"u\vw"', "{(0):1}", "{1+2:3}", "{non_const:., (0):1}", ". as $foo | break $foo",
    ". as [] | null", ". as {} | null", ". as $foo | [$foo, $bar]", ". as {(true):$foo} | $foo",
    "module (.+1); 0", "module []; 0", 'include "a" (.+1); 0', 'include "a" []; 0',
    r'include "\ "; 0', r'include "\(a)"; 0', "%::wat", "{", "}",
]


@pytest.mark.parametrize("source", CORPUS_REJECTIONS)
def test_checks_corpus_compile_failures_are_rejected(source):
    assert rejected(source)


SCOPING_REJECTIONS = [
    "f", "length", "def f(a): a; f", "def f: g; def g: 1; f", "def f(a): 1; a", "$x",
    "(1 as $x | $x) | $x", "(label $a | .) | break $a", "1 as $x | break $x",
    "def f($a): 1; $a", "reduce . as $x ($x; .)", "def a: 1;",
]


@pytest.mark.parametrize("source", SCOPING_REJECTIONS)
def test_checks_undefined_or_out_of_scope_names_are_rejected(source):
    assert rejected(source)


ACCEPTED = [
    "def f: f; .", "def f(g; $v): g, v, $v; f(1; 2)", ". as [$a] ?// $b | $a, $b",
    "label $x | def g: break $x; g", "1 as $y | def h: $y; h", "1/0", "{(1/0): 1}",
    '{("a" + "b"): 1}', "module {a: 1}; .", "reduce .[] as $x (0; . + $x)",
    "foreach .[] as $x (0; . + $x; [$x, .])",
]


@pytest.mark.parametrize("source", ACCEPTED)
def test_checks_recursion_parameters_closures_and_runtime_errors_are_accepted(source):
    assert accepted(source)


def test_checks_supplied_builtins_and_globals_are_accepted():
    assert accepted("$ENV, length, has(1)", functions={("length", 0), ("has", 1)}, variables={"ENV"})


def test_checks_import_directives_are_rejected_without_opening_any_file(monkeypatch):
    opened = []

    def refuse(*args, **kwargs):
        opened.append(args)
        raise OSError("file access during static check")

    monkeypatch.setattr(builtins, "open", refuse)
    monkeypatch.setattr(io, "open", refuse)
    for source in ['import "a" as foo; .', 'include "c"; .', 'import "data" as $d; .']:
        assert rejected(source)
    assert opened == []


# ----- scope ----------------------------------------------------------------------------------


def test_scope_builtin_is_visible_by_name_and_arity():
    assert accepted("length", functions={("length", 0)})


def test_scope_builtin_with_a_different_arity_is_not_visible():
    assert rejected("length(1)", functions={("length", 0)})


def test_scope_function_is_visible_in_its_rest_with_matching_arity():
    assert accepted("def f(a): a; f(1)")


def test_scope_function_is_not_visible_before_its_definition():
    assert rejected("def f: g; def g: 1; f")


def test_scope_earlier_definition_is_visible_to_a_later_one():
    assert accepted("def f: 1; def g: f; g")


def test_scope_parameter_is_a_zero_arity_function_in_the_body():
    assert accepted("def f(g): g; f(1)")


def test_scope_parameter_is_not_callable_with_arguments():
    assert rejected("def f(g): g(1); f(1)")


def test_scope_value_parameter_is_also_a_variable_in_the_body():
    assert accepted("def f($v): $v, v; f(1)")


def test_scope_value_parameter_is_not_a_variable_outside_its_body():
    assert rejected("def f($v): 1; $v")


def test_scope_function_body_sees_variables_of_its_definition_site():
    assert accepted("1 as $y | def h: $y; h")


def test_scope_function_body_does_not_see_variables_bound_after_its_definition():
    assert rejected("def h: $y; 1 as $y | h")


def test_scope_as_body_sees_pattern_variables_but_source_does_not():
    assert rejected("$a as $a | $a")
    assert accepted("1 as $a | $a")


def test_scope_as_body_sees_every_alternative_of_a_destructuring_pattern():
    assert accepted(". as [$a] ?// {b: $b} | [$a, $b]")


def test_scope_reduce_update_sees_pattern_variables():
    assert accepted("reduce .[] as $x (0; . + $x)")


def test_scope_reduce_init_does_not_see_pattern_variables():
    assert rejected("reduce .[] as $x ($x; . + $x)")


def test_scope_foreach_update_and_extract_see_pattern_variables():
    assert accepted("foreach .[] as $x (0; . + $x; $x)")


def test_scope_foreach_init_does_not_see_pattern_variables():
    assert rejected("foreach .[] as $x ($x; . + 1)")


def test_scope_foreach_source_does_not_see_its_pattern_variables():
    assert rejected("foreach $x as $x (0; .)")


def test_scope_destructuring_key_expression_uses_the_outer_scope():
    assert rejected(". as {a: $a, ($a): $b} | $b")


def test_scope_destructuring_key_expression_sees_an_outer_variable():
    assert accepted('"k" as $k | . as {($k): $v} | $v')


def test_scope_object_pattern_entries_bind_their_variables():
    assert accepted(". as {a: $x, $y} | [$x, $y]")


def test_scope_label_is_visible_in_its_body_and_break_names_it():
    assert accepted("label $out | 1, break $out")


def test_scope_label_is_not_visible_outside_its_body():
    assert rejected("(label $out | 1) | break $out")


def test_scope_label_namespace_is_separate_from_variables():
    assert rejected("1 as $out | label $x | break $out")


def test_scope_function_body_sees_the_label_in_scope_where_it_is_defined():
    assert accepted("label $x | def g: break $x; g")


def test_scope_function_defined_outside_a_label_cannot_break_it():
    assert rejected("def g: break $x; label $x | g")


def test_scope_call_arguments_are_checked_in_the_caller_scope():
    assert rejected("def f(g): g; f($undefined)")


def test_scope_program_with_only_definitions_is_rejected():
    assert rejected("def a: 1; def b: 2;")


# ----- constant folding and object keys -------------------------------------------------------


@pytest.mark.parametrize("source", ["{(1+2): 3}", "{(1 == 1): 3}", "{(2*3): 3}", "{(5 - 1): 0}"])
def test_constant_key_that_folds_to_a_number_or_boolean_is_rejected(source):
    assert rejected(source)


def test_constant_key_that_folds_to_a_string_is_accepted():
    assert accepted('{("a" + "b"): 1}')


def test_constant_key_is_rejected_in_a_destructuring_pattern():
    assert rejected(". as {(1+2): $v} | $v")


def test_non_constant_key_is_accepted_in_construction():
    assert accepted('{(1+"a"): 1}')


def test_non_constant_key_is_accepted_in_a_pattern():
    assert accepted('"k" as $k | . as {($k): $v} | $v')


def test_string_concatenation_with_non_string_operand_does_not_fold():
    assert accepted('{("a" + 1): 1}')


def test_number_modulo_folds_to_a_number_and_rejects_as_a_key():
    assert rejected("{(7 % 2): 1}")


def test_modulo_with_a_divisor_that_truncates_to_zero_does_not_fold():
    assert accepted("{(1 % 0.5): 1}")


@pytest.mark.parametrize("source", ["1/0", "1 % 0", "1 / 0.5 / 0", "{(1 / 0): 1}", "{(1 % 0): 1}"])
def test_division_or_remainder_by_zero_is_never_a_compile_error(source):
    assert accepted(source)


def test_neg_is_not_constant_so_a_negated_key_is_accepted():
    assert accepted("{(-1): 1}")


# ----- module metadata ------------------------------------------------------------------------


@pytest.mark.parametrize("source", [
    "module {a: 1 + 2}; .",
    'module {a: "x" + "y", b: [], c: 1 == 1}; .',
    "module {a: {b: []}}; .",
])
def test_module_metadata_of_constant_object_is_accepted(source):
    assert accepted(source)


@pytest.mark.parametrize("source", [
    "module {a: 1/0}; .",
    "module {a: .x}; .",
    "module {(.x): 1}; .",
    "module {(1/0): 1}; .",
])
def test_module_metadata_object_with_a_non_constant_part_is_rejected(source):
    assert rejected(source)


@pytest.mark.parametrize("source", ["module 1; .", 'module "a" + "b"; .', "module []; .", "module -1; ."])
def test_module_metadata_that_is_not_a_constant_object_is_rejected(source):
    assert rejected(source)


def test_module_metadata_with_a_constant_non_string_key_is_rejected():
    assert rejected("module {(1+1): 2}; .")


# ----- import directives and program shape ----------------------------------------------------


def test_import_path_that_is_not_a_constant_string_is_rejected():
    assert rejected('include "\\(.x)"; .')


def test_import_metadata_that_is_not_an_object_is_rejected():
    assert rejected('include "a" 1; .')


def test_import_with_constant_object_metadata_is_still_rejected():
    assert rejected('include "a" {search: "./"}; .')


def test_import_directive_is_rejected_even_when_syntactically_valid():
    assert rejected('include "c"; .')
    assert rejected('import "data" as $d; $d')


def test_program_with_no_main_expression_is_rejected():
    assert rejected("def f: 1;")


def test_module_directive_alone_still_needs_a_main_expression():
    assert rejected("module {a: 1};")
