---
drydock_blueprint_id: 59f2146a-a29e-402e-aadf-6d606cca82b9
drydock_core_id: 59f2146a-a29e-402e-aadf-6d606cca82b9
---
# FEATURE: Evaluator Core

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Generator evaluator core with value and path modes, indexing, slicing, iteration, recursive descent and the builtin registry. |
| Depends On  | ARCHITECTURE.md, FEATURE-JsonValues.md, FEATURE-Parser.md, FEATURE-StaticChecks.md |
| Provides    | jqi.interp.compile_program, jqi.interp.register_builtin |
| Phase       | 1 |

## Purpose

Turn a checked AST into lazy Python generator closures. Every later language feature is added on top of this core.

## Public Interface (`jqi.interp`)

| Name | Contract |
|---|---|
| `compile_program(source)` | Parses, runs the static checks with the builtin registry, and compiles. Returns a `Program`. Any lexical, syntax or static failure raises `CompileError`. |
| `Program.run(value, context=None)` | Lazy iterator of output values, in order. |
| `Program.paths(value, context=None)` | Lazy iterator of `(path, value)` pairs. `path` is a list of string, number or slice-object components, or `None` when the output is not a path. |
| `register_builtin(name, arity, fn, path_fn=None)` | Registers a native builtin under `(name, arity)`. |
| `register_node(node_kind, compiler)` | Registers the evaluator for a parser node kind, so later stories add nodes without rewriting the core. |
| `Context(inputs=None, err=None, env=None)` | Runtime context: `inputs` is the remaining-input iterator, `err` the diagnostic text sink, `env` the environment mapping. |
| `JqError` | The runtime error type of `jqi.values`, re-exported. |
| `error_value(exc)` | Returns the jq value carried by a `JqError`. For a built-in failure it is the message string. |
| `CompileError` | Compile failure. |
| `Break` | Control signal for `label`/`break`. Not a `JqError`. |
| `Halt(code, message=None)` | Control signal carrying the exit status (`.code`) and the raw text for stderr (`.message`). Not a `JqError`. |

### Builtin calling convention

- `fn(value, args, context)` returns an iterator of outputs.
- Each element of `args` is a filter bound to the caller's lexical environment. `arg.values(value)` yields values and `arg.paths(value, path)` yields `(path, value)` pairs.
- `path_fn(value, path, args, context)` yields `(path, value)` pairs. A builtin without `path_fn` yields its outputs with `path = None` in path mode.

## Evaluation Model

- Each compiled node has two modes. The value mode takes an input and a lexical environment and yields outputs. The path mode also takes the current path and yields `(path, value)` pairs.
- Every node added by a later story implements both modes.
- Evaluation is lazy. A consumer that stops early never evaluates later outputs and never sees their errors.
- `JqError` is the only error that error handling may catch. `Break` and `Halt` pass through it.
- The builtin registry is what `compile_program` hands to the static checks, so a registered name compiles and an unregistered one does not.

## Behavior

### Nodes of this story

Identity, literals (numbers, plain strings, `true`, `false`, `null`), pipe, comma, parentheses, field access, `.[K]`, `.[S:E]`, `.[]`, their `?` forms, recursive descent `..`, and the builtins `empty/0` and `recurse/0`.

### Order of evaluation

- `A, B`: all outputs of `A`, then all outputs of `B`.
- `A | B`: `B` runs once for each output of `A`.
- `E[K]`: `K` is evaluated against the original input and is the outer loop; `E` is the inner loop.
- `E[S:F]`: `S` is the outermost loop, then `F`, then `E`. `S` and `F` see the original input.

### Indexing

| Input | Key | Result |
|---|---|---|
| object | string | the member, or `null` |
| array | number | truncated toward zero; negative counts from the end; out of range or NaN gives `null` |
| array | array | the start indices where the key occurs as a contiguous subarray |
| null | string, number or slice object | `null` |
| array or string | slice object `{start, end}` | the slice |
| any other pair | | `JqError` |

Error messages follow `sources/jq.test`:

- `Cannot index <type> with string ("<key>")`
- `Cannot index <type> with number (<n>)`, including for a string input such as `.[1.5]`
- `Cannot iterate over <type> (<value>)`

The value text uses the truncation rule jq applies in messages (see `sources/jq.test`, the "very-long" cases). Use the helper in `jqi.values` where it provides one.

### Slicing

- A `null` or absent bound means the start or the end.
- The start rounds down and the end rounds up. A NaN start is `0`; a NaN end is the length.
- A negative bound adds the length. Both bounds are then clamped to the length range, and an end before the start gives an empty result.
- String slices count codepoints.
- A non-numeric bound raises `JqError`.

### Optional forms

`.a?`, `.[K]?`, `.[]?` and `.[S:F]?` suppress the error of that access only.

### Recursive descent

`..` yields the input, then each child recursively, in pre-order. Traverse with an explicit stack so that deeply nested data does not exhaust Python recursion.

### Path mode

- Identity keeps the path. Access, slice and iteration append a component. A slice component is the object `{"start": s, "end": e}`.
- Pipe and comma thread paths through. Keys and bounds are evaluated by value.
- A literal or other computed value yields `path = None`.
- Accessing or iterating a value whose path is `None` raises `JqError` with `Invalid path expression near attempt to access element <key> of <value>` or `Invalid path expression near attempt to iterate through <value>`.

