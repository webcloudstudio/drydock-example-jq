# Evidence: Block 6 · Service (block-6)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 11843
- execution id: 20261225.163608.330Z-0c00fdc1

## Stories built
- Evaluate the generator core: identity, literals, pipe, comma, empty, indexing, slicing, iteration and recursive descent. (EVAL-001) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-EvalCore.md (SP 4024)
- context: ARCHITECTURE_compact.md (SP 663)

## Build directory changes
- jqi/interp.py
- tests/test_interp.py

## Pre-build acceptance observation
- RED: df39994a-0d3f-5d7e-a241-f11e0e66066d (FEATURE-EvalCore.md)
  intent: Pipe, comma, empty, indexing, iteration and recursive descent yield the ordered streams jq defines, with the key expression as the outer loop.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "df39994a-0d3f-5d7e-a241-f11e0e66066d.py", line 5, in <module>
        from jqi.interp import compile_program
    ModuleNotFoundError: No module named 'jqi.interp'
- RED: f07487cd-e057-5f62-aa24-d1baef3e03fb (FEATURE-EvalCore.md)
  intent: Slices handle omitted, negative and fractional bounds on arrays and strings.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "f07487cd-e057-5f62-aa24-d1baef3e03fb.py", line 5, in <module>
        from jqi.interp import compile_program
    ModuleNotFoundError: No module named 'jqi.interp'
- RED: 50f6eaf0-ffd8-5ffd-840c-5a6f57cca701 (FEATURE-EvalCore.md)
  intent: Outputs are produced on demand, a later failure surfaces only when reached, and wrong-type access raises JqError.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "50f6eaf0-ffd8-5ffd-840c-5a6f57cca701.py", line 5, in <module>
        from jqi.interp import CompileError, JqError, compile_program, error_value
    ModuleNotFoundError: No module named 'jqi.interp'
- RED: 05b0a76b-315c-500b-8acc-b10e185cb500 (FEATURE-EvalCore.md)
  intent: Path mode reports the path of each access and marks computed values as not being paths.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "05b0a76b-315c-500b-8acc-b10e185cb500.py", line 5, in <module>
        from jqi.interp import compile_program
    ModuleNotFoundError: No module named 'jqi.interp'
- RED: 7d133f2c-1d19-5971-88b3-ad08cd7b9bad (FEATURE-EvalCore.md)
  intent: A registered builtin compiles by name and arity, and receives its argument as a filter.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "7d133f2c-1d19-5971-88b3-ad08cd7b9bad.py", line 5, in <module>
        from jqi.interp import compile_program, register_builtin
    ModuleNotFoundError: No module named 'jqi.interp'

## Post-build programmatic acceptance
- PASS: df39994a-0d3f-5d7e-a241-f11e0e66066d (FEATURE-EvalCore.md)
  intent: Pipe, comma, empty, indexing, iteration and recursive descent yield the ordered streams jq defines, with the key expression as the outer loop.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    . -> [{'k': [1]}]
    .a, empty, .b -> [1, 2]
    .[] | .n -> [1, 2]
    .[4,2] -> [14, 12]
    .m[][.k[]] -> [1, 3, 2, 4]
    .xs[.i] -> [2]
    .. | .a? -> [1]
    .[]? -> []
    .a.b -> [None]
- PASS: f07487cd-e057-5f62-aa24-d1baef3e03fb (FEATURE-EvalCore.md)
  intent: Slices handle omitted, negative and fractional bounds on arrays and strings.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    .[2:4] -> [[2, 3]]
    .[2:4] -> ['cd']
    .[:3] -> [[0, 1, 2]]
    .[1.5:3.5] -> [[1, 2, 3]]
    .xs[.i:] -> [[8, 9]]
    .[3:2] -> [[]]
- PASS: 50f6eaf0-ffd8-5ffd-840c-5a6f57cca701 (FEATURE-EvalCore.md)
  intent: Outputs are produced on demand, a later failure surfaces only when reached, and wrong-type access raises JqError.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    error value: Cannot index number with string ("a")
- PASS: 05b0a76b-315c-500b-8acc-b10e185cb500 (FEATURE-EvalCore.md)
  intent: Path mode reports the path of each access and marks computed values as not being paths.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    .a[0].b -> [['a', 0, 'b']]
    .[] -> [['x'], ['y']]
    .a, .b | .c -> [['a', 'c'], ['b', 'c']]
    1 -> [None]
- PASS: 7d133f2c-1d19-5971-88b3-ad08cd7b9bad (FEATURE-EvalCore.md)
  intent: A registered builtin compiles by name and arity, and receives its argument as a filter.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
I'll start by checking what's already in the build directory.The evaluator module `jqi/interp.py` doesn't exist yet. Next I'll read the existing modules it has to build on.The parser, checks and value model are already in place. The next step is the exact error text and index edge cases in the staged corpus, plus the lexer's literal values and the test style.The corpus messages match the spec's formats. Next I'll check the `indices` expectations, which set the array-in-array key behaviour.I have what I need. Key findings:

- The corpus error texts match the spec's formats.
- `indices` with no match returns `[]`, not `null`.
- `jqi/interp.py` doesn't exist, and the `jq` launcher still exits 2 because the CLI is a later block. So the conformance harness can't run end to end yet. I'll verify this story through its acceptance assertions and pytest, and use a scratch script for corpus cases.

