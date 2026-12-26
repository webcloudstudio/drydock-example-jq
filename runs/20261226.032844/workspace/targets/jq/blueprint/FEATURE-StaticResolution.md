---
drydock_blueprint_id: 7626cdcb-c0f9-489e-99fc-ba93048c0430
drydock_core_id: 7626cdcb-c0f9-489e-99fc-ba93048c0430
---
# FEATURE: Static Resolution

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Report undefined names and non-string constant keys as compile errors before any input is read. |

## Purpose

Provide `jqlang.static-resolution`: a pass over the parsed program that resolves every name lexically and rejects invalid constant object keys.

## Trigger

Every program, after a successful parse and before the first input is read.

## Sequence

1. Walk the whole tree, including unreached branches and unused definitions.
2. Resolve each variable reference against the bindings visible at that point.
3. Resolve each function call by name and arity against local definitions, parameters, the prelude and registered builtins.
4. Resolve each `break $name` against a lexically enclosing `label $name`.
5. Check each constant object key in constructions and patterns.
6. On any failure, write a diagnostic to stderr, write nothing to stdout, and exit `3`.

## Rules

- A function sees itself and earlier definitions, never later ones.
- Labels and variables are separate namespaces: `label $x | $x` is unresolved.
- Pattern variables are bound only in the body of the binding. In `reduce` and `foreach` they are not visible to the source or init. Every name in every `?//` alternative counts as bound.
- A constant key is a number, `true`, `false`, `null`, `[]` or constant object literal, or a binary operation that folds from constants. A constant key that is not a string is a compile error. A non-constant key that yields a non-string is a runtime error.
- `$ENV` and `$__loc__` are resolvable names. `$JQ_BUILD_CONFIGURATION` is predefined as an empty string.
- Builtins added by later stories register their name and arity with this resolver. Registration is the single list of known builtins.

## Reads

- The parsed program and the builtin registry.

## Writes

- Diagnostics to stderr.

## Programmatic Acceptance

=== AC static-corpus ===
Intent: The interpreter rejects the corpus programs with undefined names or non-string constant keys.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\. as \$foo \||^\. as \{\(true\)|^\{\(0\):1\}$|^\{non_const"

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
assert tally["pass"] > 0, tally
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC static-corpus ===

=== AC static-scope ===
Intent: Unresolved names exit 3 even when unreached and before input is read, while visible names compile and run.

import json
import subprocess
import sys


def run(program, text):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=text,
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, result.stdout


rejected = [
    "if false then nosuchfn else 1 end",
    "def f: $nope; 1",
    "def f(a): a; f",
    "def f: g; def g: 1; f",
    "def f: break $out; label $out | f",
    "label $x | $x",
    "1, $later, (2 as $later | 3)",
    "reduce .[] as $x ($x; .)",
    "{(1 + 1): 2}",
    "{([]): 1}",
    ". as {(null): $a} | $a",
]
malformed = "{"
for program in rejected:
    code, out = run(program, malformed)
    assert code == 3, (program, code)
    assert out == "", (program, out)

accepted = [
    ("if false then $ENV else 1 end", None, [1]),
    ("$__loc__ | .line", None, [1]),
    ("$JQ_BUILD_CONFIGURATION", None, [""]),
    ("def f: if . < 3 then . + 1 | f else . end; f", 0, [3]),
    ("label $out | def f: 1, break $out; f, 2", None, [1]),
    ("def f(g): g; . as $x | f($x)", 5, [5]),
    ('{("a" + "b"): 1}', None, [{"ab": 1}]),
]
for program, value, expected in accepted:
    code, out = run(program, json.dumps(value))
    assert code == 0, (program, code)
    values = [json.loads(line) for line in out.split("\n") if line]
    assert values == expected, (program, values)

code, out = run("{(.): 1}", json.dumps(0))
assert code == 5, code
assert out == "", out
=== END AC static-scope ===

## User Acceptance

- None.

## Guardrails

- Compile failures exit `3` and runtime failures exit `5`; never merge them.
- No output is written for a program that does not compile.
- Do not modify any file under `sources/`.
