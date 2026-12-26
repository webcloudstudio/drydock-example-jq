"""Evaluation of the literal forms delivered by LANG-001, and rejection of forms not yet evaluated."""

from __future__ import annotations

import pytest

from jqlang.errors import CompileError
from jqlang.evaluator import compile_program
from jqlang.values import dumps


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


@pytest.mark.parametrize(
    "program, value, expected",
    [
        ("true", None, [True]),
        ("false", None, [False]),
        ("null", 1, [None]),
        ("1", None, [1]),
        ("-1", None, [-1]),
        (".", [1], [[1]]),
        ("{}", None, [{}]),
        ("[]", None, [[]]),
    ],
)
def test_literal_outputs(program, value, expected):
    assert outputs(program, value) == expected


def test_each_empty_container_is_a_fresh_value():
    first, second = outputs("[]"), outputs("[]")
    first[0].append(1)
    assert second == [[]]


@pytest.mark.parametrize(
    "program, printed",
    [
        ("13911860366432393", "13911860366432393"),
        ("1.50", "1.50"),
        ("1e2", "1e2"),
        ("-1", "-1"),
        ("-0.5", "-0.5"),
    ],
)
def test_number_literal_prints_as_written_and_negation_is_computed(program, printed):
    (output,) = outputs(program)
    assert dumps(output) == printed


def test_negated_literal_is_a_computed_number():
    (output,) = outputs("-1")
    assert output == -1
    assert not hasattr(output, "literal")


def test_identity_passes_the_input_through_unchanged():
    (output,) = outputs(".", 13911860366432393)
    assert output == 13911860366432393


def test_empty_program_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("")


@pytest.mark.parametrize(
    "program",
    [
        'include "a"; .',
        "$x",
        'import "a" as x; .',
    ],
)
def test_unevaluated_forms_are_rejected_at_compile_time(program):
    with pytest.raises(CompileError) as excinfo:
        compile_program(program)
    assert excinfo.value.message
