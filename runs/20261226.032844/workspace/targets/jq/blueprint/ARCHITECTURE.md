---
drydock_blueprint_id: c1304b8b-46a8-4413-bd42-fcb18a7dc632
drydock_core_id: c1304b8b-46a8-4413-bd42-fcb18a7dc632
---
# ARCHITECTURE: jq Interpreter

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Modules, interfaces, value model and generator evaluation contract of the standalone jq interpreter. |

## Overview

The product is a command-line interpreter. It takes a jq program as an argument and a JSON stream on stdin. It lexes, parses, compiles and then evaluates the program as an ordered generator. It writes one compact JSON value per line to stdout and diagnostics to stderr. It has no persistence, network service or authentication. Delivery is the application directory.

## Layout

| Path | Role |
|---|---|
| `jq` | Executable (mode 755, `#!/usr/bin/env python3`). Selects the interpreter and delegates to `jqlang.cli`. |
| `jqlang/__init__.py` | Package marker. |
| `jqlang/cli.py` | Argument handling, stdin and stdout, evaluation thread, exit status. |
| `jqlang/errors.py` | `CompileError`, `JqError` and the internal control signals. |
| `jqlang/values.py` | JSON value model, parser, serializer and type descriptions. |
| `jqlang/evaluator.py` | Compiles a program into generator filters. |
| `jqlang/lexer.py`, `jqlang/parser.py` | Added by the front-end story. |
| `tests/` | Project test suite (`pytest -q`). |
| `pyproject.toml`, `uv.lock` | Manifest with `dependencies = []` and its committed lock. |

Later stories may add modules under `jqlang/`. jq source that the interpreter needs at run time, such as builtin definitions, is carried inside that package.

## Entry point

1. `jq` resolves its own real path. The application root is that file's directory, never the current directory.
2. If `<root>/.venv/bin/python` exists and the running interpreter's `sys.prefix` is not `<root>/.venv`, `jq` replaces itself with that interpreter, keeping all arguments. If the replacement cannot start, it continues on the running interpreter.
3. Otherwise it continues on the invoking `python3`.
4. It puts the application root on the import path and exits with the status returned by `jqlang.cli.main(argv)`.

There are no third-party imports, so startup has no dependency gate. Nothing is installed and the network is never used.

## Interfaces

### `jqlang.errors`

| Name | Meaning |
|---|---|
| `CompileError(message)` | The program does not compile. Exit 3. |
| `JqError(value)` | A run-time error. `.value` is the raised jq value, a message string for built-in errors. Exit 5 when uncaught. |

Control signals such as break and halt are separate exception types. A handler for `JqError` never catches them.

### `jqlang.values`

A jq value is `None`, `bool`, a number, `str`, `list` or `dict` with insertion order preserved. A number is any non-boolean `int` or `float`. `Number` is a `float` subclass that also keeps the literal text it was read from. Type tests check `bool` before numbers.

| Function | Contract |
|---|---|
| `parse_json_stream(text)` | Yields each whitespace-separated JSON value in order. Raises `ValueError` at the first malformed text, after yielding the values before it. |
| `dumps(value)` | Returns compact JSON text. |
| `type_name(value)` | `null`, `boolean`, `number`, `string`, `array` or `object`. |
| `describe(value)` | `<type> (<dump>)`, used in error messages. |

- Parsing and serializing use explicit stacks, so depth does not depend on the Python recursion limit.
- Nesting up to 10000 arrays or objects parses. Deeper input is a parse error.
- A `Number` that still carries its literal prints that literal. A literal that is not valid JSON, such as `.5`, `1.` or `007`, is normalized to valid JSON without changing its digits.
- A computed number prints its shortest round-trip digits. With `n` digits and value `0.d1d2..dn * 10^p`, use exponent form when `p <= -4` or `p > n + 15`, for example `1e+17` or `1.05e-19`. Otherwise use plain decimal form, without `.0` for integral values.
- A computed NaN prints as `null`. A computed infinity prints as `1.7976931348623157e+308` with its sign.
- `describe` truncates a dump longer than 29 UTF-8 bytes to a whole-character prefix, followed by `...` and the closing `"`, `]` or `}` when the value is a string, array or object. The result is at most 29 bytes of dump.

### `jqlang.evaluator`

`compile_program(source)` returns a program object or raises `CompileError`. `program.run(value)` returns a Python iterator over the outputs, in order. It raises `JqError` when evaluation raises, after yielding the earlier outputs.

## Evaluation model

Every filter compiles to a callable `filter(value, env)` that returns an ordered Python generator.

- Zero, one or many outputs are all normal. No layer may collapse a stream to a single value.
- Outputs are produced lazily, so a consumer can stop early and an infinite generator can be cut off.
- `env` carries lexical bindings. It is extended, never mutated in place, so backtracking sees the right values.
- Values are immutable by convention. An operation that changes a value returns a new one.
- Every later feature extends this contract. The design must leave room for a path-tracking evaluation of the same syntax tree, which path expressions and assignment need.
- Loops and deep-value traversal are iterative where the input or iteration count controls the depth.

