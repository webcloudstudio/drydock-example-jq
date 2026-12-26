---
drydock_blueprint_id: 5f00c647-b579-473e-a689-309355f24379
drydock_core_id: 5f00c647-b579-473e-a689-309355f24379
---
# FEATURE: Generator Core

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Evaluate identity, literals, pipe, comma, and empty as backtracking generators. |

## Purpose

Establish the evaluation model in `jqlib.interp`. The AST is compiled into closures that take an input value and a lexical environment and return a Python generator. Every later feature builds on this model.

## Interfaces

| Interface | Contract |
|---|---|
| `run(program_text, value)` | Returns a generator that lazily yields each output of the program for `value`. |
| `register(name, arity, fn)` | Adds a builtin to the single registry, keyed by name and arity. |

A registered `fn` is called as `fn(value, *args)` and returns an iterator of outputs. Each element of `args` is a callable that takes an input value and returns the iterator of that argument filter's outputs, evaluated in the caller's lexical scope. Later stories extend this registry. They may extend the internal closure contract but keep this signature.

## Behavior

| Form | Outputs |
|---|---|
| `.` | the input, once |
| number literal | a `jqlib.values` number that keeps its source literal and compares equal to the Python number |
| string literal, `true`, `false`, `null` | that value |
| `[]`, `{}` | an empty array, an empty object |
| `-` applied to a number | a new double with the sign reversed |
| `a \| b` | `b` runs once for each output of `a`, in order |
| `a, b` | all outputs of `a`, then all outputs of `b`, both on the same input |
| `empty` | nothing |

- Negating a value that is not a number raises a run-time error.
- An error raised part-way through a stream is raised to the consumer unchanged, after every earlier output has been delivered.
- Nothing is computed before the consumer asks for it. Closing the generator stops further evaluation.
- A program that cannot compile raises `JqCompileError`.

## Stack depth

Parsing, compiling, and evaluation run on a thread with an enlarged stack (`threading.stack_size`) and a raised recursion limit. `run` hands outputs to the consumer one at a time, so laziness, exceptions, and closing behave as for an ordinary generator. Provide a helper that runs a callable on such a thread, and let `run` skip the handoff when it is already on one, so a caller can drive a whole session there without a thread switch for each output. No worker thread may keep the process alive after its consumer stops.

## Programmatic Acceptance

=== AC generator-core-streams ===
Intent: Identity, literals, pipe, comma, empty, and negation yield values in jq order and number.

import sys

sys.path.insert(0, ".")
from jqlib.interp import run

document = {"k": [1]}
assert list(run(".", document)) == [document]
assert list(run("(1, 2) | (., 3)", None)) == [1, 3, 2, 3]
assert list(run("1, empty, 2", None)) == [1, 2]
assert list(run("empty | 1", None)) == []
assert list(run("-1", None)) == [-1]
text = "ab"
assert list(run('"ab"', None)) == [text]
assert list(run("[], {}", None)) == [[], {}]
out = list(run("true, false, null", None))
assert len(out) == 3 and out[0] is True and out[1] is False and out[2] is None, out
=== END AC generator-core-streams ===

=== AC generator-core-lazy ===
Intent: Earlier outputs arrive before an error, and closing the stream stops later evaluation.

import sys

sys.path.insert(0, ".")
from jqlib import interp

calls = []


class Boom(Exception):
    pass


def boom(value):
    calls.append(value)
    raise Boom()
    yield


interp.register("_probe_boom", 0, boom)

stream = interp.run("7, _probe_boom", None)
assert next(stream) == 7
assert calls == [], calls
try:
    next(stream)
except Boom:
    pass
else:
    raise AssertionError("the raised error was not delivered")

calls.clear()
stream = interp.run("7, _probe_boom", None)
assert next(stream) == 7
stream.close()
assert calls == [], calls
=== END AC generator-core-lazy ===

=== AC generator-core-registry ===
Intent: A registered builtin with one filter argument is called by name and arity.

import sys

sys.path.insert(0, ".")
from jqlib import interp


def twice(value, f):
    for item in f(value):
        yield item
        yield item


interp.register("_probe_twice", 1, twice)
assert list(interp.run("_probe_twice(1, 2)", None)) == [1, 1, 2, 2]
assert list(interp.run("(3, 4) | _probe_twice(.)", None)) == [3, 3, 4, 4]
=== END AC generator-core-registry ===

=== AC generator-core-depth ===
Intent: A program of 3000 chained pipes compiles and evaluates without exhausting the stack.

import sys

sys.path.insert(0, ".")
from jqlib.interp import run

program = "." + " | ." * 3000
assert list(run(program, 7)) == [7]
=== END AC generator-core-depth ===

## User Acceptance

- None.

## Guardrails

- A filter is always a generator; never model one as a function returning a single value.
- Preserve output ordering, multiplicity, backtracking, and partial output before an error.
- Do not use any third-party jq implementation or a system `jq`.
