# COMPASS: jq

## Compass

Build a standalone interpreter for the jq language as described in `sources/jq-manual.txt`. The
product is an executable file named `jq` at the application root. It reads JSON from standard
input, evaluates a jq filter as an ordered generator, and writes each value the filter produces to
standard output as one compact JSON value per line.

Correctness is measured by the upstream jq conformance corpus `sources/jq.test`, taken verbatim
from jq 1.8.2, minus the cases named in `sources/exclusions.txt`. The goal is every case passing,
none failed and none errored.

## Constraints

- Implement in Python using only the standard library.
- Provide an executable named `jq` at the application root, invoked as `./jq -c '<program>'`.
- `-c` is the only option exercised. No other command-line option is required.
- Run without network access, package installation, or external runtime dependencies.
- Exit `0` when the program compiled and ran to completion, `3` when it did not compile, and `5`
  when it compiled and raised at run time. The harness grades on this distinction.
- Diagnostics go to standard error and are never compared.

## Guardrails

- Do not shell out to a system `jq` executable.
- Do not use a third-party jq implementation or binding.
- Do not modify, rewrite, trim, regenerate, or substitute any file under `sources/`. Those assets
  are restored before grading and an edit is reported as tampering.
- Preserve generator ordering, multiplicity, backtracking, and partial-output runtime behavior.
- Keep compile failures distinct from runtime failures using exit codes 3 and 5.

## Verification Protocol

Drydock stages the supplied files before implementation. Treat them as read-only inputs.
Do not create a story, Blueprint, dependency or acceptance criterion for staging, importing
the harness, parsing the corpus, counting cases or checking the exclusions. These operations
succeed without an interpreter. The first story must deliver executable interpreter behavior
that a selected case exercises. Include any required scaffolding in that story.

| Phase | Command | Required evidence |
|---|---|---|
| Plan verification | Drydock adds `--list` to the selected runner command | The selector reaches at least one runnable case |
| Each nonterminal story | `JQ="$PWD/jq" python3 sources/run_conformance.py --select '<regex>' --json` | At least one pass, zero failures, zero errors and exit 0 |
| Final story only | `sh sources/full_test.sh` | Exit 0 for the complete suite |

### Plan verification

Each scoped criterion declares the three metadata lines shown below immediately after its
single-line Intent. Use exactly `Probe: --list` and `Probe Count: summary`. Drydock supplies
the runner and selector from the Python body and reads the listing summary before Build.
Inspect the matching programs while planning. Replace empty, excluded-only or out-of-scope
selections. Never assert a fixed corpus size or exclusion count.

Listing runs no interpreter code. Never put `--list` in the Python body, use its exit status
as evidence of behavior, or substitute an enumeration, help or dry-run command for execution.

### Scoped behavioral criterion

Copy the complete block for each selected slice. Give it a unique matching pair of IDs,
describe the behavior in Intent and replace SELECT with a literal regular expression
matching the story's programs. Keep the metadata, inherited environment, diagnostic output
and assertions. The executable is the application root's `./jq`.

```text
=== AC identity-corpus ===
Intent: The interpreter evaluates the selected identity programs against the supplied corpus.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\.$"

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": f"{os.getcwd()}/jq"},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
assert tally["pass"] > 0, tally
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC identity-corpus ===
```

A skipped case provides no evidence of execution. Exit 2 indicates a harness fault.
Report faults in the supplied files and leave the originals unchanged.

### Terminal story

Make the final story depend transitively on every other story. It alone carries the Sea
Trial and runs `sh sources/full_test.sh` from the application root. Print captured stdout
and stderr and assert only that the exit status is zero. The script sets JQ itself.
No intermediate story runs the full corpus or repeats earlier stories solely for regression.

## The corpus

`sources/jq.test` documents its own format in its header. Cases are separated by blank lines;
blank lines and `#` lines are ignored. A case is a program line, an input line, and then the
expected output values, one per line. A case preceded by `%%FAIL` is a program that must be
rejected at compile time; the following lines are upstream jq's diagnostic, which the harness
records but never compares. Reproducing jq's exact error text is reverse-engineering a C
implementation rather than conforming to a specification, so a `%%FAIL` case passes on exit `3`
alone.

Values are compared structurally, not textually. `1` and `1.0` are the same jq value, and so are
two objects whose keys print in a different order. Output formatting is therefore not under test,
but the number and order of values is.

`sources/exclusions.txt` names the corpus cases this kit cannot run, with the reason. They are the
module-loader cases, whose `import` and `include` resolve against a search path of fixture files a
flat source import cannot carry. They are reported as `skipped` and are not part of the score.

The module *grammar* cases are not excluded and must pass. `module (.+1); 0`, `module []; 0`,
`include "a" (.+1); 0`, `include "a" []; 0`, `include "\ "; 0`, `include "\(a)"; 0`, and `%::wat`
are all `%%FAIL` cases: the front end parses the module syntax far enough to reject them, without
ever touching the filesystem.

<!-- drydock:build-write-guardrail:start -->
## Build Write Guardrail

- Authorized build directory: `/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/jq`
- Authorized Target directory: `/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/workspace/targets/jq`
- Build agents have permission to create, modify, and remove files required by the active build block inside these authorized directories.
- No path outside these authorized directories may be modified.
- Protected Drydock artifacts:
  - `/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/workspace/targets/jq/blueprint/`
  - `/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/workspace/targets/jq/MANIFEST.md`
  - `/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/workspace/targets/jq/COMPASS.md`
  - `/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/workspace/targets/jq/QuarterDeck/`
  - `/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/workspace/targets/jq/evidence/`
<!-- drydock:build-write-guardrail:end -->
