# FEATURE: Conformance Asset Staging

| Field | Value |
|-------|-------|
| Version | 20261028 V1 |
| Description | Stages the supplied conformance and language reference assets unchanged. |
| Depends On | ARCHITECTURE.md |
| Provides | staged conformance assets |
| Consumes | Python application foundation |

## Purpose and workflow

Stage `jq-manual.txt`, `jq.test`, `parser.y`, `lexer.l`, `builtin.jq`,
`run_conformance.py`, `full_test.sh`, and `exclusions.txt` unchanged under the application
root's `sources/` directory. These are read-only reference and scoring inputs. The imported
instructions are planning context and are not staged as an implementation asset.

The staging gate imports the supplied runner as a module, parses the pinned corpus, and applies
the exclusions. It does not launch the runner or claim interpreter behavior. An unmatched exclusion
raises an error; the pinned corpus contains 550 cases and the exclusion application identifies
13 cases.

## Programmatic Acceptance

=== AC staging-consistency ===
Intent: The pinned corpus parses completely and every declared exclusion matches the corpus.

import sys

sys.path.insert(0, "sources")
import run_conformance as harness

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
assert len(cases) == 550, len(cases)
assert len(excluded) == 13, len(excluded)
=== END AC staging-consistency ===

## User Acceptance

- None.

## Guardrails

- Do not modify, rewrite, trim, regenerate, or substitute any file under `sources/`.
- Do not launch the conformance runner or the scoring script for this staging gate.
