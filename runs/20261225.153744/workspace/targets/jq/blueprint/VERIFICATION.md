---
drydock_blueprint_id: e96a8c5e-3c49-4291-b9fc-623ade083c0c
drydock_core_id: e96a8c5e-3c49-4291-b9fc-623ade083c0c
---
# FEATURE: Release Verification

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Terminal verification of the whole conformance corpus and the delivery README. |
| Depends On  | FEATURE-JsonValues.md, FEATURE-Lexer.md, FEATURE-Parser.md, FEATURE-StaticChecks.md, FEATURE-EvalCore.md, FEATURE-CommandInterface.md, FEATURE-Construction.md, FEATURE-Operators.md, FEATURE-Bindings.md, FEATURE-Functions.md, FEATURE-Conditionals.md, FEATURE-Reductions.md, FEATURE-GeneratorControl.md, FEATURE-Paths.md, FEATURE-Assignment.md, FEATURE-CollectionBuiltins.md, FEATURE-Ordering.md, FEATURE-ArraySearch.md, FEATURE-Strings.md, FEATURE-Formats.md, FEATURE-Conversion.md, FEATURE-Math.md, FEATURE-Dates.md, FEATURE-Regex.md, FEATURE-Streaming.md, FEATURE-SqlAndDiscovery.md, FEATURE-RuntimeIO.md, FEATURE-DepthLimits.md |
| Provides    | Verified release of ./jq |
| Phase       | 1 |

## Purpose

Prove that all delivered capabilities work together through the supplied scoring script, and document the interface.

## Trigger

The last build step, after every other story is complete.

## Behavior

- Run `sh sources/full_test.sh` from the application root. It must exit `0`.
- Fix any remaining cross-feature failure in the owning `jqi` module.
- Do not edit, filter or replace anything under `sources/`.
- Write a concise `README.md` at the application root covering:
  - how to create the `.venv` environment that `./jq` requires;
  - the `./jq -c '<program>'` interface, with JSON on stdin and one compact JSON value per line on stdout;
  - the exit codes: `0` success, `3` compile failure, `5` runtime or input failure, `2` unsupported invocation or missing environment, and the status chosen by `halt_error(code)`;
  - the scoring command `sh sources/full_test.sh`.

## Programmatic Acceptance

=== AC full-conformance ===
Intent: The completed interpreter passes the whole supplied conformance corpus apart from the declared exclusions.
Suite: full
Requires: executable=sh; scope=test
Requires: executable=python3; scope=test

import subprocess
import sys

result = subprocess.run(["sh", "sources/full_test.sh"], capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
=== END AC full-conformance ===

## User Acceptance

- None.

## Guardrails

- `sources/full_test.sh`, `sources/run_conformance.py`, `sources/jq.test` and `sources/exclusions.txt` stay byte-for-byte unmodified.
- Do not shell out to a system `jq` and do not use a third-party jq implementation or binding.
- Use only the Python standard library at run time; no network access and no package download.
