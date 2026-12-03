# FEATURE: Terminal Conformance Verification

| Field | Value |
|-------|-------|
| Version | 20261028 V1 |
| Description | Verify the completed interpreter with the supplied scoring script. |
| Depends On | FEATURE-ScopedConformance.md, FEATURE-Documentation.md |
| Consumes | scoped conformance integration, jq usage documentation |

## Purpose and behavior

After all implementation and staging work has completed, execute the supplied scoring entry point from the application root. Its exit status is the full-suite verdict. This story adds no interpreter capability.

## Programmatic Acceptance

=== AC complete-conformance ===
Intent: The supplied scoring script accepts the completed interpreter against the full corpus.
Suite: full
Requires: executable=sh; scope=test
Requires: executable=python3; scope=test

import subprocess
import sys

result = subprocess.run(
    ["sh", "sources/full_test.sh"], capture_output=True, text=True
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
=== END AC complete-conformance ===

## User Acceptance

- None.

## Guardrails

- Run the scoring script unchanged and do not modify any file under `sources/`.
- This is the only story that invokes the full scoring script.
