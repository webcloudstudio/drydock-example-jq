---
drydock_blueprint_id: 31fa0536-a994-4e7a-8369-eeabeab2bcbc
drydock_core_id: 31fa0536-a994-4e7a-8369-eeabeab2bcbc
---
# FEATURE: Harness Readiness

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | The staged conformance assets parse, agree with each other and are complete. |
| Depends On  | ARCHITECTURE.md |
| Provides    | conformance-harness |
| Phase       | 1 |

## Purpose

Prove that the scoring assets staged under `sources/` are usable before any interpreter code depends on them. The assets are `run_conformance.py`, `jq.test`, `exclusions.txt` and `full_test.sh`. They are staged byte-for-byte and are read-only.

The check runs in process. It puts `sources` on the import path, imports `run_conformance`, and calls `parse_corpus`, `parse_exclusions` and `apply_exclusions`. The corpus holds 550 cases, of which 13 are excluded. `apply_exclusions` raises on a stale entry, so a corpus and exclusion list that have drifted apart fail here. The harness is not launched.

This story claims nothing about the interpreter.

## Rule for Later Stories

A behavioral criterion follows the COMPASS behavioral template:

- it runs `sources/run_conformance.py` with only the `--select` and `--json` options;
- it supplies `JQ` by extending the inherited environment;
- it asserts a non-zero case count, zero `fail`, zero `error` and exit status `0`.

It passes no other harness option and declares no probe. Only the terminal story runs `sh sources/full_test.sh`.

## Programmatic Acceptance

=== AC harness-assets-consistent ===
Intent: The corpus parses into the expected number of cases and every declared exclusion matches a case.

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
import run_conformance as harness

EXPECTED_CASES = 550
EXPECTED_EXCLUSIONS = 13

assert harness.CORPUS.samefile(Path("sources") / "jq.test")
assert harness.EXCLUSIONS.samefile(Path("sources") / "exclusions.txt")
cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
assert len(cases) == EXPECTED_CASES, len(cases)
assert len(excluded) == EXPECTED_EXCLUSIONS, len(excluded)
=== END AC harness-assets-consistent ===

## User Acceptance

- None.

## Guardrails

- Do not modify, rewrite, trim, regenerate or substitute any file under `sources/`; importing the harness must not write bytecode there.
- Report a harness defect instead of repairing it in place.
- Do not launch the harness in this story.
