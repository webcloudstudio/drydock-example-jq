"""FUNC-004: undefined names and non-string constant keys are compile errors.

Compile errors are read back as ``CompileError`` from :func:`compile_program`, and as exit status 3
with no stdout from the ``./jq`` executable, which runs before any input is read.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from jqlang.errors import CompileError, JqError
from jqlang.evaluator import compile_program

JQ = str(Path(__file__).resolve().parents[1] / "jq")


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


UNRESOLVED = [
    "if false then nosuchfn else 1 end",
    "def f: $nope; 1",
    "def f(a): a; f",
    "def f: g; def g: 1; f",
    "def f: break $out; label $out | f",
    "label $x | $x",
    "1, $later, (2 as $later | 3)",
    "reduce .[] as $x ($x; .)",
    "foreach .[] as $x (0; $y; .)",
    "$undefined_global",
    "unknown_builtin(1; 2)",
]

NON_STRING_KEYS = [
    "{(1 + 1): 2}",
    "{([]): 1}",
    "{(0): 1}",
    "{(true): 1}",
    "{(null): 1}",
    ". as {(null): $a} | $a",
    ". as {(true): $a} | $a",
]


@pytest.mark.parametrize("program", UNRESOLVED)
def test_unresolved_name_is_a_compile_error_even_in_unreached_code(program):
    with pytest.raises(CompileError):
        compile_program(program)


@pytest.mark.parametrize("program", NON_STRING_KEYS)
def test_constant_non_string_object_key_is_a_compile_error(program):
    with pytest.raises(CompileError):
        compile_program(program)


def test_unresolved_name_exits_three_with_no_stdout_before_reading_input():
    result = subprocess.run(
        [JQ, "-c", "if false then nosuchfn else 1 end"],
        input="{",
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 3
    assert result.stdout == ""


def test_non_string_constant_key_exits_three_through_the_executable():
    result = subprocess.run(
        [JQ, "-c", "{(0): 1}"],
        input="null",
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 3
    assert result.stdout == ""


def test_non_constant_key_that_yields_a_non_string_is_a_runtime_error():
    with pytest.raises(JqError):
        outputs("{(.): 1}", 0)


def test_string_constant_keys_compile_including_folded_concatenation():
    assert outputs('{("a" + "b"): 1}') == [{"ab": 1}]


def test_dollar_env_and_dollar_loc_are_resolvable_names():
    assert outputs("if false then $ENV else 1 end") == [1]
    assert outputs("$__loc__ | .line") == [1]


def test_dollar_jq_build_configuration_is_predefined_as_empty_string():
    assert outputs("$JQ_BUILD_CONFIGURATION") == [""]


def test_function_sees_itself_and_earlier_definitions_only():
    assert outputs("def f: if . < 3 then . + 1 | f else . end; f", 0) == [3]


def test_labels_and_variables_are_separate_namespaces():
    with pytest.raises(CompileError):
        compile_program("label $x | $x")

