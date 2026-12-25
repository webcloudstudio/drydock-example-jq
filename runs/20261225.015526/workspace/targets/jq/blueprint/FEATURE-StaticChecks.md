---
drydock_blueprint_id: 3803d3f4-b1f5-47ad-8ad8-ae64d87a78c6
drydock_core_id: 3803d3f4-b1f5-47ad-8ad8-ae64d87a78c6
---
# FEATURE: Static Checks

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Reject invalid jq programs at compile time with exit status 3 before any input is read. |
| Depends On  | FEATURE-Functions.md, FEATURE-EntryPoint.md |
| Provides    | compile-rejection |
| Phase       | 1 |

## Purpose

Keep compile failures distinct from runtime failures. A program that cannot compile produces no output and exits `3`.

## Behavior

A diagnostic goes to standard error, nothing goes to standard output, and the exit status is `3` for each of the following. The diagnostic text is not part of the contract.

| Rejected | Example |
|---|---|
| syntax and lexical errors, including invalid escapes | `{`, `"u\vw"` |
| undefined function, by name and arity | `nosuch`, `def f(a): a; f` |
| function used before its definition is visible | `def f: g; def g: 1; f` |
| undefined variable, including use outside its scope | `$nope` |
| `break` with no visible `label` of that name | `break $out` |
| constant object key that is not a string | `{(0):1}`, `{(1+1):2}`, `. as {(true):$v} \| $v` |
| key expression without required parentheses | `{1+2:3}` |
| module metadata that is not constant or not an object | `module []; 0` |
| import path that is not a constant string | `include "\(a)"; 0` |
| any syntactically valid `import` or `include` | `include "a"; .` |

Rules:

- All references are resolved before the first input value is read, including references in branches that never run.
- The resolver visits every syntax node kind, including folds, `label` and `?//` whose evaluation arrives in later stories, and applies their binding scopes.
- Labels and variables are separate namespaces. `. as $foo | break $foo` is rejected.
- A key is constant when it is a literal or a constant fold of literals. A key that depends on input, a variable or a call compiles, and a non-string result is then a runtime error with exit `5`.
- A constant expression that would fail, such as `1/0`, is not a compile error. It raises at run time and `try` can catch it.
- A `module` directive whose metadata is a constant object is accepted and has no effect.
- An `import` or `include` is rejected without opening or searching for any file.
- Names registered as builtins or defined in the prelude are defined. Builtins and predefined variables added by later stories become resolvable through the same registration.

## Programmatic Acceptance

=== AC static-corpus ===
Intent: Every scored corpus program marked as a compile failure is rejected.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(\{$|\}$|\{\(0\):1\}|\{1\+2:3\}|\{non_const|"u\\vw"|module |include "a" |include "\\|%::wat|\. as \[\] \||\. as \{\} \||\. as \$foo \| |\. as \{\(true\))'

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
=== END AC static-corpus ===

=== AC static-rejections ===
Intent: Unresolved references, constant non-string keys and module loads exit 3 with no output, even with malformed input, so rejection precedes reading input.

import subprocess
import sys

programs = [
    "nosuch",
    "def f(a): a; f",
    "def f: g; def g: 1; f",
    "$nope",
    "(1 as $x | $x), $x",
    "break $out",
    "if false then nosuch else . end",
    "{(1 + 1): 2}",
    "{(null): 1}",
    'import "a" as a; .',
    'include "a"; .',
]
for program in programs:
    result = subprocess.run(
        ["./jq", "-c", program], input="{", capture_output=True, text=True, timeout=30
    )
    print(program)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 3, (program, result.returncode)
    assert result.stdout == "", program
=== END AC static-rejections ===

=== AC static-no-module-loading ===
Intent: An `include` of a module file that really exists in the working directory is still rejected.

import os
import pathlib
import subprocess
import sys
import tempfile

jq = os.path.abspath("jq")
with tempfile.TemporaryDirectory() as scratch:
    pathlib.Path(scratch, "present.jq").write_text("def f: 1;\n", encoding="ascii")
    result = subprocess.run(
        [jq, "-c", 'include "present"; f'],
        input="null",
        capture_output=True,
        text=True,
        cwd=scratch,
        timeout=30,
    )
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 3
assert result.stdout == ""
=== END AC static-no-module-loading ===

=== AC static-valid-programs ===
Intent: Constant module metadata compiles, and a key that is only known at run time fails with exit 5 rather than 3.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


doc = {"k": 0}
code, out = run('module {"a": 1}; .', doc)
assert code == 0
assert out == [doc]

code, out = run("{(.k): 1}", doc)
assert code == 5
assert out == []
=== END AC static-valid-programs ===

## User Acceptance

- None.

## Guardrails

- Keep compile failures (exit `3`) distinct from runtime failures (exit `5`).
- Never read the filesystem to resolve a module.
- Do not reproduce upstream diagnostic text as a requirement.