## Programmatic Acceptance

=== AC eval-core-streams ===
Intent: Pipe, comma, empty, indexing, iteration and recursive descent yield the ordered streams jq defines, with the key expression as the outer loop.

import json
import sys

sys.path.insert(0, ".")
from jqi.interp import compile_program
from jqi.jsonio import dumps, parse_stream


def run(program, value):
    doc = next(iter(parse_stream(json.dumps(value))))
    out = [json.loads(dumps(v)) for v in compile_program(program).run(doc)]
    print(program, "->", out)
    return out


assert run(".", {"k": [1]}) == [{"k": [1]}]
assert run(".a, empty, .b", {"a": 1, "b": 2}) == [1, 2]
assert run(".[] | .n", [{"n": 1}, {"n": 2}]) == [1, 2]
assert run(".[4,2]", [10, 11, 12, 13, 14]) == [14, 12]
assert run(".m[][.k[]]", {"m": [[1, 2], [3, 4]], "k": [0, 1]}) == [1, 3, 2, 4]
assert run(".xs[.i]", {"xs": [1, 2, 3], "i": -2}) == [2]
assert run(".. | .a?", [[{"a": 1}]]) == [1]
assert run(".[]?", 5) == []
assert run(".a.b", None) == [None]
=== END AC eval-core-streams ===

=== AC eval-core-slices ===
Intent: Slices handle omitted, negative and fractional bounds on arrays and strings.

import json
import sys

sys.path.insert(0, ".")
from jqi.interp import compile_program
from jqi.jsonio import dumps, parse_stream


def run(program, value):
    doc = next(iter(parse_stream(json.dumps(value))))
    out = [json.loads(dumps(v)) for v in compile_program(program).run(doc)]
    print(program, "->", out)
    return out


items = list(range(10))
text = "abcdefghi"
assert run(".[2:4]", items) == [items[2:4]]
assert run(".[2:4]", text) == [text[2:4]]
assert run(".[:3]", items) == [items[:3]]
assert run(".[1.5:3.5]", items) == [items[1:4]]
assert run(".xs[.i:]", {"xs": items, "i": -2}) == [items[-2:]]
assert run(".[3:2]", items) == [[]]
=== END AC eval-core-slices ===

=== AC eval-core-lazy-errors ===
Intent: Outputs are produced on demand, a later failure surfaces only when reached, and wrong-type access raises JqError.

import json
import sys

sys.path.insert(0, ".")
from jqi.interp import CompileError, JqError, compile_program, error_value
from jqi.jsonio import dumps, parse_stream


def doc(value):
    return next(iter(parse_stream(json.dumps(value))))


stream = iter(compile_program("1, .a").run(doc(5)))
assert json.loads(dumps(next(stream))) == 1
try:
    next(stream)
except JqError as exc:
    print("error value:", error_value(exc))
    assert isinstance(error_value(exc), str)
else:
    raise AssertionError("indexing a number did not raise")

for program, value in ((".[]", 123), (".[1.5]", "foobar"), (".a", [1])):
    try:
        list(compile_program(program).run(doc(value)))
    except JqError:
        continue
    raise AssertionError(program)

try:
    compile_program("no_such_function_here")
except CompileError:
    pass
else:
    raise AssertionError("undefined function compiled")
=== END AC eval-core-lazy-errors ===

=== AC eval-core-path-mode ===
Intent: Path mode reports the path of each access and marks computed values as not being paths.

import json
import sys

sys.path.insert(0, ".")
from jqi.interp import compile_program
from jqi.jsonio import dumps, parse_stream


def paths(program, value):
    doc = next(iter(parse_stream(json.dumps(value))))
    out = []
    for path, _ in compile_program(program).paths(doc):
        out.append(None if path is None else json.loads(dumps(path)))
    print(program, "->", out)
    return out


assert paths(".a[0].b", None) == [["a", 0, "b"]]
assert paths(".[]", {"x": 1, "y": 2}) == [["x"], ["y"]]
assert paths(".a, .b | .c", {}) == [["a", "c"], ["b", "c"]]
assert paths("1", {}) == [None]
=== END AC eval-core-path-mode ===

=== AC eval-core-registry ===
Intent: A registered builtin compiles by name and arity, and receives its argument as a filter.

import json
import sys

sys.path.insert(0, ".")
from jqi.interp import compile_program, register_builtin
from jqi.jsonio import dumps, parse_stream


def twice(value, args, context):
    yield value
    yield value


def each(value, args, context):
    yield from args[0].values(value)


register_builtin("probe_twice", 0, twice)
register_builtin("probe_each", 1, each)


def run(program, value):
    doc = next(iter(parse_stream(json.dumps(value))))
    return [json.loads(dumps(v)) for v in compile_program(program).run(doc)]


assert run("probe_twice", 7) == [7, 7]
assert run("probe_each(.a, .b)", {"a": 1, "b": 2}) == [1, 2]
=== END AC eval-core-registry ===

## User Acceptance

- None.

## Guardrails

- A filter is never implemented as a function that returns a single value or an eagerly built list of its whole stream.
- Error handling catches `JqError` only, never `Break` or `Halt`.
- Use only the Python standard library and no third-party jq implementation or system `jq`.
- Do not modify any file under `sources/`.
