# Evidence: Block 12 · Service (block-12)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 10520
- execution id: 20261225.172046.244Z-a9f3662d

## Stories built
- Implement conditionals, error, try/catch and the ? operator. (CTL-001) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-Conditionals.md (SP 2935)
- context: ARCHITECTURE_compact.md (SP 663)

## Build directory changes
- jqi/interp.py
- tests/test_conditionals.py

## Pre-build acceptance observation
- RED: 24582db9-ef1d-580c-a828-cd1f3a049478 (FEATURE-Conditionals.md)
  intent: ctl001-try-boundaries
  return code: 1
  stdout:
    [try (1, error(2), 3) catch (. + 10)] 3
  stderr:
    jq: error: function error/1 is not defined
    
    --- drydock: values at failure ---
      program = '[try (1, error(2), 3) catch (. + 10)]'
      result = CompletedProcess(args=['./jq', '-c', '[try (1, error(2), 3) catch (. + 10)]'], returncode=3, stdout='', stderr='jq: error: function error/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "24582db9-ef1d-580c-a828-cd1f3a049478.py", line 21, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('[try (1, error(2), 3) catch (. + 10)]', 3)
- RED: dade6eb7-07e3-5a11-91c3-db8134fd7d41 (FEATURE-Conditionals.md)
  intent: ctl001-corpus-conditionals
  return code: 1
  stdout:
    selector matched 43 corpus cases
    [if empty then 1 else 2 end] 3
  stderr:
    jq: error: If is not supported yet
    
    --- drydock: values at failure ---
      program = '[if empty then 1 else 2 end]'
      result = CompletedProcess(args=['./jq', '-c', '[if empty then 1 else 2 end]'], returncode=3, stdout='', stderr='jq: error: If is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "dade6eb7-07e3-5a11-91c3-db8134fd7d41.py", line 44, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('[if empty then 1 else 2 end]', 3)

## Post-build programmatic acceptance
- PASS: 24582db9-ef1d-580c-a828-cd1f3a049478 (FEATURE-Conditionals.md)
  intent: ctl001-try-boundaries
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [try (1, error(2), 3) catch (. + 10)] 0 [1,12]
    
    [(1, error(2), 3)?] 0 [1]
    
    try error(.) catch . 0 {"a":[1,null]}
    
    [if 1, false then 2 end] 0 [2,9]
    
    5 1
  stderr:
    jq: error: number (2) (not a string)
- PASS: dade6eb7-07e3-5a11-91c3-db8134fd7d41 (FEATURE-Conditionals.md)
  intent: ctl001-corpus-conditionals
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    selector matched 43 corpus cases
    [if empty then 1 else 2 end] 0 []
    
    [if null then 1 end] 0 [5]
    
    {x: (if true then 1 else 2 end)} 0 {"x":1}
    
    [try error(null) catch .] 0 [null]
    
    [try error("x") catch . + "!"] 0 ["x!"]
    
    if 1 then 2 3
  stderr:
    jq: error: line 1: syntax error, unexpected end of program expected 'end'

## Build summary
I'll start by checking the build directory's current state and the existing implementation.Most of the interpreter already exists from earlier blocks. I'll check what conditionals, try, and error support is already present, and run the current tests.The parser and interpreter already have `If`, `Try`, and `error` nodes. Next I'll check whether the spec's acceptance checks pass against the current code, and run the conformance slice for this block.The acceptance check fails right away: `error/1` is not defined. So `if` and `try` exist, but the `error` builtins are missing. I'll look at how builtins are registered and how `Try` handles errors.Next I'll read the `If`/`Try` evaluators, the CLI error handling, and how `Try` and `?` are implemented today.There are no `If`/`Try` evaluators at all. The parser builds those nodes, but the compiler has no entries for them. I'll confirm that and check the static checker and the existing `Reduce`/`Label` handling so the new code matches the current style.Confirmed: `If` and `Try` have no compilers, and `error` is not a builtin. Before writing code, I'll check the parser's handling of `?`, the checker's rules, and whether any existing tests pin these as unsupported.The checker already walks `If`/`Try` generically, so the gap is in the compiler and the builtins. I'll read the rest of the checker, the call evaluator, and the existing `_AlternativeEval`, since it already catches `JqError` and is the closest model for `Try`.I have what I need for the design. Before writing code I'll check three things: how the parser turns a postfix `?` into a node, the `_each_then` note about explicit `next`, and the test conventions.The parser already turns postfix `?` into `Try(node, None)`, so the work is: compilers for `If` and `Try`, the two `error` builtins, and tests. I'll add the evaluators right after `_AlternativeEval`, following its style and the `_each_then` pattern for the body stream.Next I'll add the compilers and register them in the node table, plus `error/0` and `error/1` next to `select`.Now the `error` builtins, placed beside `select`:Now I'll re-run the two spec acceptance checks against the change.Both spec checks pass. Next is the corpus gate, run through the harness in the form the verification protocol requires (`--select <regex> --json`) with the story's selector.The story's corpus slice is green: 43 selected cases, 0 failed, 0 errored, exit 0. Now I'll write the project tests beside the code in `tests/test_conditionals.py`, following the conventions in `test_functions.py`. Each test runs the program and compares parsed outputs, exit codes, or raised values.Now I'll run the new test file, then the full suite.One failure, and it's in my test, not the code: `length` is a later-story builtin and isn't registered yet. I'll switch that test to an indexing expression that doesn't depend on it.The full suite is green: 936 passed, which is the 873 existing tests plus 63 new ones. I'll also re-run the broader construct slice I ran earlier, to confirm that cases which passed before still pass.Passing cases went from 21 to 65 and failures from 134 to 90. The remaining failures should come from features in later stories. One regression risk I can't rule out from the counts alone: a `%%FAIL` case that expected a compile error because `error` was undefined could now compile. I'll check the failing cases for that.All the remaining failures are from features owned by later stories: assignment, `range`, `path`, `Label`, and other builtins. The one `%%FAIL` case that fails is an `import` case, which I want to confirm is unrelated to this change.The one failing-looking `%%FAIL` case is a skip, not a fail: it's listed in `exclusions.txt`, and my filter counted anything non-pass. So nothing regressed.

Conditionals, `error`, `try`/`catch`, and `?` are implemented, and every check this block declares passes.

**What was already there:** the parser already built `If`, `Try`, and postfix `?` nodes, and the static checker accepted them. But the compiler had no entries for them, and `error/0` and `error/1` were not registered, so the spec's own acceptance check failed with `function error/1 is not defined`.

**What I changed:**
- `jqi/interp.py`:
  - `_IfEval` and `_TryEval` evaluators, in both value and path mode.
  - Compiler entries for `nodes.If` and `nodes.Try`.
  - `error/0` (raises its input, including null) and `error/1` (raises each output of its argument; the first one is what gets raised).
- `tests/test_conditionals.py` (new): 63 tests covering truthiness, `elif`/missing `else`, empty and multi-output conditions, try stopping at the first error, `?`, handler error handling, downstream errors passing through, Break/Halt never being caught, path mode, and exit codes 0/3/5.

**Verification run:**
- Spec acceptance `ctl001-try-boundaries`: pass.
- Spec acceptance `ctl001-corpus-conditionals`: pass.
- Corpus slice with the story's selector (`--select <regex> --json`): 43 pass, 0 fail, 0 error, exit 0.
- Full project suite (`pytest -q`): 936 passed (873 existing plus 63 new).
- Broader construct slice (`if |try |error|\?`): 65 pass, 90 fail, 1 skip. Every failure is from a later story's feature, such as assignment, `range`, `path`, `label`, or other builtins. No previously passing case regressed.

**Choices I made:**
- In path mode, a `catch` handler's outputs are not paths (they carry path `None`), because the handler's input is the error value, not a path. This is what the spec describes, but the exact representation was my call.
- `error(msg)` with several outputs raises the first one, as `msg | error` does.

I did not commit anything; the changes are in the working tree (`jqi/interp.py` and the new test file). `sources/` is untouched.

<blueprint-decisions>
[{"spec":"FEATURE-Conditionals.md","severity":"Low","subject":"Path-mode output of a catch handler","decision":"In path mode, outputs produced by a try handler are yielded with path None, since the handler input is the error value (an ordinary value) rather than a path. The spec says the handler input is an ordinary value but does not state the path result explicitly. Acceptable, or should handler outputs carry a path?"}]
</blueprint-decisions>

RESULT: SUCCESS

FILES CHANGED:
- jqi/interp.py
- tests/test_conditionals.py

SUMMARY:
Implemented `if`/`elif`/`else` (with missing-else identity), `try`/`catch`, postfix `?`, and `error/0` and `error/1`, in value and path mode. The parser already produced the nodes, so the work was the evaluators, their compiler registrations, and the two `error` builtins. Checks: both spec acceptance assertions pass; the story's corpus slice is 43/43 passing with the harness exit 0; full `pytest -q` is 936 passed. The broader construct slice has no regressions; its remaining failures belong to later stories.

BLOCKERS:
- None.
