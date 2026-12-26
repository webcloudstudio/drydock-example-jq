"""LANG-002: syntactically invalid programs are rejected with exit 3 before any input is evaluated.

Driven through the real ``./jq`` executable. Each rejection is read back as its exit status and
its empty standard output. Stdin is malformed JSON, so a rejection that happened only after the
input was read would exit 5 instead.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from jqlang.errors import CompileError
from jqlang.evaluator import compile_program

APP_ROOT = Path(__file__).resolve().parents[1]
JQ = str(APP_ROOT / "jq")
MALFORMED_STDIN = b"{"


def run_jq(program: str):
    return subprocess.run(
        [JQ, "-c", program], input=MALFORMED_STDIN, capture_output=True, timeout=30
    )


SYNTAX_ERRORS = [
    "",
    "def f: 1;",
    "(",
    ")",
    "[1",
    "]",
    "(1]",
    "{a:1",
    '"abc',
    r'"a\(1',
    "~",
    "@",
    "if . then 1",
    "try . catch",
    "break",
    "break foo",
    ".[",
    ". a",
    "..a",
    "1 == 2 == 3",
    ".a = .b = .c",
    "{.a:1}",
    "{(.a)}",
    ". as [] | .",
    ". as {} | .",
    "{",
    "}",
    "%::wat",
]


@pytest.mark.parametrize("program", SYNTAX_ERRORS)
def test_syntax_error_exits_three_with_no_output(program):
    result = run_jq(program)
    assert result.returncode == 3
    assert result.stdout == b""


@pytest.mark.parametrize("program", SYNTAX_ERRORS)
def test_syntax_error_is_a_compile_error_in_process(program):
    with pytest.raises(CompileError):
        compile_program(program)


@pytest.mark.parametrize(
    "program",
    [
        "module (.+1); 0",
        "module []; 0",
        'include "a" (.+1); 0',
        'include "a" []; 0',
        'include "\\ "; 0',
        'include "\\(a)"; 0',
    ],
)
def test_module_grammar_errors_exit_three(program):
    result = run_jq(program)
    assert result.returncode == 3
    assert result.stdout == b""

