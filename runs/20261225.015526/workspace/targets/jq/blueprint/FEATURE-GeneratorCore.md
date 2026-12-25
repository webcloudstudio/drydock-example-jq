---
drydock_blueprint_id: 04397e67-68f5-45d4-ac66-bc761212218c
drydock_core_id: 04397e67-68f5-45d4-ac66-bc761212218c
---
# FEATURE: Generator Core

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Compile the syntax tree into generator closures and define the error types and builtin registry. |
| Depends On  | ARCHITECTURE.md, FEATURE-Parser.md, FEATURE-NumbersAndOutput.md |
| Provides    | jqi.compiler.compile_program, jqi.builtins.register, jqi.errors.JqError |
| Phase       | 1 |

## Purpose

Establish the evaluation model that every later feature uses. A filter takes one input and lazily yields zero or more outputs.

## Interface

- `jqi.compiler.compile_program(source: str)` parses and compiles once. It returns a reusable callable `program(value)` that returns an iterator of output values.
- `jqi.builtins.register(name, arity, impl)` records a builtin keyed by `(name, arity)`. `impl` follows the filter closure contract in `ARCHITECTURE.md`, including path mode.
- `jqi.errors` holds:
  - `CompileError`
  - `JqError`, the runtime error, whose `value` attribute carries any jq value
  - the break signal used by `label`/`break`
  - the halt signal, carrying an exit status

## Behavior

- Compilation produces generator closures as `ARCHITECTURE.md` describes, including the path-mode contract that PATH-001 later uses.
- This story compiles `Identity`, `Literal`, `Pipe`, `Comma`, `Array`, `Negate` and `Call` to registered builtins.
- `empty` is registered with arity 0.
- `left | right` runs `right` once for each output of `left`, in order.
- `left, right` yields all of `left`, then all of `right`.
- `[q]` collects every output of `q` into one array. `[]` is the empty array.
- Negation works on numbers. Negating any other type raises `JqError`.
- Outputs are lazy. A value yielded before a later error has already been delivered.
- A call to an unregistered name and arity is a `CompileError`. So is an unbound variable, and so is any node type no story has implemented yet.
- A `Module` node with no imports compiles to its body. One with imports raises `CompileError`.

## Programmatic Acceptance

=== AC core-streams ===
Intent: Identity, literals, pipe, comma, empty, collection and negation yield the right number and order of outputs, including nested multiplication of streams.
Requires: executable=python3; scope=test

import json
from jqi.compiler import compile_program
from jqi.encoder import dumps

def run(program, value=None):
    return [json.loads(dumps(v)) for v in compile_program(program)(value)]

s, a, b, z = "s", "a", "b", "z"
assert run(".", s) == [s]
assert run(".,.", s) == [s, s]
assert run("empty", s) == []
assert run("[empty]", s) == [[]]
assert run("[]", s) == [[]]
assert run("[.,.]", s) == [[s, s]]
assert run("(.,.) | (.,.)", s) == [s] * 4
assert run('("a","b") | (., "z")') == [a, z, b, z]
assert run("1, -1, - - 1") == [1, -1, 1]
assert run("true, false, null") == [True, False, None]
assert run("[[2]]") == [[[2]]]

program = compile_program(".")
for value in (a, b):
    assert list(program(value)) == [value]
=== END AC core-streams ===

=== AC core-errors ===
Intent: Unknown names fail at compile time, and a runtime error arrives only after the earlier outputs were delivered.
Requires: executable=python3; scope=test

from jqi.compiler import compile_program
from jqi.errors import CompileError, JqError

for program in ("nosuch", "$nope", "empty(.)"):
    try:
        compile_program(program)
    except CompileError:
        pass
    else:
        raise AssertionError(program)

first, value = "a", "s"
outputs = iter(compile_program('"a", -.')(value))
assert next(outputs) == first
try:
    next(outputs)
except JqError:
    pass
else:
    raise AssertionError("negating a string did not raise")

assert JqError(value).value == value
=== END AC core-errors ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity, backtracking and partial output.
- Do not collect a stream into a list unless the construct requires all of it.
- Keep compile errors distinct from runtime errors.
- Use only the Python standard library.
