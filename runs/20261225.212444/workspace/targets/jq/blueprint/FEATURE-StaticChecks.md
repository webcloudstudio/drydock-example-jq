# FEATURE: Static Checks

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Resolve names, reject static errors and provide the compiled program and builtin registry. |

## Purpose

Turn the syntax tree into a compiled program following the node interface in `ARCHITECTURE.md`,
and reject static errors with exit `3` before any input is read.

## Interfaces

`jqi.compiler.compile_program(source: str)` returns a compiled program with `run(value)`, or
raises `jqi.errors.CompileError`.

`jqi.builtins.registry` holds builtins keyed by name and arity. Later stories extend it.

| Operation | Behavior |
|-----------|----------|
| `register_native(name, arity, impl)` | Add a Python implementation. |
| `define_jq(source)` | Add one or more `def` definitions written in jq. |
| `lookup(name, arity)` | Return the entry, or `None`. |
| `signatures()` | Return the registered `(name, arity)` pairs. |

A native `impl` is called with the input value, the environment and the argument closures, and
returns a generator. Builtins written in jq resolve names among builtins only, never among user
definitions. A user definition shadows a builtin of the same name and arity. The registry also
holds names of global variables for the stories that provide them.

A construct whose evaluation belongs to a later story still has its names resolved here.

## Resolution Rules

- Variables, functions and labels are separate lexical namespaces.
- Functions are identified by name and arity.
- A function sees itself, its parameters and definitions made before it. A redefinition affects
  only later references.
- A filter parameter `f` is a zero-arity function. A `$x` parameter binds both `$x` and `x`.
- An `as` pattern binds its variables for the body only. All variables of all `?//` alternatives
  are in scope in the body.
- An undefined `$name`, `name/arity` or `break $label` exits `3`.
- An unknown `@format` name is not a compile error.

## Object Keys

A computed key `(expr)`, in construction or in a destructuring pattern, is rejected when it folds
to a constant that is not a string.

- Constants are literals, `true`, `false`, `null`, `[]`, `{}` and binary arithmetic or comparison
  of constants. Parentheses keep constness.
- A constant operation that would fail, such as `1/0`, is not folded. It compiles and remains a
  catchable runtime error.
- Unary minus, interpolated strings and calls are not constants.

## Programmatic Acceptance

=== AC static-slice ===
Intent: The corpus static error cases, covering bad keys, bad patterns, an undefined variable and
an undefined label, are rejected at compile time.
Suite: scoped

import json
import os
import subprocess
import sys

SELECT = r"^(\{\(0\)|\{1\+2|\{non_const|\. as \$foo \||\. as (\[\]|\{\}) \||\. as \{\(true\))"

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
=== END AC static-slice ===

=== AC static-errors ===
Intent: Undefined names and labels, scope leaks and constant non-string keys exit 3 before any output.

import subprocess

programs = [
    "$nope",
    "nosuchfn",
    "nosuchfn(1)",
    "def f: 1; f(2)",
    "break $out",
    "label $a | break $b",
    "def f: g; def g: 1; f",
    "def f(x): x; x",
    "(1 as $x | $x), $x",
    "{(1):2}",
    "{(null):1}",
    "{(1+1):1}",
    ". as {(1):$a} | $a",
]
for program in programs:
    result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True)
    print(program, result.returncode, result.stderr)
    assert result.returncode == 3, (program, result.returncode)
    assert result.stdout == ""
=== END AC static-errors ===

=== AC static-valid ===
Intent: Legal scoping, recursion, labels, patterns and non-foldable keys compile.

import sys

sys.path.insert(0, ".")
from jqi.compiler import compile_program

programs = [
    "def f: f; 1",
    "def f($a): $a + a; 1",
    "def f: 1; def g: f; def f: 2; g, f",
    "def f(g): g; f(.)",
    "1 as $x | $x",
    "1 as $a | {$a}",
    "label $out | break $out",
    "reduce . as $x (0; . + $x)",
    "foreach . as $x (0; .; $x)",
    ". as [$a] ?// {b: $b} | $a, $b",
    "{(1/0): 1}",
    '{("a" + "b"): 1}',
    "{(.): 1}",
]
for program in programs:
    compile_program(program)
    print("compiled", program)
=== END AC static-valid ===

=== AC static-registry ===
Intent: Builtins added to the registry, native or written in jq, resolve by name and arity.

import sys

sys.path.insert(0, ".")
from jqi.builtins import registry
from jqi.compiler import compile_program
from jqi.errors import CompileError


def rejected(program):
    try:
        compile_program(program)
    except CompileError:
        return True
    return False


name = "zz_probe"
assert registry.lookup(name, 0) is None
assert rejected(name)


def impl(value, env, *args):
    yield value


registry.register_native(name, 0, impl)
assert registry.lookup(name, 0) is not None
assert (name, 0) in registry.signatures()
assert not rejected(name)
assert rejected("zz_probe(1)")

registry.define_jq("def zz_twice(f): f, f;")
assert ("zz_twice", 1) in registry.signatures()
assert not rejected("zz_twice(1)")
assert rejected("zz_twice")
=== END AC static-registry ===

## User Acceptance

- None.

## Guardrails

- A runtime failure of a constant expression is never reported as a compile error.
- Compile failures exit `3`, never `5`.
- Do not edit any file under `sources/`.
