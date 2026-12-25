# FEATURE: Conformance Verification

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Prove that the whole interpreter passes the supplied conformance suite and document its use. |
| Depends On  | FEATURE-LanguageIntegration.md, FEATURE-LibraryIntegration.md |
| Provides    | — |
| Phase       | 3 |

## Purpose

This is the terminal story. It proves that the capability delivered by every earlier story is present together, using the supplied scoring entry point, and it delivers the project `README.md`. It adds no language capability.

## Trigger

Every other story is complete.

## Sequence

1. Run `sh sources/full_test.sh` from the application root.
2. Repair any remaining failed or errored case in the interpreter, never in `sources/`, and add a regression test to the project test suite.
3. Run the scoring script again until it exits `0`.
4. Write a concise `README.md` at the application root.

## README Content

The `README.md` covers:

- **Invocation:** `./jq -c '<program>'`, run from the application root, with JSON values on stdin. The program runs once for each input value, in order.
- **Output:** each produced value is written to stdout as one compact JSON value per line. Diagnostics go to stderr.
- **Exit codes:**

| Exit | Meaning |
|---|---|
| `0` | The program compiled and ran to completion. |
| `2` | The invocation was not `-c <program>`; a usage line is written to stderr. |
| `3` | The program did not compile. |
| `5` | The program compiled and raised at run time, or stdin held malformed JSON. |

- **Program-controlled exit:** `halt_error(n)` exits with the status the program gives.
- **Requirements:** Python 3.11 or newer, standard library only. `./jq` uses `.venv` when present and otherwise the system `python3`.
- **Limits:** only `-c` is supported, and `import` and `include` do not load modules.
- **Scoring:** `sh sources/full_test.sh`.

## Reads

- `sources/full_test.sh`, `sources/run_conformance.py`, `sources/jq.test` and `sources/exclusions.txt`, read only.

## Writes

- `README.md`.
- Repairs in the interpreter package and regression tests in the project test suite.

## Acceptance

`sh sources/full_test.sh` exits `0`. That exit status is the whole verdict.

## Programmatic Acceptance

=== AC conformance-full-suite ===
Intent: The completed interpreter passes the whole supplied conformance suite through the scoring script.
Suite: full
Requires: executable=sh; scope=test
Requires: executable=python3; scope=test

import subprocess
import sys

result = subprocess.run(
    ["sh", "sources/full_test.sh"],
    capture_output=True,
    text=True,
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
=== END AC conformance-full-suite ===

## User Acceptance

- None.

## Guardrails

- Do not modify, rewrite, trim, regenerate or substitute any file under `sources/`. Those assets are restored before grading and an edit is reported as tampering.
- Do not add flags, filters, skips or exit-status redirection to the scoring script.
- Do not assert on the summary text or on case totals.
- Do not shell out to a system `jq` executable or use a third-party jq implementation or binding.
- Do not special-case corpus program text or inputs in the interpreter.
- Run without network access, package installation or external runtime dependencies.
