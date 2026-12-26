"""Check the authored example against a private copy of the pinned runner and corpus."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

from drydock.acceptance import parse_programmatic_acceptance_text, selection_probe_reason


def test_compass_separates_listing_from_product_proof(tmp_path):
    kit = Path(__file__).resolve().parents[1]
    shutil.copytree(kit / "sources", tmp_path / "sources")
    compass = (kit / "inputs/COMPASS.md").read_text()
    example = compass.split("```text\n", 1)[1].split("```", 1)[0]
    (check,) = parse_programmatic_acceptance_text(example, source="FEATURE-Identity.md")
    assert check.probe == "--list" and check.probe_count == "summary"
    assert "--list" not in check.code
    assert selection_probe_reason(check, blueprint_dir=tmp_path) is None

    def execute(code):
        return subprocess.run(
            [sys.executable, "-c", code], cwd=tmp_path, capture_output=True, text=True, timeout=15
        )

    assert execute(check.code).returncode != 0
    # A private identity-only stand-in lets the selected programs execute for real.
    app = tmp_path / "jq"
    app.write_text(
        "#!/usr/bin/env python3\nimport json, sys\nprint(json.dumps(json.loads(sys.stdin.buffer.read())))\n"
    )
    app.chmod(0o755)
    result = execute(check.code)
    assert result.returncode == 0, result.stdout + result.stderr

    for selector in ("^no-such-case-in-the-corpus$", '^include "c";'):
        variant = example.replace(r'SELECT = r"^\.$"', f"SELECT = {selector!r}")
        (other,) = parse_programmatic_acceptance_text(variant, source="FEATURE-Identity.md")
        if "no-such" in selector:
            assert selection_probe_reason(other, blueprint_dir=tmp_path)[0] == "empty-selection"
        result = execute(other.code)
        assert result.returncode != 0 and "AssertionError" in result.stderr
        if "include" in selector:
            assert json.loads(result.stdout)["summary"]["skip"] > 0
