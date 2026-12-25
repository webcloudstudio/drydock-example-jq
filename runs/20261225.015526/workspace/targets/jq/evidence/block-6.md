# Evidence: Block 6 · Service (block-6)

- block type: block
- date: 2026-12-24
- resulting state: closed/verified
- story points (combined assembled cost): 11717
- execution id: 20261225.025119.448Z-5573cbfa

## Stories built
- Provide the executable jq with its stdin, stdout and exit-status contract. (HARN-002) [story]

## Acceptance tooling authorization
- FEATURE-EntryPoint.md#8dd7e2e8-ff4b-5478-af0e-742f54d581a1: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-EntryPoint.md#847c3ca7-9671-58ac-bb95-d047584b9c23: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-EntryPoint.md#3e347cf0-0f75-5b16-a0bc-3334d386b933: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-EntryPoint.md (SP 2123)
- context: ARCHITECTURE_compact.md (SP 915)
- stack: common_compact.md (SP 1653)

## Build directory changes
- jq
- jqi/cli.py
- tests/test_entry_point.py

## Pre-build acceptance observation
- RED: 8dd7e2e8-ff4b-5478-af0e-742f54d581a1 (FEATURE-EntryPoint.md)
  intent: The staged corpus cases for identity, literals, comma and collection pass through the real executable.
  return code: 1
  stderr:
    error: cannot execute /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/jq: [Errno 2] No such file or directory: '/home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/jq'
    
    --- drydock: values at failure ---
      s = ''
    --- drydock: end values ---
    Traceback (most recent call last):
      File "8dd7e2e8-ff4b-5478-af0e-742f54d581a1.py", line 16, in <module>
        report = json.loads(result.stdout)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.drydock/claude-home/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/json/__init__.py", line 346, in loads
        return _default_decoder.decode(s)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.drydock/claude-home/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/json/decoder.py", line 338, in decode
        obj, end = self.raw_decode(s, idx=_w(s, 0).end())
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.drydock/claude-home/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/json/decoder.py", line 356, in raw_decode
        raise JSONDecodeError("Expecting value", s, err.value) from None
    json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
