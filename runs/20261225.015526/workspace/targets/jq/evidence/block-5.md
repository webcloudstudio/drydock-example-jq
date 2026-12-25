# Evidence: Block 5 · Service (block-5)

- block type: block
- date: 2026-12-24
- resulting state: closed/verified
- story points (combined assembled cost): 9465
- execution id: 20261225.024920.349Z-0e1c0a0a

## Stories built
- Evaluate identity, literals, pipe, comma, empty and array collection as generators. (CORE-001) [story]

## Acceptance tooling authorization
- FEATURE-GeneratorCore.md#071d2f89-be32-5f5d-9ebf-c9a30a596c26: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-GeneratorCore.md#1cac6c34-ecc4-5c9c-aca0-794cfb3ef716: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-GeneratorCore.md (SP 1599)
- context: ARCHITECTURE_compact.md (SP 915)

## Build directory changes
- jqi/builtins/__init__.py
- jqi/builtins/core.py
- jqi/builtins/registry.py
- jqi/compiler.py
- jqi/errors.py
- jqi/ops/__init__.py
- jqi/ops/arithmetic.py
- tests/test_compiler.py

## Pre-build acceptance observation
- RED: 071d2f89-be32-5f5d-9ebf-c9a30a596c26 (FEATURE-GeneratorCore.md)
  intent: Identity, literals, pipe, comma, empty, collection and negation yield the right number and order of outputs, including nested multiplication of streams.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "071d2f89-be32-5f5d-9ebf-c9a30a596c26.py", line 2, in <module>
        from jqi.compiler import compile_program
    ModuleNotFoundError: No module named 'jqi.compiler'
- RED: 1cac6c34-ecc4-5c9c-aca0-794cfb3ef716 (FEATURE-GeneratorCore.md)
  intent: Unknown names fail at compile time, and a runtime error arrives only after the earlier outputs were delivered.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "1cac6c34-ecc4-5c9c-aca0-794cfb3ef716.py", line 1, in <module>
        from jqi.compiler import compile_program
    ModuleNotFoundError: No module named 'jqi.compiler'

## Post-build programmatic acceptance
- PASS: 071d2f89-be32-5f5d-9ebf-c9a30a596c26 (FEATURE-GeneratorCore.md)
  intent: Identity, literals, pipe, comma, empty, collection and negation yield the right number and order of outputs, including nested multiplication of streams.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 1cac6c34-ecc4-5c9c-aca0-794cfb3ef716 (FEATURE-GeneratorCore.md)
  intent: Unknown names fail at compile time, and a runtime error arrives only after the earlier outputs were delivered.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
Existing suite is green (414 passed). I'll add the error types, the builtin registry, the ops module, and the compiler, then tests.I imported the AST from a module that doesn't exist; the nodes live in `jqi.parser`. Fixing that.Now I'll run the two declared acceptance criteria verbatim from the spec, from the application root, using the project venv.Both declared criteria pass. Now the project test suite, written beside the code and checking observed values.Two of the tests I just wrote are wrong: `*` is a binary operator that no story in this block implements, so that test would raise `CompileError`. I'll remove it and tidy the duplicate import.Three failures, all in my test code rather than the implementation:

1. I passed Python `int` `4` as input; jq numbers are floats, so the test should use `4.0`.
2. `(1, 2) | (., -.)` never negates a string, so nothing raises. I need a string in the stream.
3. `- | -` is not valid syntax (a bare unary minus has no operand), so the test should use `- - .`.The suite is green at 495 passed. The "changed on disk" note is from my own edit script just before, so that is expected. I'll re-run the two declared criteria and check the tree for stray files.RESULT: SUCCESS

FILES CHANGED:
- jqi/errors.py
- jqi/compiler.py
- jqi/builtins/__init__.py
- jqi/builtins/registry.py
- jqi/builtins/core.py
- jqi/ops/__init__.py
- jqi/ops/arithmetic.py
- tests/test_compiler.py

SUMMARY:
The generator core is in place. `compile_program(source)` parses and compiles once, then returns `program(value)`, which yields outputs lazily. Identity, literals, pipe, comma, `empty`, `[q]`/`[]` collection, unary minus, and calls to registered builtins compile to values/paths closures. Unknown names and arities, unbound variables, unimplemented node types, and modules with imports raise `CompileError`. Negating a non-number raises `JqError`, and outputs yielded before a later error are delivered first.

Checks run in the build directory:
- The two declared criteria (`core-streams`, `core-errors`) pass. I ran them verbatim from `/tmp` with `PYTHONPATH` set to the application root, using `.venv/bin/python`.
- `.venv/bin/python -m pytest -q`: 495 passed, including 81 new tests in `tests/test_compiler.py`. The existing 414 tests still pass.
- I did not run the conformance harness. This block has no root `jq` executable; that belongs to the CLI stories, and HARN-002 covers the corpus slice.
- `sources/` is untouched, and nothing was committed.

Choices I made, for you to redirect if needed:
- **Builtin impl shape:** an object with `values(args, value, env)` and an optional `paths(args, value, path, env)`. Arguments arrive as compiled `Filter`s. When `paths` is absent, path mode yields `(output, None)`.
- **Default path mode:** non-path constructs yield `(output, None)`. Pipe and comma thread paths properly, so PATH-001 can extend this.
- **Error value:** `JqError.value` holds the message string for negation errors, matching jq's `error(msg)` behavior.
- **Control signals:** `BreakSignal(label)` and `HaltSignal(status)` are defined but not yet raised, since `label` and `halt` are later stories.
- **Environment:** an immutable `MappingProxyType`, empty for now because nothing binds names yet.

<blueprint-decisions>
[{"spec":"FEATURE-GeneratorCore.md","severity":"Low","subject":"Builtin implementation shape","decision":"The spec says impl follows the filter closure contract but does not define its form. I made impl an object with values(args, value, env) and an optional paths(args, value, path, env), with args as compiled Filters. Path mode defaults to (output, None) when paths is absent. Acceptable, or should the shape change on replan?"}]
</blueprint-decisions>
