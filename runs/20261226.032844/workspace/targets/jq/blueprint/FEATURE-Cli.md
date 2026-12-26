---
drydock_blueprint_id: 5a501f3f-847b-40a3-86cc-12b188079ad5
drydock_core_id: 5a501f3f-847b-40a3-86cc-12b188079ad5
---
# FEATURE: Command Line and Front End

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Lexer, full-grammar parser, literal evaluation, stdin stream handling, exit statuses and usage. |

## Purpose

Turn a jq program into a syntax tree, evaluate literals, and honor the `./jq -c '<program>'` contract over a stream of JSON inputs.

## Status

Planned.

## Trigger

`./jq -c '<program>'` with JSON on stdin.

## Sequence

1. Read the arguments.
2. Lex, parse and compile the program. A failure exits 3 before stdin is evaluated.
3. Parse stdin one value at a time and run the program on each.
4. Write and flush each output.
5. Exit with the status below.

## Routes

- None.

## Reads

- The program argument and stdin.

## Writes

- Output values to stdout and diagnostics to stderr.

## Command line

The arguments are any number of `-c` followed by exactly one program. `-c` may be omitted, since output is always compact.

An argument that is a whole option word (`-` or `--`, then an ASCII letter, then only letters, digits or `-`) and is not `-c` is an unsupported option. Any other argument is a program, even when it starts with `-`, such as `-1`, `-.` or `-try .`.

A missing program, an extra argument or an unsupported option writes a one-line usage message to stderr and exits 2. There is no help option.

## Input stream

- The program runs once for each whitespace-separated JSON value, in order.
- Empty or whitespace-only stdin produces no output and exits 0.
- A leading byte order mark is ignored.
- Input accepts `nan`, `NaN`, `Infinity` and their negated forms, as jq does.
- Each input number keeps its literal text.
- Malformed JSON writes a diagnostic and exits 5. Outputs for earlier inputs are kept.
- An uncaught run-time error ends that input's evaluation. Later inputs still run, and the final status is 5.

## Lexer

Follow `sources/lexer.l`, including longest match with earlier rules winning ties.

- Keep a state stack for `()`, `[]`, `{}`, string interpolation `\(...)` and comments. A closer that does not match the top of the stack is an invalid character.
- A `#` comment runs to end of line. A line ending in an odd number of backslashes continues the comment onto the next line.
- Tokens include `IDENT` and `$name` with `::` segments, `.name` fields, `@format`, numeric literals, `..`, `?//`, `//=` and every operator in the file.
- `$__loc__` is its own token. Keywords are usable as object keys and variable names where the grammar allows them.
- String text is decoded with JSON escape rules. An invalid escape is a compile error.

## Parser

`jqlang.parser.parse(source)` returns the syntax tree for the whole grammar of `sources/parser.y`, or raises `jqlang.errors.CompileError`. It does not resolve names. Later stories add evaluation of these nodes, not new parsers.

Precedence, from loosest to tightest:

| Operators | Associativity |
|---|---|
| `|` | right |
| `,` | left |
| `//` | right |
| `=`, `|=`, `+=`, `-=`, `*=`, `/=`, `%=`, `//=` | none |
| `or` | left |
| `and` | left |
| `==`, `!=`, `<`, `>`, `<=`, `>=` | none |
| `+`, `-` | left |
| `*`, `/`, `%` | left |

- `E as PATTERNS | Q`, `label $name | Q` and `def ...; Q` extend as far right as possible.
- The body and handler of `try` bind tighter than binary operators: `1 + try 2 catch 3 + 4` groups as `(1 + try 2 catch 3) + 4`.
- Unary `-` applies to a term.
- Object values allow `|` but not `,`.
- Function arguments are separated by `;`.

Node kinds cover: identity, literal, string with interpolation and format, format, index, slice, iterate, try and optional, pipe, comma, binary operator, alternative, assignment, negation, array, object, recursive descent, call, variable, location, binding with patterns, label, break, reduce, foreach, conditional, function definition, module and import.

## Evaluation delivered here

