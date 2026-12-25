# FEATURE: Generator Core

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Lazy generator evaluation of pipes, commas, field access, iteration, collection and recursive descent. |
| Depends On  | FEATURE-StaticChecks.md |
| Provides    | generator-eval |
| Phase       | 1 |

## Purpose

Compile the checked syntax tree into lazy generator closures, as ARCHITECTURE.md defines. A filter takes one input and produces an ordered stream of zero, one or many outputs. Every later evaluation story builds on this contract.

## Interfaces

- **Consumes:** `compiled-program` and `builtin-registry` from the static checks, and the `jq -c` command line.
- **Provides:** `generator-eval`, with two modes for each compiled filter:
  - **Value mode:** given an input and an environment, yields output values in order.
  - **Path mode:** yields each output together with the path that reached it from the input. The path stories consume this mode.

## Behavior

| Form | Behavior |
|---|---|
| `.` | Yields the input unchanged. |
| Literals | Ignore the input and yield the literal value. |
| `a \| b` | Runs `b` once for each output of `a`, in order, depth first. |
| `a, b` | Yields all outputs of `a`, then all outputs of `b`, both on the same input. |
| `empty` | Yields nothing. |
| `( f )` | Groups `f`. |
| `.foo`, `."foo"`, `.["foo"]` | Yields the value at the key of an object, or `null` when the key is absent. On `null` input it yields `null`. |
| `.foo.bar` | Equals `.foo \| .bar`. |
| `.[]` | Yields array elements in index order, or object values in insertion order. An empty array or object yields nothing. |
| `..` | Yields the input, then recursively every value inside it, in pre-order. |
| `[f]` | Yields exactly one array holding every output of `f`. `[]` is the empty array. |

### Errors and the optional forms

- Indexing a value that is neither an object nor `null` with a string raises a jq error.
- Iterating any value that is not an array or object, including `null`, raises a jq error.
- A raised jq error carries a jq value. The message wording and exit status are specified in FEATURE-CliErrors.md.
- `.foo?`, `."foo"?`, `.["foo"]?` and `.[]?` yield nothing where the unmarked form would raise. They suppress only their own access, not errors raised later in a pipeline.

### Laziness and ordering

- A generator does no work beyond what its consumer demands.
- Outputs produced before an error are delivered to the consumer before the error propagates.
- The evaluator never materializes a whole stream unless the construct requires it, as `[f]` does.

## Programmatic Acceptance

=== AC eval-core-corpus ===
Intent: The supplied corpus cases for field access, piping, comma, iteration, optional access, collection and recursive descent pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(\.foo( \| \.bar|\.bar|_bar)?|\.\[\]|1,1|1,\.|\[\.\]|\[\.\.\]|\.\["foo"\]\.bar|\."foo"\."bar"|\[\.\[\]\|\.foo\?(\.bar\?)?\]|\[\.\[\]\|\.\[\]\?\]|\[\.\[\]\]|\[\(\.,1\),.*|\[\(\[5,5\]\[\]\),.*|\[\[2\]\]|null,1,null|\[1,2,3\]|\[1,2,empty.*)$'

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
=== END AC eval-core-corpus ===

=== AC eval-core-streams ===
Intent: Comma, pipe, field access, iteration and recursive descent produce streams in source order, and optional access yields nothing on unsupported types.

import json
import subprocess


def run(program, document):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(document),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


document = {"a": [1, 2], "b": {"c": 3}}
assert run('.a[], .b.c, .["b"]["c"], .missing', document) == document["a"] + [
    document["b"]["c"],
    document["b"]["c"],
    None,
]

tree = {"a": [1, {"b": 2}]}
assert run("..", tree) == [tree, tree["a"], tree["a"][0], tree["a"][1], tree["a"][1]["b"]]

number = 7
assert run(".a?, .[]?, empty, .", number) == [number]

rows = [{"k": 1}, 5, {"k": 2}]
assert run("[.[] | .k?]", rows) == [[rows[0]["k"], rows[2]["k"]]]
=== END AC eval-core-streams ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity, backtracking and partial output.
- Do not evaluate a filter as a function returning a single value.
- Use only the Python standard library. Do not call a system `jq` or a third-party jq implementation.
- Do not modify any file under `sources/`.
