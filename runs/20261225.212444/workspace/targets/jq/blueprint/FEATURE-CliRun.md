# FEATURE: CLI Run

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Run identity and literal programs over a stream of JSON values on stdin. |

## Purpose

Deliver the command-line filter interface, the JSON reader and writer, and the value model that
all later stories use. See `ARCHITECTURE.md`.

## Invocation

`./jq -c <program>` is the only accepted form. The second argument is the program text verbatim,
even when it begins with `-`. Any other invocation writes a usage line to stderr, writes nothing
to stdout and exits `2`.

This story evaluates `.`, the literals `true`, `false`, `null`, numbers and strings, `[]` and
`{}`. Any other program is rejected with exit `3` until the story that implements it.

## Sequence

1. Compile the program.
2. Read stdin as UTF-8 and skip a leading byte order mark.
3. Parse each JSON value in order. Values may be separated by any whitespace, and structural
   characters need no separator.
4. Run the program once for each value.
5. Write each output as one compact JSON value per line and flush, so output written before a
   failure remains.
6. Exit `0`.

Empty or whitespace-only stdin produces no output and exit `0`.

## JSON Reader

The reader is written in `jqi/jsonio.py`; `json` alone is not sufficient.

- It accepts `NaN`, `-NaN`, `Infinity` and `-Infinity`.
- It preserves object key order. A repeated key keeps the last value.
- It keeps the literal text of every number in a `JNumber`.
- It yields values one at a time, so values before a malformed one are still processed.
- It raises an error for malformed text. The exit status for that error is specified by the CLI
  error story.

## JSON Writer

`jqi.jsonio.dumps(value) -> str` returns compact JSON with no spaces.

- Non-ASCII characters are written as themselves in UTF-8. Control characters are escaped, using
  `\b`, `\t`, `\n`, `\f`, `\r` where they apply and `\u00XX` otherwise. U+007F is written as
  `\u007f`.
- A number with a literal is written with its original value. The literal text is used, adjusted
  only as far as JSON syntax requires (for example `.5` becomes `0.5`).
- A computed number uses shortest round-trip digits. It switches to exponent form only when the
  decimal point position is `-4` or lower, or exceeds the digit count plus `15`. The exponent has
  a sign and at least two digits. An integral value has no `.0`.
- NaN is written as `null`. Positive and negative infinity are written as plus and minus
  `1.7976931348623157e+308`. These rules apply to values with a literal too.
- The writer handles deeply nested values.

## Programmatic Acceptance

=== AC clirun-slice ===
Intent: The literal and identity corpus cases pass, including the byte order mark input.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(true|false|null|1|\{\}|\[\]|\.)$"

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
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC clirun-slice ===

=== AC clirun-stream ===
Intent: Each stdin value is run in order and written compactly on its own line, keeping key order and unmodified number literals.

import subprocess

lines = [
    "1",
    "true",
    "null",
    '"abc"',
    "[]",
    "{}",
    '{"b":1,"a":[2,{"c":null}]}',
    "12345678909876543212345",
    "0.12345678901234567890123456789",
    "1.000",
]
payload = " \n\t ".join(lines)
result = subprocess.run(["./jq", "-c", "."], input=payload, capture_output=True, text=True)
print(result.stdout)
print(result.stderr)
assert result.returncode == 0, result.returncode
assert result.stdout.splitlines() == lines
=== END AC clirun-stream ===

=== AC clirun-literals ===
Intent: A literal program produces its value once per input, and empty input produces nothing.

import json
import subprocess

value = "hello"
for program_value in (value, 7, True, None, [], {}):
    program = json.dumps(program_value)
    result = subprocess.run(
        ["./jq", "-c", program], input="null null null", capture_output=True, text=True
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    outputs = [json.loads(line) for line in result.stdout.splitlines()]
    assert outputs == [program_value] * 3, outputs

for payload in ("", "  \n\t\n"):
    result = subprocess.run(["./jq", "-c", "1"], input=payload, capture_output=True, text=True)
    assert result.returncode == 0, result.returncode
    assert result.stdout == ""
=== END AC clirun-literals ===

=== AC clirun-usage ===
Intent: Any invocation other than -c with one program reports usage on stderr and exits 2.

import subprocess

for args in ([], ["-c"], ["."], ["-n", "."], ["-c", ".", "extra"]):
    result = subprocess.run(["./jq", *args], input="null", capture_output=True, text=True)
    print(args, result.returncode, result.stderr)
    assert result.returncode == 2, result.returncode
    assert result.stdout == ""
    assert result.stderr != ""
=== END AC clirun-usage ===

=== AC clirun-special ===
Intent: NaN input is written as null and infinite input as the largest finite double.

import json
import subprocess
import sys

result = subprocess.run(
    ["./jq", "-c", "."], input="NaN -NaN Infinity -Infinity", capture_output=True, text=True
)
print(result.stdout)
print(result.stderr)
assert result.returncode == 0, result.returncode
outputs = [json.loads(line) for line in result.stdout.splitlines()]
largest = sys.float_info.max
assert outputs == [None, None, largest, -largest], outputs
=== END AC clirun-special ===

=== AC clirun-numfmt ===
Intent: Computed numbers use shortest digits and switch to exponent form only outside the stated range; each pair sits on one side of a threshold.

import sys

sys.path.insert(0, ".")
from jqi.jsonio import dumps

table = [
    (100.0, "100"),
    (1.5, "1.5"),
    (0.0001, "0.0001"),
    (0.00001, "1e-05"),
    (1e15, "1000000000000000"),
    (1e16, "1e+16"),
    (1e17, "1e+17"),
    (1.05e-19, "1.05e-19"),
    (12345678901234567890.0, "12345678901234567000"),
]
for number, text in table:
    observed = dumps(number)
    print(number, observed)
    assert observed == text, (number, observed)
=== END AC clirun-numfmt ===

## User Acceptance

- None.

## Guardrails

- `-c` is the only option. Do not add other command-line options.
- Diagnostics go to stderr only.
- Do not use a system `jq` or a third-party jq implementation.