- RED: 847c3ca7-9671-58ac-bb95-d047584b9c23 (FEATURE-EntryPoint.md)
  intent: Exit statuses, per-value execution and partial output follow the contract. A failing value in the middle shows that later values are not processed.
  return code: 1
  stderr:
    --- drydock: values at failure ---
      errno_num = 2
      err_msg = 'No such file or directory'
      err_filename = '/home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/jq'
    --- drydock: end values ---
    Traceback (most recent call last):
      File "847c3ca7-9671-58ac-bb95-d047584b9c23.py", line 17, in <module>
        code, out, _ = run(["-c", "."], stdin)
                       ^^^^^^^^^^^^^^^^^^^^^^^
      File "847c3ca7-9671-58ac-bb95-d047584b9c23.py", line 10, in run
        result = subprocess.run([jq, *args], input=stdin, capture_output=True, text=True, cwd=cwd, timeout=30)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.drydock/claude-home/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 548, in run
        with Popen(*popenargs, **kwargs) as process:
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.drydock/claude-home/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 1026, in __init__
        self._execute_child(args, executable, preexec_fn, close_fds,
      File "/home/barlo/.drydock/claude-home/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/subprocess.py", line 1955, in _execute_child
        raise child_exception_type(errno_num, err_msg, err_filename)
    FileNotFoundError: [Errno 2] No such file or directory: '/home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/jq'
- RED: 3e347cf0-0f75-5b16-a0bc-3334d386b933 (FEATURE-EntryPoint.md)
  intent: An unexpected internal exception becomes exit 5 with a single diagnostic line.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "3e347cf0-0f75-5b16-a0bc-3334d386b933.py", line 5, in <module>
        from jqi import cli
    ImportError: cannot import name 'cli' from 'jqi' (/home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/jqi/__init__.py)

## Post-build programmatic acceptance
- PASS: 8dd7e2e8-ff4b-5478-af0e-742f54d581a1 (FEATURE-EntryPoint.md)
  intent: The staged corpus cases for identity, literals, comma and collection pass through the real executable.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 14,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
- PASS: 847c3ca7-9671-58ac-bb95-d047584b9c23 (FEATURE-EntryPoint.md)
  intent: Exit statuses, per-value execution and partial output follow the contract. A failing value in the middle shows that later values are not processed.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    ['-c', '.'] 0 "a"
    "b"
     
    ['-c', '.'] 0  
    [] 2  usage: jq -c <program>
    
    ['.'] 2  usage: jq -c <program>
    
    ['-c'] 2  usage: jq -c <program>
    
    ['-c', '.', 'extra'] 2  usage: jq -c <program>
    
    ['-r', '.'] 2  usage: jq -c <program>
    
    ['-c', '('] 3  jq: error: syntax error at line 1: unexpected end of program
    
    ['-c', '., -.'] 5 "x"
     jq: error (at <stdin>:0): string ("x") cannot be negated
    
    ['-c', '-.'] 5 -1
     jq: error (at <stdin>:0): string ("x") cannot be negated
    
    ['-c', '.'] 5  jq: error: malformed input: Unfinished JSON term at EOF at line 1, column 1 (while parsing '{')
- PASS: 3e347cf0-0f75-5b16-a0bc-3334d386b933 (FEATURE-EntryPoint.md)
  intent: An unexpected internal exception becomes exit 5 with a single diagnostic line.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    jq: error: internal failure: RecursionError: depth
    
    jq: error: internal failure: RuntimeError: boom

## Build summary
Baseline is green (495 passed). Now I'll write the CLI module.I left some stray scaffolding at the bottom of that file and no fallback if the thread cannot start. Fixing both.Now the root `jq` executable, which only selects the interpreter and delegates.Core behavior matches the contract. One wording issue: malformed input is reported as "internal failure". I'll give it its own diagnostic, then write the tests.The file change notice is my own edit from the previous step, so that is expected. Now the project tests, using the same subprocess-and-read-back style as the acceptance criteria.That failure is my test, not the implementation: `.[]` belongs to a later story. I'll rewrite it using only constructs this story's scope supports (comma).Now the declared acceptance criteria, run exactly as written in the specification (with the staged corpus harness), plus the full suite.All three declared criteria pass and the full project suite is green. Let me confirm nothing under `sources/` changed and review the final file set.RESULT: SUCCESS

FILES CHANGED:
- jq
- jqi/cli.py
- tests/test_entry_point.py

SUMMARY:
Built the HARN-002 entry point: an executable `jq` at the application root, backed by `jqi.cli.main(argv) -> int`.

- **`jq`** (mode 755, `#!/usr/bin/env python3`): re-executes under `.venv/bin/python` when that exists beside it and is not already running, falls back to `python3` otherwise, and delegates to `jqi.cli.main`. Nothing is installed at run time.
- **`jqi/cli.py`**:
  - Accepts exactly `-c <program>`. Any other invocation prints usage to stderr, writes nothing to stdout, and returns 2.
  - Compiles once before reading input; a `CompileError` returns 3.
  - Reads stdin as UTF-8 and runs the program per value in order, writing each output as one compact line, encoded UTF-8 and flushed immediately.
  - Empty or whitespace-only stdin returns 0 with no output.
  - Runtime errors, malformed JSON, and bad UTF-8 return 5 after earlier output is kept. Each diagnostic is one line on stderr.
  - Any other exception (including `RecursionError`) becomes a one-line "internal failure" diagnostic and exit 5, never a traceback.
  - Evaluation runs in a worker thread with the largest accepted stack size and a recursion limit of 200,000.

Verification, all run in this session:
- Declared acceptance criteria, run as written in the spec:
  - `entry-corpus-slice` (`--select ... --json`): PASS, 14 pass, 0 fail, 0 error, 0 skip.
  - `entry-process-contract`: PASS.
  - `entry-internal-failure`: PASS (run with `PYTHONPATH` set to the application root).
- Full project suite, `.venv/bin/python -m pytest -q`: 527 passed, including 32 new tests in `tests/test_entry_point.py`. The new tests drive the real executable as a subprocess and read back exit status and parsed stdout.
- I did not run the whole-corpus terminal gate; this is not the terminal story.
- `sources/` is untouched, and I did not run `git add`/`commit`.

Choices I made that the spec left open:
- If the platform refuses the enlarged thread, evaluation falls back to the calling thread.
- Malformed input gets its own "malformed input" diagnostic, separate from internal failures.
- Recursion exhaustion itself is not exercised end to end, because no recursive construct (`def`, `..`) is implemented yet. It is covered by the mocked internal-failure criterion instead.

BLOCKERS:
- None.

<blueprint-decisions>
[{"spec":"FEATURE-EntryPoint.md","severity":"Low","subject":"Worker-thread fallback and stack sizing","decision":"If the platform rejects the enlarged thread stack, evaluation runs on the calling thread with the default stack. The recursion limit is set to 200,000 when a large stack is accepted. Is that acceptable, or should the fallback fail with exit 5?"}]
</blueprint-decisions>
