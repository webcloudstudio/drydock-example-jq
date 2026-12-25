---
drydock_blueprint_id: 63fc7544-ae26-404d-91d5-86353627d173
drydock_core_id: 63fc7544-ae26-404d-91d5-86353627d173
---
# FEATURE: Documentation

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | A concise README.md documents the command-line interface, its exit statuses, its limits and the scoring command. |
| Depends On  | FEATURE-CrossConstructConformance.md, FEATURE-StaticChecks.md, FEATURE-RegexRewrite.md, FEATURE-Streaming.md |
| Provides    | README.md |
| Phase       | 1 |

## Purpose

Deliver `README.md` at the application root as the reference entry point for anyone running the interpreter. It describes the behavior the finished product has and adds no capability.

## Status

Planned.

## Trigger

A reader opens `README.md` to learn how to run `jq`, what its exit status means and how to score it.

## Sequence

1. Write `README.md` after the capability stories are complete.
2. Check each statement in it against the built `./jq`.

## Required content

`README.md` is concise and covers each of the following.

### Invocation and streams

- The invocation is `./jq -c '<program>'`, with JSON on standard input.
- Each value the program produces is written to standard output as one compact JSON value per line.
- Standard input may hold several JSON values. The program runs once for each, in order.
- Diagnostics go to standard error.
- One line states that `-c` is the only supported option. That line contains both `-c` and the word `only`.
- At least one worked example shows a command and its output, for instance:

```sh
printf '%s' '{"a":[1,2]}' | ./jq -c '.a[]'
```

### Exit statuses

Exit statuses are a Markdown table whose first column holds the bare status code.

| Exit | Meaning |
|---|---|
| `0` | The program compiled and ran to completion. |
| `2` | Usage error: the invocation is not `-c <program>`. |
| `3` | The program did not compile. |
| `5` | The program raised at run time, standard input was malformed, or the interpreter failed internally. |

The text also says that `halt` exits `0`, that `halt_error` exits with the status it is given (default `5`), and that the first uncaught runtime error stops processing of later input.

### Limits

- One line states that module loading is unsupported. That line contains both the word `module` and the word `unsupported`. A syntactically valid `import` or `include` exits `3`, and `modulemeta` raises a runtime error.
- The regular expression differences: the jq manual specifies Oniguruma, while this implementation translates the supported syntax to the Python standard library `re` module. The `` `l` `` flag and constructs that cannot be translated raise runtime errors.
- `have_decnum` and `have_literal_numbers` return `false`. Unmodified number literals keep their spelling on output, and arithmetic uses IEEE754 doubles.

### Requirements and scoring

- Python 3.11 or newer, standard library only, with no installation step and no network access.
- The scoring command, run from the application root, is `sh sources/full_test.sh`.

## Routes

- None.

## Reads

- None.

## Writes

- `README.md`

## Programmatic Acceptance

=== AC documentation-contract ===
Intent: README.md states the interface, the exit-status table, the module and regex limits and the scoring command.
Suite: scoped

import re
from pathlib import Path

text = Path("README.md").read_text(encoding="utf-8")
print(text)
lines = text.splitlines()

for token in ("./jq", "-c", "stdin", "stdout", "Oniguruma", "`l`", "sources/full_test.sh"):
    haystack = text.lower() if token in ("stdin", "stdout") else text
    alternatives = {"stdin": "standard input", "stdout": "standard output"}
    found = token in haystack or (token in alternatives and alternatives[token] in haystack)
    assert found, f"README.md does not mention {token}"

codes = {
    line.split("|")[1].strip().strip("`")
    for line in lines
    if line.lstrip().startswith("|")
}
for code in ("0", "2", "3", "5"):
    assert code in codes, f"no exit-status table row for {code}: {sorted(codes)}"

assert any("-c" in line and "only" in line.lower() for line in lines), "-c is not stated as the only option"
assert any(
    "module" in line.lower() and "unsupported" in line.lower() for line in lines
), "module loading is not stated as unsupported"
assert re.search(r"\bsh\s+sources/full_test\.sh", text), "scoring command is missing"
=== END AC documentation-contract ===

=== AC documentation-invocation ===
Intent: The documented invocation writes one value per line, and the documented exit statuses for usage, compile, run-time and module cases hold.
Suite: scoped
Requires: executable=python3; scope=test

import json
import subprocess
import sys


def run(args, data):
    result = subprocess.run(["./jq", *args], input=data, capture_output=True, text=True, timeout=30)
    print(args, result.returncode, result.stdout, result.stderr, file=sys.stderr)
    return result


values = [1, 2]
document = json.dumps({"a": values})

result = run(["-c", ".a[]"], document)
assert result.returncode == 0, result.returncode
assert [json.loads(line) for line in result.stdout.splitlines()] == values

result = run([], document)
assert result.returncode == 2, result.returncode

result = run(["-c", "{"], document)
assert result.returncode == 3, result.returncode

result = run(["-c", "error"], document)
assert result.returncode == 5, result.returncode

result = run(["-c", 'include "a"; .'], document)
assert result.returncode == 3, result.returncode
=== END AC documentation-invocation ===

## User Acceptance

- None.

## Guardrails

- Keep `README.md` concise.
- Document only behavior the built product has, and no command-line option other than `-c`.
- The only harness command `README.md` names is `sh sources/full_test.sh`.
- Do not modify any file under `sources/`.