- `true`, `false`, `null`, number literals, a negated number literal, `{}`, `[]` and `.`.
- A number literal keeps its original text, so an unmodified value prints as written. A negated literal is a computed number.
- A node with no evaluation yet raises `CompileError`.

## Programmatic Acceptance

=== AC cli-literal-corpus ===
Intent: The interpreter evaluates the literal and identity programs of this story.

import json
import subprocess

cases = [
    ("true", "null", [True]),
    ("false", "null", [False]),
    ("null", "1", [None]),
    ("1", "null", [1]),
    ("-1", "null", [-1]),
    (".", "[1]", [[1]]),
    ("{}", "null", [{}]),
    ("[]", "null", [[]]),
]
for program, data, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=data, capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC cli-literal-corpus ===

=== AC cli-input-stream ===
Intent: The program runs once per input value, empty input yields nothing, and literals and special numbers survive.

import json
import subprocess

def run(program, data):
    result = subprocess.run(["./jq", "-c", program], input=data, capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    return result

many = run(".", "1 2\n[3]\t{\"a\":4}")
assert many.returncode == 0
assert [json.loads(line) for line in many.stdout.splitlines()] == [1, 2, [3], {"a": 4}]

empty = run(".", "")
assert empty.returncode == 0
assert empty.stdout == ""

big = "13911860366432393"
from_input = run(".", big)
assert from_input.returncode == 0
assert from_input.stdout.strip() == big
from_program = run(big, "null")
assert from_program.returncode == 0
assert from_program.stdout.strip() == big

special = run(".", "[nan,Infinity,-Infinity]")
assert special.returncode == 0
values = json.loads(special.stdout)
assert values[0] is None
assert values[1] > 1e308
assert values[2] < -1e308

commented = run(". # note \\\n}", "7")
assert commented.returncode == 0
assert json.loads(commented.stdout) == 7
=== END AC cli-input-stream ===

=== AC cli-exit-statuses ===
Intent: Malformed input exits 5 after earlier outputs, bad command lines exit 2, and a bad program exits 3.

import json
import subprocess

def run(args, data):
    result = subprocess.run(["./jq", *args], input=data, capture_output=True, text=True)
    print(args, result.returncode, result.stdout, result.stderr)
    return result

broken = run(["-c", "."], "1 2 {\"a\":")
assert broken.returncode == 5
assert [json.loads(line) for line in broken.stdout.splitlines()] == [1, 2]

for args in ([], ["-c"], ["-z", "."], ["-c", ".", "."]):
    usage = run(args, "null")
    assert usage.returncode == 2, args
    assert usage.stdout == "", args
    assert len(usage.stderr.strip().splitlines()) == 1, args

bad = run(["-c", "("], "null")
assert bad.returncode == 3
assert bad.stdout == ""
=== END AC cli-exit-statuses ===

=== AC cli-parser-grammar ===
Intent: The parser accepts every major syntactic form of the grammar.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqlang.parser import parse

programs = [
    r'.a.b[0]?, .a."b", .a.["b"], .a.[0], ..',
    r'def f(a; $b): a + $b; f(1; 2)',
    r'. as [$a, {b: $c}] ?// $d | $a',
    r'reduce .[] as $x (0; . + $x)',
    r'foreach .[] as $x (0; . + $x; .)',
    r'if . then 1 elif . then 2 else 3 end',
    r'try error catch ., .a?',
    r'label $out | break $out',
    r'@base64 "x\(.)y", @uri',
    r'{a, "b": 1, (.c): 2, $d, if: 3, e: .f | .g}',
    r'.[1:2], .[:1], .[1:]',
    r'.a |= . + 1 | .b //= 2 | .c = -.d % 3',
    r'$__loc__, .a // empty, 1 == 2 or 3 < 4 and true',
    r'module {}; import "a" as b; include "c"; .',
]
for program in programs:
    print(program)
    assert parse(program) is not None
=== END AC cli-parser-grammar ===

## User Acceptance

- None.

## Guardrails

- `-c` is the only supported option. Add no other command-line option.
- Keep compile failures (3) distinct from run-time failures (5).
- Write diagnostics to stderr only.
