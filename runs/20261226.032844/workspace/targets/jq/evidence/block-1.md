# Evidence: Block 1 · Foundational (block-1)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 11743
- execution id: 20261226.041311.472Z-b8270bf3

## Stories built
- Stand up the executable ./jq, the interpreter package and the generator evaluation contract, proven by the identity filter. (foundation) [story]

## Reusable compacts
- ARCHITECTURE_compact.md

## Stacked context
- implements: python.md (SP 1735)
- compass: COMPASS.md (SP 2787)
- implements: ARCHITECTURE.md (SP 3961)
- stack: common.md (SP 2776)

## Build directory changes
- .gitignore
- jq
- jqlang/__init__.py
- jqlang/cli.py
- jqlang/errors.py
- jqlang/evaluator.py
- jqlang/values.py
- pyproject.toml
- tests/test_cli.py
- tests/test_evaluator.py
- tests/test_values.py
- uv.lock

## Pre-build acceptance observation
- RED: f2c6e184-e82c-5a28-b843-19a22e0fea99 (ARCHITECTURE.md)
  intent: The interpreter evaluates the identity program on its declared sample inputs, with and without a byte order mark.
  return code: 1
  stderr:
    --- drydock: values at failure ---
      errno_num = 2
      err_msg = 'No such file or directory'
      err_filename = '/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/jq'
    --- drydock: end values ---
    Traceback (most recent call last):
      File "f2c6e184-e82c-5a28-b843-19a22e0fea99.py", line 22, in <module>
        result = subprocess.run([program, "-c", "."], input=data, capture_output=True, cwd=scratch)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 548, in run
        with Popen(*popenargs, **kwargs) as process:
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 1026, in __init__
        self._execute_child(args, executable, preexec_fn, close_fds,
      File "/home/barlo/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 1955, in _execute_child
        raise child_exception_type(errno_num, err_msg, err_filename)
    FileNotFoundError: [Errno 2] No such file or directory: '/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/jq'
- RED: c0d76a8f-81a1-5972-8c96-d5cc1503044f (ARCHITECTURE.md)
  intent: The executable works from an unrelated directory and writes its input as one compact line, with or without a byte order mark.
  return code: 1
  stderr:
    --- drydock: values at failure ---
      errno_num = 2
      err_msg = 'No such file or directory'
      err_filename = '/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/jq'
    --- drydock: end values ---
    Traceback (most recent call last):
      File "c0d76a8f-81a1-5972-8c96-d5cc1503044f.py", line 11, in <module>
        result = subprocess.run([program, "-c", "."], input=data, capture_output=True, cwd=scratch)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 548, in run
        with Popen(*popenargs, **kwargs) as process:
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 1026, in __init__
        self._execute_child(args, executable, preexec_fn, close_fds,
      File "/home/barlo/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 1955, in _execute_child
        raise child_exception_type(errno_num, err_msg, err_filename)
    FileNotFoundError: [Errno 2] No such file or directory: '/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/jq'
- RED: 685e26cf-7abd-59ef-95b5-26939ef81662 (ARCHITECTURE.md)
  intent: A compiled filter returns a generator of outputs, and a program that cannot compile raises CompileError.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "685e26cf-7abd-59ef-95b5-26939ef81662.py", line 5, in <module>
        from jqlang.errors import CompileError
    ModuleNotFoundError: No module named 'jqlang'
- RED: e993f939-b2bb-5a18-b994-9d39d8e2b9a3 (ARCHITECTURE.md)
  intent: A bad program exits 3, input at the depth limit round-trips, and far deeper input exits 5 instead of crashing.
  return code: 1
  stderr:
    --- drydock: values at failure ---
      errno_num = 2
      err_msg = 'No such file or directory'
      err_filename = './jq'
    --- drydock: end values ---
    Traceback (most recent call last):
      File "e993f939-b2bb-5a18-b994-9d39d8e2b9a3.py", line 3, in <module>
        bad = subprocess.run(["./jq", "-c", "}"], input="null", capture_output=True, text=True)
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 548, in run
        with Popen(*popenargs, **kwargs) as process:
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 1026, in __init__
        self._execute_child(args, executable, preexec_fn, close_fds,
      File "/home/barlo/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 1955, in _execute_child
        raise child_exception_type(errno_num, err_msg, err_filename)
    FileNotFoundError: [Errno 2] No such file or directory: './jq'

## Post-build programmatic acceptance
- PASS: f2c6e184-e82c-5a28-b843-19a22e0fea99 (ARCHITECTURE.md)
  intent: The interpreter evaluates the identity program on its declared sample inputs, with and without a byte order mark.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    b'null\n' b''
    b'null\n' b''
    b'true\n' b''
    b'true\n' b''
    b'-1.5\n' b''
    b'-1.5\n' b''
    b'[]\n' b''
    b'[]\n' b''
    b'{}\n' b''
    b'{}\n' b''
    b'{"b":[1,true,null],"a":{"c":"x"}}\n' b''
    b'{"b":[1,true,null],"a":{"c":"x"}}\n' b''
    b'"caf\xc3\xa9 \\"q\\" \\\\ \\n"\n' b''
    b'"caf\xc3\xa9 \\"q\\" \\\\ \\n"\n' b''
- PASS: c0d76a8f-81a1-5972-8c96-d5cc1503044f (ARCHITECTURE.md)
  intent: The executable works from an unrelated directory and writes its input as one compact line, with or without a byte order mark.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    b'{"b":[1,true,null],"a":{"c":"x"}}\n' b''
    b'{"b":[1,true,null],"a":{"c":"x"}}\n' b''
- PASS: 685e26cf-7abd-59ef-95b5-26939ef81662 (ARCHITECTURE.md)
  intent: A compiled filter returns a generator of outputs, and a program that cannot compile raises CompileError.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: e993f939-b2bb-5a18-b994-9d39d8e2b9a3 (ARCHITECTURE.md)
  intent: A bad program exits 3, input at the depth limit round-trips, and far deeper input exits 5 instead of crashing.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    3 jq: error: unsupported program '}': only the identity filter '.' is implemented
    
    0 20001 
    5 jq: error (at <stdin>:0): malformed JSON input: nesting deeper than 10000 at offset 10000

## Build summary
I'll start by inspecting the build directory and the staged sources.The corpus has two identity cases (lines 48 and 58), and the runner's `--list` already works. Next I'll check which test tooling is available before I write anything.Both identity cases are present, including one with a leading BOM. pytest 9.2.0 is installed and uv is available. Now I'll write the package, starting with the error types and value model.Next, the value model: the iterative parser, the iterative serializer, and number formatting.One bug to fix before moving on: `_read_key` after a comma must skip leading whitespace itself.Now the evaluator: the generator contract, with identity as the only compiled program.Now the CLI: argument handling, compile-before-input, the evaluation thread with a large stack, and the exit-status contract.Now the `jq` entry script at the application root, with the venv hand-off the architecture specifies.Smoke-testing the executable against the spec's basics before writing the test suite:The executable handles the spec's cases: identity, compile failure (3), runtime-style failure after partial output (5), the depth limit at 10000 and beyond, and running from an unrelated directory. Now the pytest suite, which the project's `test_command` runs.Now the evaluator and CLI tests. The CLI tests run the real `./jq` in a subprocess and check exit status and output read back from stdout.Next, the pytest configuration in `pyproject.toml`, then a first run.The import is wrong: `extend_env` lives in `jqlang.evaluator`, not `jqlang.values`. Fixing the test import:All 141 pass. Now I'll check the declared acceptance criteria themselves. I'm writing their bodies to a scratch directory outside the application and running them from the application root, plus the scoped conformance slice.The declared acceptance checks pass: the scoped identity slice (2 pass, 0 fail, 0 error, exit 0) and the four architecture criteria. Next are the project files the stack requires: `.gitignore`, a committed `uv.lock`, and a dev-only pytest declaration. Before adding pytest I'll check which registry uv is configured against.`uv lock` resolved offline because the project has no dependencies. Now I'll add pytest as a dev-only dependency. It is the project's declared test runner, and it is not a runtime dependency.pytest is now in the `dev` group only, and `dependencies` stays empty. uv created `.venv`, so the `jq` hand-off path is now live. I'll add the `.gitignore`, then run the suite through the project's own environment and confirm the re-exec works.Now the project test command under the uv-managed environment, plus a check that `./jq` hands off to `.venv` (traced with `strace` if available):The hand-off works: the strace shows `./jq` re-executing into the project's `.venv/bin/python`. The `VIRTUAL_ENV` warning comes from the outer shell environment, not from this project. Next I'll confirm `sources/` is untouched and look at the final file set.Only the expected files changed. `sources/` has zero diff. I'll remove the `.pytest_cache` my first run created, since it is a leftover and gitignored.That exit 2 is my mistake: I left out `JQ=` in that command. The runner requires it. Re-running with it set:Block 1 is built: `./jq` runs, and the identity filter passes both the scoped corpus slice and the declared acceptance checks. Everything is in the build directory; I did not run any git commands that change history.

<reusable-compact filename="ARCHITECTURE.md">
# jq interpreter: consumer contract (block 1)

- Executable `./jq` (python3 shebang, mode 755). Invocation: `./jq -c PROGRAM`, JSON on stdin, one compact value per output on stdout. Only `-c` is accepted; any other option exits 2.
- Exit status: 0 completed; 2 usage error; 3 program did not compile (checked before stdin is read); 5 run-time error, malformed or non-UTF-8 input, or internal failure. No traceback and no exit 1.
- Input: UTF-8 with optional leading BOM. Multiple whitespace-separated values. Nesting limit 10000 arrays/objects (depth 10000 parses, deeper is malformed input, exit 5).
- Output: UTF-8. Values are written and flushed as produced. Lone surrogates are escaped as `\uXXXX`.
- Package `jqlang`:
  - `errors`: `CompileError(message)`, `JqError(value)`, `ControlSignal` > `BreakSignal(label)`, `HaltSignal(code)`. Control signals are never `JqError`.
  - `values`: `parse_json_stream(text)` yields values and raises `ValueError` after the values before it. `dumps(value)`, `type_name(value)`, `describe(value)` (`<type> (<dump>)`, dump at most 29 bytes). `Number(float)` keeps `.literal`.
  - `evaluator`: `compile_program(source) -> Program` (raises `CompileError`). `Program.run(value)` returns an ordered generator. Filters have the signature `filter(value, env) -> generator`. `extend_env(env, name, value)` returns a new env and never mutates.
- Only `.` compiles in this block; every other program raises `CompileError`.
- Application root is the directory of `jq`'s real path. If `.venv/bin/python` exists, `jq` execs it; otherwise it uses the invoking python3. No runtime dependencies.
</reusable-compact>

<blueprint-decisions>
[{"spec":"ARCHITECTURE.md","severity":"Low","subject":"Exit status for usage errors","decision":"The contract table lists only 0, 3 and 5. A missing program or an unsupported option exits 2, following jq's usage convention. Is 2 acceptable, or should usage errors map to 3?"},{"spec":"ARCHITECTURE.md","severity":"Low","subject":"Normalising non-JSON number literals","decision":"Literals are normalised with the same digits: '.5' gives '0.5', '1.' gives '1.0', '007' gives '7', and exponents are kept. Is this the intended reading of 'without changing its digits'?"},{"spec":"ARCHITECTURE.md","severity":"Low","subject":"describe truncation budget","decision":"For strings, arrays and objects the dump keeps a 25-byte whole-character prefix, then '...' and the closing delimiter, for a total of 29 bytes. Scalars are cut to 29 bytes with no ellipsis. Integers beyond 2**53 are formatted from float digits."},{"spec":"ARCHITECTURE.md","severity":"Low","subject":"Continuing after a run-time error","decision":"A JqError on one input is reported to stderr, status 5 is recorded, and the following inputs still run, as jq does. Only malformed input stops the run. Is continuing the intended behaviour?"}]
</blueprint-decisions>

RESULT: SUCCESS

FILES CHANGED:
- jq
- jqlang/__init__.py
- jqlang/cli.py
- jqlang/errors.py
- jqlang/evaluator.py
- jqlang/values.py
- tests/test_cli.py
- tests/test_evaluator.py
- tests/test_values.py
- pyproject.toml
- uv.lock
- .gitignore

SUMMARY:
- **Checks run and results:**
  - Scoped corpus slice: `JQ="$PWD/jq" python3 sources/run_conformance.py --select '^\.$' -v` reports 2 passed, 0 failed, 0 errored, exit 0.
  - Declared acceptance checks: `identity-corpus` (scoped) passes; `arch-identity-corpus`, `arch-identity-cli`, `arch-evaluator-interface` and `arch-exit-and-depth` pass. I ran their bodies from the application root.
  - Unit and end-to-end suite: `uv run pytest -q` gives 141 passed.
  - Not run: the terminal `sh sources/full_test.sh`. That belongs to the final story, and the corpus is expected to fail on everything except `.` at this stage.
- **Design:**
  - The `jq` script resolves its real path, execs `.venv/bin/python` when present, and puts the application root on the import path.
  - Parsing and serialising use explicit stacks. Depth 10000 round-trips, and deeper input exits 5.
  - Evaluation runs on a thread with a 512 MB stack, falling back to smaller sizes.
  - The compile step happens before stdin is read.
- **Dependencies:** `dependencies = []` is unchanged. pytest is a `dev` group dependency only, added through `uv add --dev`. `uv.lock` was generated by uv.
- **Environment:** uv created `.venv/` inside the application directory. It is gitignored.
- **Not done:** I did not copy `Rigging/.../check_environment.py`. The runtime package has no third-party imports, and ARCHITECTURE.md states there is no dependency gate. The only third-party import is pytest, in the tests.
- **Git:** no git commands that change history were run. `sources/` has zero diff.

BLOCKERS:
- None.
