"""Command-line contract for LANG-001, driven through the real ``./jq`` executable.

Each test runs the executable as a subprocess, reads back its exit status and parses its standard
output as JSON, so the oracle is the status code and the parsed values, never a text match.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
JQ = ROOT / "jq"


def run(args: list[str], data: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(JQ), *args],
        input=data.encode("utf-8"),
        capture_output=True,
        timeout=30,
    )


def parsed_lines(result: subprocess.CompletedProcess) -> list:
    return [json.loads(line) for line in result.stdout.decode("utf-8").splitlines()]


# --------------------------------------------------------------------------------------------
# Acceptance: literal corpus
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, data, expected",
    [
        ("true", "null", [True]),
        ("false", "null", [False]),
        ("null", "1", [None]),
        ("1", "null", [1]),
        ("-1", "null", [-1]),
        (".", "[1]", [[1]]),
        ("{}", "null", [{}]),
        ("[]", "null", [[]]),
    ],
)
def test_literal_program_outputs_expected_values(program, data, expected):
    result = run(["-c", program], data)
    assert result.returncode == 0
    assert parsed_lines(result) == expected


# --------------------------------------------------------------------------------------------
# Acceptance: input stream, empty input, literal survival, special numbers, comments
# --------------------------------------------------------------------------------------------


def test_program_runs_once_per_whitespace_separated_input():
    result = run(["-c", "."], '1 2\n[3]\t{"a":4}')
    assert result.returncode == 0
    assert parsed_lines(result) == [1, 2, [3], {"a": 4}]


def test_empty_input_yields_no_output_and_succeeds():
    result = run(["-c", "."], "")
    assert result.returncode == 0
    assert result.stdout == b""


def test_large_integer_input_survives_unchanged():
    big = "13911860366432393"
    result = run(["-c", "."], big)
    assert result.returncode == 0
    assert result.stdout.strip() == big.encode()


def test_large_integer_literal_in_program_survives_unchanged():
    big = "13911860366432393"
    result = run(["-c", big], "null")
    assert result.returncode == 0
    assert result.stdout.strip() == big.encode()


def test_special_numbers_are_accepted_on_input():
    result = run(["-c", "."], "[nan,Infinity,-Infinity]")
    assert result.returncode == 0
    values = json.loads(result.stdout)
    assert values[0] is None
    assert values[1] > 1e308
    assert values[2] < -1e308


@pytest.mark.parametrize("word", ["NaN", "-nan", "-NaN"])
def test_nan_forms_are_accepted_on_input(word):
    result = run(["-c", "."], f"[{word}]")
    assert result.returncode == 0
    assert json.loads(result.stdout) == [None]


def test_comment_continued_by_backslash_newline_hides_the_next_line():
    result = run(["-c", ". # note \\\n}"], "7")
    assert result.returncode == 0
    assert json.loads(result.stdout) == 7


# --------------------------------------------------------------------------------------------
# Acceptance: exit statuses and usage
# --------------------------------------------------------------------------------------------


def test_malformed_input_exits_five_after_earlier_outputs():
    result = run(["-c", "."], '1 2 {"a":')
    assert result.returncode == 5
    assert parsed_lines(result) == [1, 2]


@pytest.mark.parametrize("args", [[], ["-c"], ["-z", "."], ["-c", ".", "."]])
def test_bad_command_line_is_a_one_line_usage_error(args):
    result = run(args, "null")
    assert result.returncode == 2
    assert result.stdout == b""
    assert len(result.stderr.decode("utf-8").strip().splitlines()) == 1


def test_program_that_does_not_compile_exits_three_with_no_output():
    result = run(["-c", "("], "null")
    assert result.returncode == 3
    assert result.stdout == b""


def test_program_that_does_not_compile_is_rejected_before_input_is_read():
    result = run(["-c", "}"], "not json at all")
    assert result.returncode == 3
    assert result.stdout == b""


def test_valid_but_unevaluated_program_exits_three_not_a_crash():
    result = run(["-c", 'include "a"; .'], "null")
    assert result.returncode == 3
    assert result.stdout == b""


def test_leading_dash_program_is_a_program_not_an_option():
    result = run(["-c", "-1"], "null")
    assert result.returncode == 0
    assert parsed_lines(result) == [-1]


def test_dash_word_that_is_not_an_option_reaches_the_compiler():
    # Exit 5 (negating null at run time) rather than 2 (usage) shows '-.b' was taken as a program.
    result = run(["-c", "-.b"], "null")
    assert result.returncode == 5


def test_identity_is_still_byte_for_byte_stable():
    result = run(["-c", "."], '{"b":[1,true,null],"a":{"c":"x"}}')
    assert result.stdout == b'{"b":[1,true,null],"a":{"c":"x"}}\n'


# --------------------------------------------------------------------------------------------
# Acceptance: parser grammar
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program",
    [
        '.a.b[0]?, .a."b", .a.["b"], .a.[0], ..',
        "def f(a; $b): a + $b; f(1; 2)",
        r". as [$a, {b: $c}] ?// $d | $a",
        r"reduce .[] as $x (0; . + $x)",
        r"foreach .[] as $x (0; . + $x; .)",
        r"if . then 1 elif . then 2 else 3 end",
        r"try error catch ., .a?",
        r"label $out | break $out",
        r'@base64 "x\(.)y", @uri',
        '{a, "b": 1, (.c): 2, $d, if: 3, e: .f | .g}',
        r".[1:2], .[:1], .[1:]",
        r".a |= . + 1 | .b //= 2 | .c = -.d % 3",
        r"$__loc__, .a // empty, 1 == 2 or 3 < 4 and true",
        r'module {}; import "a" as b; include "c"; .',
    ],
)
def test_parser_accepts_each_major_syntactic_form(program):
    from jqlang import syntax
    from jqlang.parser import parse

    tree = parse(program)
    assert isinstance(tree, syntax.Program)
    assert tree is not None


def test_repository_executable_is_present_and_executable():
    assert JQ.is_file()
    assert os.access(JQ, os.X_OK)


def test_negated_fraction_literal_is_computed():
    assert parsed_lines(run(["-c", "-1.5"], "null")) == [-1.5]
