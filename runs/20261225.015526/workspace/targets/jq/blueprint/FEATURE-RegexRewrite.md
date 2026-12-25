---
drydock_blueprint_id: ef5c664a-e90b-4814-9c5c-66ccd61a6ba0
drydock_core_id: ef5c664a-e90b-4814-9c5c-66ccd61a6ba0
---
# FEATURE: Regular Expression Rewriting

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Regex split, splits, sub and gsub with replacement streams. |
| Depends On  | FEATURE-RegexMatch.md, FEATURE-Folds.md, FEATURE-Strings.md |
| Provides    | jq-regex-rewrite |
| Phase       | 1 |

## Purpose

Split and substitute strings by regular expression, following the algorithms in `sources/builtin.jq`.

## Behavior

### splits and split

- `splits($re; $flags)` adds `g` to the flags and yields the text between successive matches, including the leading and trailing pieces. `splits($re)` passes `null` flags.
- `split($re; $flags)` collects `splits` into an array.
- `split/1` stays the plain string split and never treats its argument as a pattern.

### sub and gsub

- `sub($re; s)` and `sub($re; s; $flags)`; `gsub` is `sub` with `g` added to the flags.
- For each match, the input of `s` is the object of named captures. All outputs of `s` are collected in order.
- Output variant `ix` accumulates, for each match, the unmatched gap before it followed by replacement `ix`. A variant first created at a later match starts from that match's gap, as `null + string` does in the reference.
- At the end, each variant is followed by the unmatched tail and emitted in order.
- When there is no variant, because nothing matched or `s` produced nothing, the input is emitted unchanged.

The reference definition of `sub` uses assignment operators, which are not among this story's dependencies. Implement the same reduction without assignment operators or path builtins, natively or in the prelude.

## Tests

The project test suite runs each manual example and covers no match, empty replacement streams and uneven streams.

## Programmatic Acceptance

=== AC regex-split ===
Intent: split with flags and splits divide a string on each match.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, program
    return [json.loads(line) for line in result.stdout.split("\n") if line]


three = ["ab", "cd", "ef"]
assert run('split(", *"; null)', three[0] + "," + three[1] + ", " + three[2]) == [three]
four = three + ["gh"]
assert run('splits(", *")', four[0] + "," + four[1] + ",   " + four[2] + ", " + four[3]) == four
assert run('splits(",? *"; "n")', four[0] + "," + four[1] + " " + four[2] + ",  " + four[3]) == four
assert run('split(".")', "a.b") == [["a", "b"]]
=== END AC regex-split ===

=== AC regex-sub ===
Intent: sub and gsub replace matches with named captures and expand replacement streams as in the manual.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, program
    return [json.loads(line) for line in result.stdout.split("\n") if line]


assert run(r'sub("[^a-z]*(?<x>[a-z]+)"; "Z\(.x)"; "g")', "123abc456def") == ["ZabcZdef"]
variants = run(r'[sub("(?<a>.)"; "\(.a|ascii_upcase)", "\(.a|ascii_downcase)")]', "aB")
assert variants == [["AB", "aB"]], variants
assert run(r'gsub("(?<x>.)[^a]*"; "+\(.x)-")', "Abcabc") == ["+A-+a-"]
assert run('[gsub("p"; "a", "b")]', "p") == [["a", "b"]]
untouched = "no match here"
assert run('sub("z+"; "y"), gsub("z+"; "y")', untouched) == [untouched, untouched]
=== END AC regex-sub ===

=== AC regex-rewrite-errors ===
Intent: An invalid pattern given to sub or splits is a runtime error.

import subprocess
import sys

for program in ('sub("("; "a")', 'splits("(")'):
    result = subprocess.run(["./jq", "-c", program], input='"a"', capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 5, program
=== END AC regex-rewrite-errors ===

## User Acceptance

- None.

## Guardrails

- Preserve the order and number of outputs from replacement streams.
- Use only the Python standard library.
