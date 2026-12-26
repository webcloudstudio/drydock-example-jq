import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _run(cwd, *args):
    return subprocess.run(
        [str(ROOT / "jq"), *args],
        cwd=cwd,
        input="{}",
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_launcher_is_executable():
    assert os.access(ROOT / "jq", os.X_OK)


def test_launcher_delegates_to_placeholder_cli_and_returns_its_status(tmp_path):
    result = _run(tmp_path, "-c", ".")
    assert result.returncode == 2


def test_launcher_works_from_any_current_directory(tmp_path):
    assert _run(tmp_path).returncode == _run(ROOT).returncode == 2


def test_launcher_runs_under_python3_without_venv_requirement(tmp_path):
    # Without a .venv the launcher must still start and reach the CLI.
    result = subprocess.run(
        [sys.executable, str(ROOT / "jq")],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 2
