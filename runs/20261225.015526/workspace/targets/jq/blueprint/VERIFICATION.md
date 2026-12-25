---
drydock_blueprint_id: 9fe59dad-9972-4172-a1a9-799efe7c812b
drydock_core_id: 9fe59dad-9972-4172-a1a9-799efe7c812b
---
# FEATURE: Verification

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | The terminal release gate runs the supplied scoring script over the whole conformance corpus. |
| Depends On  | FEATURE-Documentation.md |
| Provides    | — |
| Phase       | 1 |

## Purpose

Prove that the capabilities delivered by all preceding stories are present together. This is the last story in the build order. It adds no capability and is the only story that runs the whole corpus.

## Status

Planned.

## Trigger

All preceding stories are complete.

## Sequence

1. From the application root, run `sh sources/full_test.sh`.
2. The script checks for an executable `./jq`, sets `JQ` itself and runs the supplied harness.
3. Exit status `0` means every case that ran passed, with only the declared exclusions skipped.
4. On exit `1`, read the reported cases and repair the product. Exit `2` is a harness fault, such as a missing corpus or a stale exclusion, and is never a verdict about the interpreter.

## Routes

- None.

## Reads

- `sources/full_test.sh`
- `sources/run_conformance.py`
- `sources/jq.test`
- `sources/exclusions.txt`

## Writes

- None.

## Programmatic Acceptance

=== AC verification-full-conformance ===
Intent: The completed interpreter passes the whole conformance corpus through the supplied scoring script.
Suite: full
Requires: executable=sh; scope=test
Requires: executable=python3; scope=test

import subprocess
import sys

result = subprocess.run(["sh", "sources/full_test.sh"], capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
=== END AC verification-full-conformance ===

## User Acceptance

- None.

## Guardrails

- Repair failures in the product, never in any file under `sources/`.
- Do not add flags, filters or skips to the scoring script, and do not redirect its exit status.
- Do not shell out to a system `jq` or use a third-party jq implementation or binding.
- No network access or package installation.
