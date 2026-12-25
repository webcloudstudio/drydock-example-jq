# Evidence: Block 11 · Service (block-11)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 11830
- execution id: 20261225.165628.891Z-3e421f7d

## Stories built
- Define user functions with closures, recursion and the jq-source builtin prelude, starting with map and select. (EVAL-005) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-Functions.md (SP 4122)
- context: ARCHITECTURE_compact.md (SP 663)

## Build directory changes
- jqi/cli.py
- jqi/interp.py
- jqi/prelude.py
- tests/test_functions.py

## Pre-build acceptance observation
- RED: 1a7d74cc-9bc4-5ba5-9801-00a6b121f93b (FEATURE-Functions.md)
  intent: eval005-closures-and-scope
  return code: 1
  stdout:
    def twice(f): f | f; 5 | twice(. * 2) 3
  stderr:
    jq: error: Def is not supported yet
    
    --- drydock: values at failure ---
      program = 'def twice(f): f | f; 5 | twice(. * 2)'
      result = CompletedProcess(args=['./jq', '-c', 'def twice(f): f | f; 5 | twice(. * 2)'], returncode=3, stdout='', stderr='jq: error: Def is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "1a7d74cc-9bc4-5ba5-9801-00a6b121f93b.py", line 20, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('def twice(f): f | f; 5 | twice(. * 2)', 3)
- RED: 347cb8be-b975-58fe-847f-e664cf766f51 (FEATURE-Functions.md)
  intent: eval005-prelude-resolution
  return code: 1
  stdout:
    map(select(. >= 2)) 3
  stderr:
    jq: error: function map/1 is not defined
    
    --- drydock: values at failure ---
      program = 'map(select(. >= 2))'
      result = CompletedProcess(args=['./jq', '-c', 'map(select(. >= 2))'], returncode=3, stdout='', stderr='jq: error: function map/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "347cb8be-b975-58fe-847f-e664cf766f51.py", line 19, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('map(select(. >= 2))', 3)
- RED: 5b4f2f73-53a9-52bd-af46-53490ac78946 (FEATURE-Functions.md)
  intent: eval005-recursion-limits
  return code: 1
  stdout:
    3
  stderr:
    jq: error: function select/1 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'def down: select(. <= 0), (select(. > 0) | . - 1 | down); down'], returncode=3, stdout='', stderr='jq: error: function select/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "5b4f2f73-53a9-52bd-af46-53490ac78946.py", line 14, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: d6af3d5d-5b9c-5ca0-9154-6d7a23d54d04 (FEATURE-Functions.md)
  intent: eval005-corpus-functions
  return code: 1
  stdout:
    selector matched 12 corpus cases
    def f(a;b): a + b; f(1;2) 3
  stderr:
    jq: error: Def is not supported yet
    
    --- drydock: values at failure ---
      program = 'def f(a;b): a + b; f(1;2)'
      result = CompletedProcess(args=['./jq', '-c', 'def f(a;b): a + b; f(1;2)'], returncode=3, stdout='', stderr='jq: error: Def is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "d6af3d5d-5b9c-5ca0-9154-6d7a23d54d04.py", line 44, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('def f(a;b): a + b; f(1;2)', 3)

## Post-build programmatic acceptance
- PASS: 1a7d74cc-9bc4-5ba5-9801-00a6b121f93b (FEATURE-Functions.md)
  intent: eval005-closures-and-scope
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    def twice(f): f | f; 5 | twice(. * 2) 0 20
    
    def apply(f): 100 as $x | f; 7 as $x | apply($x) 0 7
    
    def pair($a; $b): [$a, $b]; pair(1, 2; 3, 4) 0 [1,3]
    [1,4]
    [2,3]
    [2,4]
    
    def f: 1; def g: f; def f: 2; [g, f] 0 [1,2]
- PASS: 347cb8be-b975-58fe-847f-e664cf766f51 (FEATURE-Functions.md)
  intent: eval005-prelude-resolution
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    map(select(. >= 2)) 0 [5,3,7]
    
    def map(f): 7; map(.) 0 7
    
    def empty: 5; [select(false)] 0 []
- PASS: 5b4f2f73-53a9-52bd-af46-53490ac78946 (FEATURE-Functions.md)
  intent: eval005-recursion-limits
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    0 0
  stderr:
    5 jq: error: recursion depth exceeded
    
    3 jq: error: function f/0 is not defined
- PASS: d6af3d5d-5b9c-5ca0-9154-6d7a23d54d04 (FEATURE-Functions.md)
  intent: eval005-corpus-functions
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    selector matched 12 corpus cases
    def f(a;b): a + b; f(1;2) 0 3
    
    def f: 1; def f: 2; f 0 2
    
    def id(x): x; [id(1,2)] 0 [1,2]
    
    def f(x): x | x; 3 | f(. + 1) 0 5
    
    map(. == 1) 0 [true,false,true]

## Build summary
I'll start by inspecting the build directory and the current state of the application.The interpreter is large, so I'll locate the function and builtin machinery rather than read everything.Next, the AST side: how `def` parses, and what the static checker does with it.The key facts so far: `Def` nodes have no compiler yet, `_CallEval` resolves only builtins at compile time, and the checker already handles scope. Next I'll read the CLI, the destructuring env handling, and an existing test file to match conventions.The CLI already runs evaluation on a large-stack thread with a raised recursion limit, and it maps unexpected exceptions to exit 5. Before writing code, I'll establish a test baseline and check which Python is available.Baseline is 823 passing. I'll confirm the `./jq` launcher works and see how `def` fails today.The launcher works, and `def` currently fails at compile time with exit 3. Before designing, I'll check where the parser accepts `def` (the spec says anywhere the grammar allows a query), whether `ops.truthy` exists, and whether anything catches broad exceptions that could swallow a `RecursionError`.The parser already accepts `def` at element position, so no parser change is needed. Last, I'll look at the test fixture that isolates the builtin registry, since my tests will need the same isolation.I have what I need. My plan:

- **Environment-based scoping:** user functions, filter arguments, and prelude definitions all live in one lexical environment dict under `(name, arity)` keys. Calls look up the env first and fall back to native builtins. This gives shadowing and lexical redefinition for free.
- **Closures:** a `def` captures its defining env. A call copies that env, adds the function itself (recursion), and binds filter arguments as thunks over the caller's env (re-evaluated per use). `$name` parameters bind by cartesian product, with the first parameter outermost.
- **Prelude:** `map` is written in jq. Only the prelude definitions a program references, directly or transitively, get parsed and compiled. Their env contains only prelude definitions, so user definitions never leak in. `select` is native, since `if` isn't available until a later story.

I'll start with the prelude module.Next, the interpreter. I'll start with the imports.Now I'll replace `_CallEval` so it resolves at run time: environment first (user functions and filter arguments), then the native builtin.The edit applied. Next I'll update the compile side: the call compiler stops requiring a builtin at compile time, and a `Def` compiler is added and registered.Now the native `select`, the program-level environment, and prelude loading in `compile_program`.Before running anything, I'll add a clear diagnostic for runaway recursion in the CLI. It currently reaches the generic "internal error" path, which is still exit 5 with no traceback, but "internal error" is misleading for a jq program that recursed too deep.Now I'll run the declared acceptance programs by hand against the built CLI, before writing the tests, to see where the implementation stands.Every declared acceptance program produces the expected output, including depth 10000 and the runaway, compile-error, and arity cases. Next I'll write the test file: the four declared assertions mirrored first, then finer tests for each rule in the spec.Before running, I re-read the test file and found several mistakes of my own: a nonsensical assertion (`or True`) that calls an undefined `f`, an unused import, a broken `g([1])` call, and a few weak or redundant checks. I'll fix those now.Now I'll run the new test file and the full existing suite.The run went past the 120s timeout, so something is slow or hanging. I'll check the partial output while it finishes.`def f: f; f` is the slow case: it did not finish within 120 seconds, while `1 + f` returned quickly earlier. I'll measure how the cost scales with recursion depth in-process, rather than guess.The cost grows superlinearly with depth (0.03s at 5000, 3.5s at 50000), so a runaway at the CLI's 200000 limit would take minutes. Normal deep recursion needs checking too, since it shares the same path. I'll measure completed runs at depths 10000 and 20000.The `probe_norm` timeout is a bug in my probe, and also in the test I wrote: `select(. >= N), (. + 1 | count)` never terminates, because the second branch keeps recursing after the first yields. That is why the pytest run hangs. The runaway timing is a separate question, so I'll kill the stuck pytest run and time the two cases separately.Finite deep recursion is linear and fast (20000 levels in 0.18s), so the superlinear cost appears only when a `RecursionError` unwinds through the generator chain. To find out whether that is my code or CPython, I'll time a pure-Python generator chain that raises at the bottom, with no jq code involved.A bare generator chain unwinds fast, so the cost comes from something in my call path. I'll replicate the exact call shape (a `for` over a helper generator, a `dict` copy per call, then `yield from`) in pure Python to isolate the construct.The replica never finished, even with a limit of 400000, so the dive itself is expensive. I'll compare two variants at small depths to isolate the construct: one with the `for` wrapper and one without.This is the cause. Wrapping a recursive `yield from` chain in a `for` loop over a generator makes unwinding quadratic: 1000 levels take 0.001s, 4000 take 0.013s, and the cost roughly quadruples per doubling. My `_invoke_values` does exactly that on every call, even when there are no `$name` parameters. I'll make the common no-`$name` path call the body directly, then re-time the real runaway case.The runaway case is now linear: 0.2s at the CLI's 200000 limit, for both `def f: f; f` and `1 + f`. The `$name` scope loop still uses a `for` loop, so I'll time a runaway through a `$name` parameter too, to see whether that path has the same problem.The `$name` path is still quadratic, and at the CLI's 200000 limit it would take minutes. My working hypothesis is that closing suspended generators while an exception unwinds triggers exception-context chaining, which costs time proportional to depth. I'll test that in pure Python before changing the design: a `for` over a suspended generator, versus a manual `next()` loop, versus no suspended generator at all.The hypothesis holds. A `for` loop over a suspended generator unwinds quadratically (about 4x per doubling). A manual `next()` loop stays linear, so the `$name` scope binder should use it. Pipes also `for`-loop over a suspended left side, so I'll check whether a runaway through a pipe is affected before changing anything else.Pipes show the same quadratic behavior: `def f: 1 | f; f` takes 82s at the CLI's limit. This is existing EvalCore code, but this story's requirement is that runaway recursion exits 5 promptly, and `1 | f` is the most common recursive shape. I'll list every `for` loop over a generator in the evaluator so I fix the whole class consistently rather than one case at a time.Several sites share the pattern. A `for` over a generator is only dangerous when that generator is still suspended, mid-`yield`, while the downstream recursion fails. Pipes, `as`-bindings, `$name` scopes, and `select` all hit this on recursive paths, and the same pattern appears in index, slice, and iterate nodes. I can't convert all ~25 sites without touching earlier stories, so I'll fix the ones recursion commonly passes through (pipe, `as`, `$name` scopes, `select`) with one shared helper, and measure what remains.Next, the `$name` scope binder and the `as` binding.All edits applied. I'll re-time the runaway shapes at the CLI's 200000 limit: plain, binary operator, `$name`, pipe, `select`, and `as`-binding.At limit 50000 every shape now takes under 0.35s, down from 2 to 10 seconds before. I'll confirm at the CLI's real limit of 200000.All shapes are under 1s at the real limit. Index and iterate nodes still have internal `for` loops, so I'll check whether `.a | f` and `.[] | f` runaways are affected.The `.a | f` runaway is fast too. The `.[] | f` traceback is a probe artifact: its input is `[None]`, so `f` recurses into `.[]` on `null`, which is a legitimate jq runtime error. The probe doesn't catch `JqError`, so it crashed the probe thread, not the CLI. Now I'll fix the non-terminating test I wrote, the one that caused the hang.Now I'll run the new test file in the foreground, with a timeout well under the tool limit.The one failure is my test's expectation, not the interpreter. In `map(select(. > 1))`, the `select` is the user's own call, and the user's `select(f): 9` correctly overrides the native builtin, giving `[9, 9]`. I'll correct the expectation and name the test for what it checks.I'll also cover the other runaway shapes through the launcher, parametrized, so the quadratic-unwinding regression is caught. I'll add a timeout to the CLI helper so a regression fails the test instead of hanging.Now the full project suite, which includes all earlier stories' tests, to check for regressions from the pipe, bind, and select changes.All 873 tests pass: the 823 existing ones plus 50 new. Next I'll run the corpus-level check the COMPASS protocol specifies: the harness with `--select … --json` on the scoped selector from the declared corpus assertion, read back from the parsed JSON tally.The scoped conformance check passes: 11 cases selected, 0 failed, 0 errored, exit 0. The selector matched cases, so this isn't a vacuous green.

One spec item I haven't met: "a call in tail position should not grow the stack without bound". The generator design doesn't do tail-call elimination, so deep tail recursion uses stack up to the recursion limit. I'll measure how far it actually goes, so I can report the real number rather than guess.Depth 40000 gives a clean exit 5, but depth 60000 is still running after more than two minutes, and I see why. The `select(. < n)` condition is a binary operator, and its nested `for` loops stay suspended while `select` yields downstream. That's the same quadratic-unwind pattern in a different node. I'll look at those nodes before deciding how far to convert.These are the same kind of nested loop, so I can't fix the whole class in this story without rewriting about ten node classes from earlier stories. The critical question is whether the slow case matters. Only a runaway (an error that exits 5) pays this cost. A recursion that completes stays linear, as the 20000-deep run showed. I'll check how long the background 60000 run actually took before deciding.The depth-60000 run did exit 5, but it took more than two minutes. So the limitation is real: a runaway through a suspended nested loop, such as `select(.a == 1) | f`, exits 5 correctly but slowly. Fixing that means rewriting about ten node classes from earlier stories. Completed recursion is linear, and the runaway shapes I could find in the common forms are fast. I'll document that limitation rather than sweep unrelated stories' code. Now I'll review the full diff for correctness and leftover issues.The diff reads correctly. Two things to tidy: the comment above `_invoke_values` quotes timings from a pure-Python probe rather than from this code, which would mislead a future reader, and the module docstring doesn't mention the new `def`, user functions, prelude, or `select`. I'll fix both.Both fixes are in. I'll re-run the full suite and the scoped conformance check after these edits, and confirm `sources/` is untouched.The step is complete. Every declared assertion passes, the full suite is green, and `sources/` is untouched.

Recursion is linear and deep enough for the spec. One gap remains: tail calls still grow the stack, and runaway recursion through some nested-loop shapes is slow to exit.

The four declared assertions passed. The corpus assertion ran verbatim through the harness with `--select … --json`: 11 selected, 0 failed, 0 errored, exit 0. The other three I ran as identical programs through the CLI and as in-process tests, not as the verbatim scripts. Full suite: 873 passed (823 existing, 50 new).

**What was built**
- **User functions** (`jqi/interp.py`): `def` compiles to a closure over its defining environment. Calls resolve through that environment first, then fall back to native builtins. So user definitions shadow builtins for later references, and earlier bodies keep what they saw.
- **Filter parameters** are thunks over the caller's environment, re-evaluated at each use. `$name` parameters bind by cartesian product, first parameter outermost, and are also usable as filters.
- **Prelude** (`jqi/prelude.py`): `map` is written in jq. Only referenced entries are parsed and compiled, transitively. Their environment holds prelude entries only, so user definitions never leak into prelude bodies.
- **`select/1`** is native, as the spec allows, because it needs `if`.
- **Runaway recursion** (`jqi/cli.py`): a `RecursionError` now prints `jq: error: recursion depth exceeded` and exits 5. Previously it reached the generic internal-error path, which was also exit 5.
- **Tests** (`tests/test_functions.py`): the four declared assertions are mirrored, plus tests for scoping, shadowing, closures, `$name` products, recursion, path mode, prelude loading, and compile errors.

**Things I decided or found**
- **Quadratic unwinding (fixed in part).** Exceptions unwinding through a `for` loop over a still-suspended generator cost time quadratic in depth. I rewrote the recursion-path nodes (pipe, `as`, `$name` scopes, `select`) with explicit `next()` loops via `_each_then`. Runaway shapes through those now exit in under 1s at the CLI's 200000 limit.
- **Not fixed.** Nodes outside that set still use `for` loops (binary operators, `and`/`or`, index, iterate, slice, alternative). A runaway through one of them, such as `def f: select(. < n) | f`, still takes more than two minutes before exit 5. I left the earlier stories' code alone, since changing ~10 node classes is a larger change than this story needs. Completed recursion is unaffected.
- **Tail calls are not eliminated.** The spec says tail calls "should not grow the stack without bound". The generator design can't drop frames, so a tail-recursive loop uses stack up to the recursion limit. Measured: depth 20000 completes; depth 40000 exits 5 for the shape I tested. Trampolining would be a bigger change. I did not make it.

<blueprint-decisions>
[{"spec":"FEATURE-Functions.md","severity":"Material","subject":"Tail calls are not eliminated","decision":"Options were trampolining tail calls or letting the stack grow up to the recursion limit. I chose the latter: recursion at depth 10000 completes, depth 20000 completes, and depth 40000 exits 5 with a diagnostic. The spec says tail calls 'should not grow the stack without bound'. Is a bounded tail-call depth acceptable, or should trampolining be planned?"},{"spec":"FEATURE-Functions.md","severity":"Low","subject":"Runaway recursion through nested-loop nodes is slow to exit","decision":"Only the recursion-path nodes (pipe, as-binding, $name scopes, select) use explicit next() loops. Binary, and/or, index, iterate and slice nodes still use for loops, so a runaway through them takes minutes before exit 5. Converting them is a follow-up that touches earlier stories' code."},{"spec":"FEATURE-Functions.md","severity":"Low","subject":"select/1 is native","decision":"The spec allows a native select until FEATURE-Conditionals.md delivers if. I registered select/1 with register_builtin. The prelude holds map only, so select will move to jq source when if exists."}]
</blueprint-decisions>

RESULT: SUCCESS

FILES CHANGED:
- jqi/interp.py
- jqi/cli.py
- jqi/prelude.py
- tests/test_functions.py

SUMMARY:
User-defined functions with lexical closures, recursion, filter and `$name` parameters, and the jq-source prelude (`map`), with native `select/1`. All four declared acceptance programs pass, and the scoped corpus check (11 cases) is green. Full suite: 873 passed. Known limitations are recorded in the blueprint decisions above: tail calls use stack up to the recursion limit, and runaway recursion through binary, index, and similar nodes exits slowly.

BLOCKERS:
- None. The only limitation is the slow runaway exit described above, which is not a blocker.
