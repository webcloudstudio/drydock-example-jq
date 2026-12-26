---
drydock_blueprint_id: 9750d2ff-88e5-4074-ab52-f26a62a74a38
drydock_core_id: 9750d2ff-88e5-4074-ab52-f26a62a74a38
---
# FEATURE: Static Checks

| Field | Value |
|---|---|
| Version | 20261226 V1 |
| Description | Compile-time rejection of undefined names, unseen labels and invalid constant object keys. |

## Purpose

Reject statically invalid programs before any input is read. Every failure raises `JqCompileError`, which the command-line entry reports with exit status `3`.

## Behavior

### Name resolution

Each variable, label and function reference is resolved against lexical scope and the builtin registry. Functions are resolved by name and arity together.

- A `def` is visible in its own body and in the query that follows it. It is not visible to earlier definitions.
- A redefinition applies only to references that come after it.
- A parameter `f` defines the function `f/0` inside the body. A parameter `$f` defines both `$f` and `f/0`.
- `E as PATTERNS | Q` binds the pattern variables in `Q` only. A parenthesized binding does not leak past its closing parenthesis.
- With `?//`, the variables of every alternative are visible in `Q`.
- `reduce` and `foreach` bind their variables in the update and extract queries. The source expression and the initial value do not see them.
- `label $name | Q` makes `$name` a label in `Q`. `break $name` without a visible label is a compile failure. Labels and variables are separate namespaces.
- `$ENV`, `$__loc__` and the other predefined bindings are allowed without a definition. Their values come from later stories.
- The builtin registry is one table of name and arity. Later stories add their builtins to it, and the check reads it.
- References in unreachable code are checked too.

### Constant object keys

As in `check_object_key` in `sources/parser.y`, a constant key that is not a string is rejected. This applies to object construction and to object patterns.

- Constants are literals, `null`, `true`, `false`, `[]`, constant objects, and parenthesized constants.
- A binary arithmetic or comparison operator on two constants is folded first, so `{(1+1):2}` is rejected.
- A fold that would raise, such as division by zero, is not a constant and is not rejected here.
- A non-constant key is accepted and left to run time.

## Programmatic Acceptance

=== AC static-checks-corpus ===
Intent: Corpus programs with undefined names, unseen labels and invalid object keys are rejected.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^\. as \$foo \| |^\{\(0\):1\}$|^\{1\+2:3\}$|^\{non_const|^\. as \{\(true\)'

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC static-checks-corpus ===

=== AC static-checks-scope ===
Intent: Out-of-scope references and constant non-string keys exit 3 before input is read.
Suite: scoped

import json
import os
import subprocess


def run(program, stdin):
    proc = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=stdin,
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, proc.returncode, proc.stdout, proc.stderr)
    return proc


rejected = [
    "$nope",
    "nope",
    "break $out",
    "label $a | break $b",
    "def f(x): x; f",
    "def f: g; def g: 1; f",
    "(. as $x | $x) | $x",
    "reduce .[] as $x ($x; .)",
    "empty | $nope",
    "{(null):1}",
    "{([]):1}",
    "{(1+1):2}",
    ". as {(1):$x} | $x",
]
for program in rejected:
    proc = run(program, "{")
    assert proc.returncode == 3, (program, proc.returncode)
    assert proc.stdout == "", program

record = {"k": "a"}
for program in ['{("a"):1}', "{(.k):1}"]:
    proc = run(program, json.dumps(record))
    assert proc.returncode == 0, (program, proc.returncode)
    assert json.loads(proc.stdout) == {record["k"]: 1}
=== END AC static-checks-scope ===

## User Acceptance

- None.

## Guardrails

- Static checks run before stdin is read and never depend on input values.
- Keep compile failures (`3`) distinct from run-time failures (`5`).
- Do not modify any file under `sources/`.
