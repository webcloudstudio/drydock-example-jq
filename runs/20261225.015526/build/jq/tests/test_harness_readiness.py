"""HARN-001: the staged conformance assets parse, agree with each other and are complete.

The harness is imported in process and its parsers are called directly. It is never launched, so
no test in this module runs the corpus.
"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources"

# Do not write bytecode into sources/, which is read only.
sys.dont_write_bytecode = True
if str(SOURCES) not in sys.path:
    sys.path.insert(0, str(SOURCES))

import run_conformance as harness  # noqa: E402

EXPECTED_CASES = 550
EXPECTED_EXCLUSIONS = 13

MODULE_GRAMMAR_FAILURES = [
    "module (.+1); 0",
    "module []; 0",
    'include "a" (.+1); 0',
    'include "a" []; 0',
    'include "\\ "; 0',
    'include "\\(a)"; 0',
    "%::wat",
]


@pytest.fixture(scope="module")
def cases() -> list[harness.Case]:
    return harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def exclusions() -> list[str]:
    return harness.parse_exclusions(harness.EXCLUSIONS)


def test_harness_is_the_staged_copy_under_sources() -> None:
    assert Path(harness.__file__).resolve() == (SOURCES / "run_conformance.py").resolve()


def test_corpus_file_is_the_staged_jq_test() -> None:
    assert harness.CORPUS.samefile(SOURCES / "jq.test")


def test_exclusion_file_is_the_staged_exclusions_txt() -> None:
    assert harness.EXCLUSIONS.samefile(SOURCES / "exclusions.txt")


def test_corpus_parses_to_expected_case_count(cases: list[harness.Case]) -> None:
    assert len(cases) == EXPECTED_CASES


def test_exclusions_parse_to_expected_count(exclusions: list[str]) -> None:
    assert len(exclusions) == EXPECTED_EXCLUSIONS


def test_every_exclusion_matches_a_case(cases: list[harness.Case], exclusions: list[str]) -> None:
    excluded = harness.apply_exclusions(cases, exclusions)
    assert len(excluded) == EXPECTED_EXCLUSIONS


def test_excluded_lines_are_real_case_lines(cases: list[harness.Case], exclusions: list[str]) -> None:
    excluded = harness.apply_exclusions(cases, exclusions)
    case_lines = {case.line for case in cases}
    assert excluded <= case_lines


def test_exclusions_contain_no_module_grammar_case(exclusions: list[str]) -> None:
    # Module grammar cases are part of the score and must not be excluded.
    for program in MODULE_GRAMMAR_FAILURES:
        assert program not in exclusions


@pytest.mark.parametrize("program", MODULE_GRAMMAR_FAILURES)
def test_module_grammar_cases_are_compile_failures(cases: list[harness.Case], program: str) -> None:
    matches = [case for case in cases if case.program == program]
    assert matches, f"corpus has no case for {program!r}"
    assert all(case.expect_failure for case in matches)


def test_corpus_contains_compile_failure_and_ordinary_cases(cases: list[harness.Case]) -> None:
    failures = [case for case in cases if case.expect_failure]
    ordinary = [case for case in cases if not case.expect_failure]
    assert failures
    assert ordinary
    assert len(failures) + len(ordinary) == EXPECTED_CASES


def test_stale_exclusion_is_rejected(cases: list[harness.Case]) -> None:
    with pytest.raises(harness.HarnessError):
        harness.apply_exclusions(cases, ["this program is not in the corpus at all"])


def test_stale_exclusion_among_valid_ones_is_rejected(
    cases: list[harness.Case], exclusions: list[str]
) -> None:
    with pytest.raises(harness.HarnessError):
        harness.apply_exclusions(cases, [*exclusions, "no such program 🚫"])


def test_empty_exclusion_list_excludes_nothing(cases: list[harness.Case]) -> None:
    assert harness.apply_exclusions(cases, []) == set()


def test_parse_corpus_of_empty_text_yields_no_cases() -> None:
    assert harness.parse_corpus("") == []


def test_parse_corpus_reads_a_program_input_and_expected_values() -> None:
    parsed = harness.parse_corpus(".a\n{\"a\":1}\n1\n")
    assert len(parsed) == 1
    assert parsed[0].program == ".a"
    assert parsed[0].stdin == '{"a":1}'
    assert parsed[0].expected == ["1"]
    assert parsed[0].expect_failure is False
