# Evidence: Block 2 · Foundational (block-2)

- block type: block
- date: 2026-12-25
- resulting state: closed/failed
- story points (combined assembled cost): 9995
- execution id: 20261226.013548.868Z-05a029e9

## Stories built
- Prove the staged conformance assets are present, parseable, and mutually consistent. (conformance-staging) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-ConformanceStaging.md (SP 715)
- context: ARCHITECTURE_compact.md (SP 777)
- stack: common_compact.md (SP 1653)

## Pre-build acceptance observation
- GREEN (prepassed): 989aa4de-640d-5348-a063-c4783e9b18f2 (FEATURE-ConformanceStaging.md)
  intent: The harness imports, the corpus parses into the expected cases, and every exclusion still matches a case.
  return code: 0

## Post-build programmatic acceptance
- UNVERIFIED: 989aa4de-640d-5348-a063-c4783e9b18f2 (FEATURE-ConformanceStaging.md)
  intent: The harness imports, the corpus parses into the expected cases, and every exclusion still matches a case.
  provisioning: not required
  error: excluded check: PREBUILD_PASSES empty-tree

## Failure
- summary: Refit governing set incomplete: every required criterion and governed gate must pass
- detail:
    No usable publication proof: every criterion passed without proving behavior and no independent governed gate passed. Excluded criteria: conformance-assets (989aa4de-640d-5348-a063-c4783e9b18f2): PREBUILD_PASSES

## Build summary
I'll check the staged assets and run the in-process staging criterion from COMPASS.md. No files should need changing.RESULT: SUCCESS

The staged conformance assets are present, parse, and agree with the exclusion list. The in-process `conformance-assets` criterion from the FEATURE spec passed (exit 0) against the build directory.

Observed:
- `cases 550 excluded 13`
- `AC conformance-assets: PASS`

I ran the criterion from a copy in `/tmp` with `-B` so nothing was written under `sources/`. The harness was not launched, and no `--list` or other flag was used. `git status` was clean before and after, so no files changed. The spec adds no product code, so I wrote no new tests.

FILES CHANGED:
- (none)

SUMMARY:
All four read-only assets (`run_conformance.py`, `jq.test`, `exclusions.txt`, `full_test.sh`) are present under `sources/`. Importing `run_conformance` in process, parsing the corpus, and applying the exclusions succeeded with the expected counts. Nothing was edited, copied, or regenerated.

BLOCKERS:
- None
