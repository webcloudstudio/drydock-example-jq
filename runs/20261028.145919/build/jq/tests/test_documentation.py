import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_readme_documents_command_contract() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for required in ("./jq -c '<program>'", "standard input", "standard output", "`0`", "`3`", "`5`", "sh sources/full_test.sh"):
        assert required in readme


def test_documented_command_round_trips_json() -> None:
    value = {"items": [1, 2]}
    result = subprocess.run(
        [str(ROOT / "jq"), "-c", "."],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert json.loads(result.stdout) == value


def test_command_distinguishes_compile_and_runtime_errors() -> None:
    compile_result = subprocess.run(
        [str(ROOT / "jq"), "-c", "("], capture_output=True, text=True, check=False
    )
    runtime_result = subprocess.run(
        [str(ROOT / "jq"), "-c", "error"], input="1\n", capture_output=True, text=True, check=False
    )
    assert compile_result.returncode == 3
    assert runtime_result.returncode == 5
