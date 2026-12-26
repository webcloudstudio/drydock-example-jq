---
drydock_blueprint_id: 37c881d2-568f-4cde-a1e2-ea0d0a2264c6
drydock_core_id: 37c881d2-568f-4cde-a1e2-ea0d0a2264c6
---
# FEATURE: Release Verification

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | The whole conformance corpus passes through the supplied scoring script, and the interface is documented. |
| Phase       | 3 |

## Purpose

This is the terminal story. It proves that the capability delivered by every earlier story is present together, and it delivers the project `README.md`.

## Trigger

All other stories are complete, and `sh sources/full_test.sh` is run from the application root.

## Sequence

1. The script confirms that an executable `./jq` exists at the application root.
2. The script sets `JQ` and runs the conformance harness over the whole corpus, skipping only the declared exclusions.
3. Any remaining failed or errored case is fixed in the owning module under `jqlib`, and the script is run again.
4. `README.md` is written at the application root.

## README Contents

`README.md` is concise and covers:

- A one-line description and an `## Intent` section.
- Invocation as `./jq -c '<program>'`, with JSON on standard input and one compact JSON value per line on standard output.
- `-c` as the only supported option.
- Diagnostics on standard error.
- The exit codes:

| Exit | Meaning |
|---|---|
| `0` | The program compiled and ran to completion |
| `3` | The program did not compile |
| `5` | The program compiled and raised at run time |

- The scoring command `sh sources/full_test.sh`.

## Reads

- `sources/full_test.sh`, `sources/run_conformance.py`, `sources/jq.test` and `sources/exclusions.txt`, all read only.

## Writes

- `README.md`.
- Corrections to modules under `jqlib` when a corpus case still fails.

## Programmatic Acceptance

=== AC release-full-corpus ===
Intent: The completed interpreter passes the whole conformance corpus through the supplied scoring script.
Suite: full
Requires: executable=sh; scope=test
Requires: executable=python3; scope=test

import subprocess
import sys

result = subprocess.run(["sh", "sources/full_test.sh"], capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
=== END AC release-full-corpus ===

## User Acceptance

- None.

## Guardrails

- Do not modify, rewrite, trim, regenerate or substitute any file under `sources/`. A harness defect is reported, not repaired in place.
- Do not add flags, filters, skips or exit-code redirection to the scoring script.
- Fix failing cases in the owning module under `jqlib`, without special-casing corpus program text.
- Do not shell out to a system `jq`, and do not use a third-party jq implementation or binding.
- Use only the Python standard library at run time, with no network access or package installation.
- Do not assert on the harness summary text or on case counts.
