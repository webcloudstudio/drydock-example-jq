"""Foundation checks: project declaration, package import, launcher environment, staged assets."""

import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parent.parent
EXPECTED_CASES = 550
EXPECTED_EXCLUSIONS = 13


def _load_harness():
    """Import the staged harness in process without writing bytecode into sources/."""
    sys.dont_write_bytecode = True
    sources = str(APP / "sources")
    if sources not in sys.path:
        sys.path.insert(0, sources)
    import run_conformance

    return run_conformance


def test_project_declares_no_runtime_dependency():
    project = tomllib.loads((APP / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project.get("dependencies", []) == []
    assert project["requires-python"] == ">=3.11"


def test_jqi_imports_from_application_root():
    import jqi

    assert Path(jqi.__file__).resolve().parent == APP / "jqi"


def test_staged_corpus_parses_to_expected_case_count():
    harness = _load_harness()
    cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
    assert len(cases) == EXPECTED_CASES


def test_every_exclusion_matches_a_corpus_case():
    harness = _load_harness()
    cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
    excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
    assert len(excluded) == EXPECTED_EXCLUSIONS


def test_environment_check_reports_missing_module():
    sys.path.insert(0, str(APP))
    try:
        from check_environment import check_environment
    finally:
        sys.path.remove(str(APP))
    problems = check_environment(required_modules=("no_such_module_for_jq_tests",))
    assert len(problems) == 1
    assert "no_such_module_for_jq_tests" in problems[0]


def test_environment_check_passes_for_present_stdlib_module():
    sys.path.insert(0, str(APP))
    try:
        from check_environment import check_environment
    finally:
        sys.path.remove(str(APP))
    assert check_environment(required_modules=("json",)) == []


@pytest.fixture
def launcher_tree(tmp_path):
    """A copy of the launcher and package, without a .venv, under a temp root."""
    root = tmp_path / "app"
    root.mkdir()
    shutil.copy2(APP / "jq", root / "jq")
    shutil.copy2(APP / "check_environment.py", root / "check_environment.py")
    shutil.copytree(APP / "jqi", root / "jqi", ignore=shutil.ignore_patterns("__pycache__"))
    return root


def test_launcher_exits_2_when_venv_missing(launcher_tree):
    result = subprocess.run(
        [str(launcher_tree / "jq"), "-c", "."],
        input="{}",
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin"},
    )
    assert result.returncode == 2


def test_launcher_runs_the_venv_interpreter(launcher_tree):
    # A stand-in .venv interpreter whose exit status proves the launcher selected it.
    fake_bin = launcher_tree / ".venv" / "bin"
    fake_bin.mkdir(parents=True)
    fake_py = fake_bin / "python"
    fake_py.write_text("#!/bin/sh\nexit 7\n", encoding="utf-8")
    fake_py.chmod(0o755)
    result = subprocess.run(
        [str(launcher_tree / "jq"), "-c", "."],
        input="{}",
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin"},
    )
    assert result.returncode == 7


def test_launcher_with_real_venv_runs_the_program(launcher_tree):
    venv = launcher_tree / ".venv"
    subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True, capture_output=True)
    result = subprocess.run(
        [str(launcher_tree / "jq"), "-c", "."],
        input="{}",
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin"},
    )
    assert result.returncode == 0
    assert json.loads(result.stdout) == {}