Evaluation runs in a dedicated thread with a large stack (`threading.stack_size`, falling back to a smaller size if refused) and a raised recursion limit that fits that stack.

## Program contract

| Exit | Meaning |
|---|---|
| `0` | Compiled and ran to completion. |
| `3` | Did not compile. |
| `5` | Raised at run time, malformed input or internal resource failure. |

The program compiles before any input is evaluated. Outputs are written and flushed as they are produced, so values before a later error are kept. No program or input produces a Python traceback or exit 1. `RecursionError`, `MemoryError` and any other unexpected failure exit 5 with a one-line diagnostic.

stdin is read as UTF-8 with an optional leading byte order mark. stdout is written as UTF-8 regardless of locale.

## Scope of the foundation

The foundation delivers only the identity program `.`. Every other program exits 3 until a later story implements it.

## Boundaries

| Boundary | Owner | Low-level access |
|---|---|---|
| Persistence | None | None |
| Configuration | None | None |
| File store | None | None |
| External services | None | None |
| Standard streams and process exit | `jqlang/cli.py` | `sys.stdin`, `sys.stdout`, `sys.stderr` |

## Programmatic Acceptance

=== AC arch-identity-corpus ===
Intent: The interpreter evaluates the identity program on its declared sample inputs, with and without a byte order mark.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import tempfile

SELECT = r"^\.$"

program = os.path.abspath("jq")
samples = [
    "null",
    "true",
    "-1.5",
    "[]",
    "{}",
    '{"b":[1,true,null],"a":{"c":"x"}}',
    '"caf\\u00e9 \\"q\\" \\\\ \\n"',
]
with tempfile.TemporaryDirectory() as scratch:
    for text in samples:
        for prefix in (b"", b"\xef\xbb\xbf"):
            data = prefix + text.encode("utf-8")
            result = subprocess.run([program, "-c", "."], input=data, capture_output=True, cwd=scratch)
            print(result.stdout, result.stderr)
            assert result.returncode == 0, text
            lines = result.stdout.decode("utf-8").split("\n")
            assert len(lines) == 2 and lines[1] == "", text
            assert json.loads(lines[0]) == json.loads(text), text
=== END AC arch-identity-corpus ===

=== AC arch-identity-cli ===
Intent: The executable works from an unrelated directory and writes its input as one compact line, with or without a byte order mark.

import json
import os
import subprocess
import tempfile

program = os.path.abspath("jq")
payload = json.dumps({"b": [1, True, None], "a": {"c": "x"}}, separators=(",", ":"))
with tempfile.TemporaryDirectory() as scratch:
    for prefix in (b"", b"\xef\xbb\xbf"):
        data = prefix + payload.encode("ascii")
        result = subprocess.run([program, "-c", "."], input=data, capture_output=True, cwd=scratch)
        print(result.stdout, result.stderr)
        assert result.returncode == 0
        lines = result.stdout.decode("utf-8").splitlines()
        assert len(lines) == 1
        assert lines[0] == payload
=== END AC arch-identity-cli ===

=== AC arch-evaluator-interface ===
Intent: A compiled filter returns a generator of outputs, and a program that cannot compile raises CompileError.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqlang.errors import CompileError
from jqlang.evaluator import compile_program

value = {"a": [1, 2]}
stream = compile_program(".").run(value)
assert iter(stream) is stream
assert list(stream) == [value]
rejected = False
try:
    compile_program("}")
except CompileError:
    rejected = True
assert rejected
=== END AC arch-evaluator-interface ===

=== AC arch-exit-and-depth ===
Intent: A bad program exits 3, input at the depth limit round-trips, and far deeper input exits 5 instead of crashing.

import subprocess

bad = subprocess.run(["./jq", "-c", "}"], input="null", capture_output=True, text=True)
print(bad.returncode, bad.stderr)
assert bad.returncode == 3
assert bad.stdout == ""

depth = 10000
nested = "[" * depth + "]" * depth
deep = subprocess.run(["./jq", "-c", "."], input=nested, capture_output=True, text=True)
print(deep.returncode, len(deep.stdout), deep.stderr[:500])
assert deep.returncode == 0
assert deep.stdout.strip() == nested

extreme = "[" * 100000 + "]" * 100000
over = subprocess.run(["./jq", "-c", "."], input=extreme, capture_output=True, text=True)
print(over.returncode, over.stderr[:500])
assert over.returncode == 5
=== END AC arch-exit-and-depth ===

## User Acceptance

- None.

## Guardrails

- Use only the Python standard library. Declare no runtime dependency.
- Do not shell out to a system `jq` and do not use any third-party jq implementation or binding.
- Treat every file under `sources/` as read-only, and never read one at run time.
- Never install anything and never use the network.
- Preserve generator ordering, multiplicity, backtracking and partial output.
