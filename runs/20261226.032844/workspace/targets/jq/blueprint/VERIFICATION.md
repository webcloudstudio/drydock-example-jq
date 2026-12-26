---
drydock_blueprint_id: 48bd7e2b-11ce-4b2f-bc58-bdedbcc7f884
drydock_core_id: 48bd7e2b-11ce-4b2f-bc58-bdedbcc7f884
---
# FEATURE: Verification

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Terminal release verification of full corpus conformance with the supplied scoring script, plus the project README. |

## Purpose

This is the terminal story, and it runs after every other story. It proves that the finished `./jq` passes the whole supplied corpus, apart from the declared exclusions, and it documents the interface in `README.md`. It accepts Sea Trial `st-001`.

## Trigger

Run `sh sources/full_test.sh` from the application root. The script requires an executable `./jq`, sets `JQ` to it and runs `sources/run_conformance.py` over the whole of `sources/jq.test`.

## Sequence

1. Write `README.md` at the application root.
2. Run `sh sources/full_test.sh` from the application root.
3. For each failed or errored case, fix the defect in the product: the `jq` entry point or the `jqlang/` package.
4. Run the script again until it exits `0` with zero failures and zero errors. The skipped cases are exactly those named in `sources/exclusions.txt`.

## README Content

`README.md` is concise and covers:

- **Invocation:** `./jq -c '<program>'`, with JSON on stdin. `-c` is the only supported option.
- **Input:** zero or more whitespace-separated JSON values. The program runs once for each value, and empty stdin produces no output.
- **Output:** each value the program produces is written to stdout as one compact JSON value per line. Diagnostics go to stderr.
- **Requirements:** Python 3.11 or newer and the standard library only. No installation or network access is needed.
- **Exit statuses:**

| Exit | Meaning |
|---|---|
| `0` | The program compiled and ran to completion, or stopped with `halt`. |
| `2` | Usage error: the program argument is missing or an option is unsupported. |
| `3` | The program did not compile because of a syntax or static error. |
| `5` | The program raised at run time, stdin held malformed JSON, or an internal resource limit was reached. |
| requested code | `halt_error(n)` exits with `n`. `halt_error` without an argument exits `5`. |

- **Scoring command:** `sh sources/full_test.sh`.

## Acceptance

The exit status of `sh sources/full_test.sh` is the sole acceptance verdict. Exit `1` means at least one case failed or errored, or `./jq` is missing or not executable. Exit `2` from the conformance runner means a fault in the supplied files or the invocation. Report such a fault and leave the files unchanged.

## Programmatic Acceptance

=== AC full-conformance ===
Intent: The completed interpreter passes the whole supplied conformance corpus through the supplied scoring script.
Suite: full
Requires: executable=sh; scope=test

import subprocess
import sys

result = subprocess.run(
    ["sh", "sources/full_test.sh"],
    capture_output=True,
    text=True,
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
=== END AC full-conformance ===

## User Acceptance

- `README.md` is concise, and a new reader can use it to run a filter, interpret the exit status and run the scoring command.

## Guardrails

- Do not modify, rewrite, trim, regenerate or substitute any file under `sources/`.
- Do not filter, skip or reinterpret the scoring run, and do not add exclusions.
- Do not special-case corpus programs or inputs in the product. Fix the underlying language behavior.
- Do not shell out to a system `jq` executable, and do not use a third-party jq implementation or binding.
- Use only the Python standard library, with no network access or package installation.
- Preserve generator ordering, multiplicity, backtracking and partial output before a runtime error.
- Keep compile failures (exit `3`) distinct from runtime failures (exit `5`).
