---
drydock_blueprint_id: f695d2d4-1448-4798-8136-4d35aea1f968
drydock_core_id: f695d2d4-1448-4798-8136-4d35aea1f968
---
# ARCHITECTURE: jq

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Project layout, pipeline stages, module ownership, shared error types and value model of the jq interpreter. |

## Purpose

The product is a command-line filter. An executable file `jq` at the application root is run as `./jq -c '<program>'`. It reads JSON from standard input, evaluates the program as an ordered generator, and writes each produced value as one compact JSON line.

## Layout

| Path | Content |
|---|---|
| `jq` | Executable root launcher |
| `jqlib/` | The interpreter package. It must not be named `jq`. |
| `jqlib/check_environment.py` | Copy of `Rigging/languages/python/check_environment.py` |
| `tests/` | Project tests, run by `pytest -q` |
| `pyproject.toml` | Project manifest with no runtime dependencies, Python 3.11 or newer |
| `uv.lock` | Committed lock file |
| `README.md` | Interface documentation, completed by release verification |
| `sources/` | Staged read-only assets |

## Root Launcher

- `jq` starts with `#!/usr/bin/env python3` and has the executable bit set.
- It resolves its own directory (following symlinks), so it works from any current directory.
- When `<root>/.venv/bin/python` exists and the running interpreter is not that environment (compare `sys.prefix`), it re-executes itself with that interpreter. Otherwise it continues under `python3`.
- It calls `require_environment` with an empty list of import names. A missing `.venv` must not stop the program.
- It delegates to `jqlib.cli.main(argv)` and exits with the returned status.
- The foundation supplies `jqlib/cli.py` with a placeholder `main` that writes a diagnostic to stderr and returns `2`. The command-line entry story replaces it.

## Pipeline Stages

1. Parse arguments.
2. Tokenize the program.
3. Parse tokens into an AST.
4. Run static checks.
5. Decode JSON values from stdin.
6. Evaluate the program as a generator, once per input value.
7. Encode each output value.

Stages 2 to 4 finish before any input is evaluated, so a compile failure produces no output. Evaluation compiles the AST into closures that return Python generators. It uses an enlarged thread stack and loops for long iterations.

## Module Ownership

| Module | Owns |
|---|---|
| `jqlib.cli` | Arguments, standard streams, exit status |
| `jqlib.errors` | Error types and control signals |
| `jqlib.values` | Value model |
| `jqlib.jsonin` | JSON decoding (`parse_stream`) |
| `jqlib.jsonout` | JSON encoding (`dumps`) |
| `jqlib.lexer` | Tokenizing (`tokenize`) |
| `jqlib.parser` | AST construction (`parse`, binding and control forms) |
| `jqlib.interp` | Evaluation (`run`) |
| `jqlib.prelude` | jq-defined builtins held as source text inside the package |
| `jqlib.paths` | Path expressions and path update operations |
| `jqlib.regex` | Regular expression translation and matching |
| `jqlib.dates` | Broken-down time conversion |

Only `jqlib.cli` reads stdin, writes stdout and chooses the process exit status. The exception to direct stream use is the diagnostic builtins, which write to stderr.

## Error Types (`jqlib.errors`)

| Name | Contract |
|---|---|
| `JqCompileError(message)` | Program did not compile. Attribute `message`; class attribute `exit_code = 3`. |
| `JqRuntimeError(value)` | Run-time error carrying any jq value in attribute `value`; class attribute `exit_code = 5`. |
| `BreakSignal(label)` | Control signal for `break`. Attribute `label`. |
| `HaltSignal(exit_code=0, message=None)` | Control signal for `halt` and `halt_error`. Attributes `exit_code` and `message` (text to write raw to stderr). |

`BreakSignal` and `HaltSignal` derive from `Exception` but from neither error class, so `try`/`catch` handling of `JqRuntimeError` never intercepts them.

## Value Model (`jqlib.values`)

| jq type | Python representation |
|---|---|
| null | `None` |
| boolean | `bool` |
| number | `float`, or `JqNumber` for a parsed literal |
| string | `str` |
| array | `list` |
| object | `dict` with `str` keys, insertion ordered |

- `JqNumber(literal)` is a subclass of `float`. Its value is the double nearest to the literal text (infinite on overflow), and attribute `literal` holds that text unchanged.
- Any arithmetic on a `JqNumber` yields a plain `float`, so the literal text lasts only until an operation produces a new number.
- Values are immutable by convention. An operation builds new containers and never changes a value it received.
- `type_name(value)` returns `"null"`, `"boolean"`, `"number"`, `"string"`, `"array"` or `"object"`.
- `is_truthy(value)` is false only for `None` and `False`.

## Constraints

- Only the Python standard library is used at run time.
- Nothing under `jqlib` reads `sources/` at run time.

## Programmatic Acceptance

=== AC foundation-errors ===
Intent: Compile and run-time errors carry their exit status and payload, and control signals are not catchable as jq errors.

import sys

sys.path.insert(0, ".")
from jqlib.errors import BreakSignal, HaltSignal, JqCompileError, JqRuntimeError

payload = {"k": [1.0, None]}
runtime = JqRuntimeError(payload)
assert isinstance(runtime, Exception)
assert runtime.value == payload
assert runtime.exit_code == 5

message = "bad"
compile_error = JqCompileError(message)
assert isinstance(compile_error, Exception)
assert compile_error.message == message
assert compile_error.exit_code == 3

label = "out"
assert BreakSignal(label).label == label
halt = HaltSignal(exit_code=7, message=message)
assert halt.exit_code == 7
assert halt.message == message
for signal in (BreakSignal, HaltSignal):
    assert issubclass(signal, Exception)
    assert not issubclass(signal, (JqRuntimeError, JqCompileError))
=== END AC foundation-errors ===

=== AC foundation-values ===
Intent: Parsed number literals keep their text until arithmetic produces a new double, and each value has its jq type name.

import sys

sys.path.insert(0, ".")
from jqlib.values import JqNumber, is_truthy, type_name

text = "1.000"
number = JqNumber(text)
assert isinstance(number, float)
assert number == float(text)
assert number.literal == text
assert type(number + 0) is float
assert type(-number) is float

samples = {"null": None, "boolean": False, "number": number, "string": "s", "array": [], "object": {}}
for expected, value in samples.items():
    assert type_name(value) == expected, (expected, value)

assert [is_truthy(v) for v in (None, False, 0.0, "", [], {})] == [False, False, True, True, True, True]
=== END AC foundation-values ===

## User Acceptance

- None.

## Guardrails

- Do not modify any file under `sources/`.
- Do not shell out to a system `jq` and do not use a third-party jq implementation or binding.
- Declare no third-party runtime dependency and require no network access or package installation to run.