Writing the evaluator module now.Module written. Before the test suite, I'll run a quick smoke check of the declared assertions so I catch import or logic errors early.The smoke check matches the declared outputs and the existing 431 tests still pass. Next is the test file. It mirrors the four declared assertions and adds behaviour tests that read back return values and `JqError` values.Re-reading the test file, I spotted several assertions I wrote badly. Some use `or True`, which passes no matter what, and a few expectations are wrong or use syntax this story doesn't parse (`nan`, `-1.5`, `{}`, `.[:]`). I'll fix each one so every check reads back a real value.Next, the lazy path-iterator test. As written, it expected an error that never comes, so I'm replacing it with a real laziness check.Most of the 13 failures come from my tests, not the evaluator. Negative literals (`-1`) and `nan` parse to `Neg` and `Call("nan")`, which are outside this story's node set. Unary minus and `nan` belong to later stories. I'll move those values into the input, which is how this story can exercise negative and NaN keys.I introduced a bug in that edit: the parametrize table calls `nan_value()` before it's defined. I'll inline `float("nan")` and drop the helper. I'll also remove a stray `None` argument I left in the subarray test.All 122 evaluator tests pass. Next I want to check the implementation against the real corpus, not just my own expectations. I'll read the harness's parsing API first so I can drive it in-process from a scratch script outside `sources/`.The harness exposes `parse_corpus`, `Case`, and `outputs_match`. I'll write a scratch checker in `/tmp`, outside the repo, that runs every corpus case the evaluator can compile and compares outputs. It will categorise unsupported constructs separately, so only real mismatches show up as failures.Most of the "BAD" compile failures are calls to builtins this story doesn't provide (`abs`, `range`, `map`, `error`). That's expected, not a defect. I'll separate those from real compile failures and also check for mismatches among the cases that do run.The corpus check reports zero mismatches, zero runtime errors, and zero crashes on the cases this story can compile. The remaining 9 "BAD" cases are `import`/`include` directives, which the static checks reject by design and which the spec excludes. Next I'll run the full project suite and confirm `sources/` is untouched.The suite is green at 553 passing (431 existing + 122 new), and the only working-tree changes are my two new files. `sources/` has zero diff. One test line runs past the project's line length, so I'll tidy it.Block 6 (EVAL-001, the evaluator core) is implemented in `jqi/interp.py`, with 122 new tests in `tests/test_interp.py`. The full suite passes (553 tests: 431 existing plus 122 new). The conformance harness has not been run, because the `jq` CLI is a later block and still exits 2.

**What's there**
- `compile_program` runs the parser, the static checks against the builtin registry, then compiles to lazy generator evaluators.
- Each node has a value mode (`values`) and a path mode (`paths`). Path mode gives `None` for computed values.
- Covered: identity, literals, pipe, comma, indexing, slicing, iteration, `?` forms, recursive descent (explicit stack), and the builtins `empty/0` and `recurse/0`.
- `register_builtin` and `register_node` provide the registries. `JqError`, `Break`, and `Halt` are defined as specified.

**Verification**
- The four declared acceptance assertions are mirrored in the test file and pass. I haven't run them through Drydock's own runner.
- The scratch checker ran the staged `jq.test` corpus in-process. Among the cases this story can compile, there were 20 matches, 0 mismatches, 0 runtime errors, and 0 crashes. Most of the remaining cases call builtins outside this story (`range`, `map`, `error`, and so on). The nine `import`/`include` cases are rejected by the static checks by design.
- `sources/` has zero diff.

**Choices I made where the spec left room**
- `?` suppresses only the failure of the access itself, not errors raised while evaluating the key or target expression. This follows "suppress the error of that access only" literally. Real jq also suppresses those; say if you want that.
- `..` in path mode on a non-path value yields only the input, since its child iteration would be suppressed by `?`.
- An array key with no match returns `[]`, matching the corpus `indices` cases. An empty array key also returns `[]`.
- Path components keep the key as evaluated (a number stays a number).
- Node kinds not yet implemented (`Neg`, `Try`, `Array`, `Object`, `Bind`, …) fail with `CompileError`, not at run time.
- `empty` and `recurse` live in `interp.py` for now, not in `jqi.builtins`.

**Not verified**
- The conformance harness can't run until the CLI (`jqi.command`) exists. Until then, the `--select` criteria and the full-corpus run can't be checked end to end.

RESULT: SUCCESS

FILES CHANGED:
- jqi/interp.py
- tests/test_interp.py

SUMMARY:
Implemented the generator evaluator core (EVAL-001) in `jqi/interp.py`: compile_program, Program.run/paths, value and path modes for the story's nodes, the builtin and node registries, and Context/Break/Halt/error_value. Added 122 tests in `tests/test_interp.py` that mirror the four declared acceptance assertions and cover indexing, slicing, iteration, recursion, path mode, laziness, and registries. Full suite: 553 passed. In-process corpus check: 20 matched, 0 mismatched among compilable cases. The conformance harness was not run because the CLI is a later block.

<blueprint-decisions>
[{"spec":"FEATURE-EvalCore.md","severity":"Material","subject":"Scope of `?` suppression","decision":"Suppressed only the failure of the access itself (the key applied to one target value), not errors raised while evaluating the key or target expression. The spec's wording 'suppress the error of that access only' supports this. Real jq wraps the whole term, so it also suppresses upstream errors. Is the literal reading acceptable, or should upstream errors be suppressed too?"},{"spec":"FEATURE-EvalCore.md","severity":"Low","subject":"Recursive descent on a non-path value in path mode","decision":"`..` yields only the input with path None, because its child iteration is `.[]?` and the suppressed error ends it. Revisit if a later story needs children of non-path values."},{"spec":"FEATURE-EvalCore.md","severity":"Low","subject":"Array-by-array index with no match or empty key","decision":"Returns [] (not null), matching the corpus `indices` cases. An empty key also returns []."}]
</blueprint-decisions>

FAILURE_SUMMARY: not applicable
FAILURE_DETAIL: not applicable
