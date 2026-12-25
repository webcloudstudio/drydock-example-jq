# FEATURE: Command-Line Errors

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Compile and runtime failure reporting with the graded exit statuses and the shared jq error type. |
| Depends On  | FEATURE-GeneratorCore.md |
| Provides    | jq-error |
| Phase       | 1 |

## Purpose

Make the difference between a program that does not compile and a program that raises at run time observable through the exit status. Define the one jq error type and message formatter that all later stories use.

## Exit statuses

| Status | Condition |
|---|---|
| `0` | The program compiled and ran to completion over all inputs. |
| `3` | The program did not compile. |
| `5` | The program compiled and raised an uncaught error at run time, or stdin held malformed JSON. |

The usage status for a wrong invocation is defined in FEATURE-CliRun.md. `halt_error`, delivered by a later story, may set another status.

## Failure behavior

- Diagnostics go to stderr only. Their text is never compared.
- Values already written stay on stdout, in order.
- The first uncaught runtime error stops processing of all remaining input values.
- Malformed stdin JSON writes a diagnostic and exits `5`. Values produced from earlier well-formed inputs remain.
- A compile failure writes nothing to stdout and reads no input value for evaluation.
- No Python traceback reaches the user. An internal failure, including recursion exhaustion or memory exhaustion, exits `3` during compilation and `5` during execution.

## jq error type

- One exception type represents a jq runtime error. It carries any jq value: string, number, boolean, null, array or object.
- Compile errors are a distinct type from runtime errors.
- An error raised while folding a constant expression is a runtime error, not a compile error.
- An uncaught error whose value is not a string is reported with its compact JSON dump.

## Message formatter

A shared formatter builds the messages that programs can catch and that the corpus therefore compares.

- A quoted value is its compact JSON dump.
- A dump of at most 29 UTF-8 bytes appears whole.
- A longer dump is shortened so that the result is at most 29 UTF-8 bytes. It keeps a prefix cut on a character boundary, then `...`, then the closing `"`, `]` or `}` for a string, array or object. Other types end at `...`.

| Situation | Message form |
|---|---|
| Unsupported index | `Cannot index <type> with <key type> (<key dump>)`, for example `Cannot index number with string ("a")` |
| Unsupported iteration | `Cannot iterate over <type> (<dump>)` |

`<type>` is one of `null`, `boolean`, `number`, `string`, `array` or `object`. The accesses in FEATURE-GeneratorCore.md raise with these forms. Later stories that catch errors verify the message text through the corpus.

## Programmatic Acceptance

=== AC cli-errors-corpus ===
Intent: The corpus programs that are a lone brace are rejected at compile time.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^[{}]$"

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": os.path.abspath("jq")},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC cli-errors-corpus ===

=== AC cli-errors-exit-statuses ===
Intent: Runtime errors exit 5 and keep earlier output, stop later inputs, and compile errors exit 3 with empty stdout.

import json
import subprocess


def run(program, text):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=text,
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    values = [json.loads(line) for line in result.stdout.splitlines()]
    return result.returncode, values, result.stderr


code, values, diagnostic = run(".a", json.dumps(5))
assert code == 5
assert values == []
assert diagnostic

rows = [{"a": 1}, 2, {"a": 3}]
code, values, diagnostic = run(".[] | .a", json.dumps(rows))
assert code == 5
assert values == [rows[0]["a"]]

stream = "\n".join(json.dumps(row) for row in rows)
code, values, diagnostic = run(".a", stream)
assert code == 5
assert values == [rows[0]["a"]]

code, values, diagnostic = run(".[]", json.dumps(None))
assert code == 5
assert values == []

first = {"a": 1}
code, values, diagnostic = run(".", json.dumps(first) + "\n{oops\n")
assert code == 5
assert values == [first]
assert diagnostic

code, values, diagnostic = run("{", json.dumps(first))
assert code == 3
assert values == []
assert diagnostic
=== END AC cli-errors-exit-statuses ===

## User Acceptance

- None.

## Guardrails

- Keep compile failures distinct from runtime failures using exit statuses 3 and 5.
- Preserve partial output when a program raises.
- Write diagnostics to stderr only.
- Do not modify any file under `sources/`.
