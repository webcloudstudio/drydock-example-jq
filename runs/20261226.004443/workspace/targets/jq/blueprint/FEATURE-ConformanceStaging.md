---
drydock_blueprint_id: 7278e59b-a233-485d-ae9a-cdbce8df6d1a
drydock_core_id: 7278e59b-a233-485d-ae9a-cdbce8df6d1a
---
# FEATURE: Conformance Staging

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | The staged conformance assets are present, parseable and mutually consistent. |

## Purpose

The build is scored by the supplied harness over the supplied corpus. This feature proves that the staged assets load together before any interpreter behavior depends on them. It adds no product code.

## Assets

| Path | Role |
|---|---|
| `sources/run_conformance.py` | Scoring instrument |
| `sources/jq.test` | Conformance corpus |
| `sources/exclusions.txt` | Declared skips |
| `sources/full_test.sh` | Scoring entry point, run only by release verification |

All four are read-only.

## Sequence

1. Import `run_conformance` from `sources/` in process.
2. Parse the corpus with `parse_corpus`.
3. Parse the exclusions with `parse_exclusions` and apply them with `apply_exclusions`, which raises on a stale entry.

## Programmatic Acceptance

=== AC conformance-assets ===
Intent: The harness imports, the corpus parses into the expected cases, and every exclusion still matches a case.

import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
import run_conformance as harness

EXPECTED_CASES = 550
EXPECTED_EXCLUSIONS = 13

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
assert len(cases) == EXPECTED_CASES, len(cases)
assert len(excluded) == EXPECTED_EXCLUSIONS, len(excluded)
=== END AC conformance-assets ===

## User Acceptance

- None.

## Guardrails

- Do not edit, copy over, trim or regenerate any file under `sources/`.
- A harness defect is reported, never repaired in place.
