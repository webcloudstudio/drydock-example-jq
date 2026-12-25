# Evidence: Block 7 · Service (block-7)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 11470
- execution id: 20261225.164133.605Z-94c48d02

## Stories built
- Deliver the executable ./jq with JSON stdin, compact output lines and the jq exit codes. (CLI-001) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-CommandInterface.md (SP 3581)
- context: ARCHITECTURE_compact.md (SP 663)

## Build directory changes
- jq
- jqi/__init__.py
- jqi/__main__.py
- jqi/cli.py
- tests/test_cli.py
- tests/test_foundation.py

## Pre-build acceptance observation
- RED: 7d5ab16f-d5d0-5151-bb1a-cdee5340f6d9 (FEATURE-CommandInterface.md)
  intent: Each input value is processed in order and written as one JSON line; empty input and a byte order mark are accepted.
  return code: 1
  stdout:
    2  jq: the interpreter is not implemented yet.
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '.'], returncode=2, stdout='', stderr='jq: the interpreter is not implemented yet.\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "7d5ab16f-d5d0-5151-bb1a-cdee5340f6d9.py", line 15, in <module>
        assert result.returncode == 0
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
- RED: 3f1ab5d2-c9b0-5346-b952-59433312d14d (FEATURE-CommandInterface.md)
  intent: Compile errors exit 3 before input is read, and runtime or input failures exit 5 after keeping earlier output.
  return code: 1
  stdout:
    ['-c', '%::wat'] 2  jq: the interpreter is not implemented yet.
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '%::wat'], returncode=2, stdout='', stderr='jq: the interpreter is not implemented yet.\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "3f1ab5d2-c9b0-5346-b952-59433312d14d.py", line 12, in <module>
        assert result.returncode == 3
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
- RED: 6917302e-d7c5-59d3-b70d-a5976ccc9e53 (FEATURE-CommandInterface.md)
  intent: The executable uses the project environment despite an unrelated Python on PATH, and explains a missing environment.
  return code: 1
  stdout:
    2  jq: the interpreter is not implemented yet.
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq', '-c', '.'], returncode=2, stdout='', stderr='jq: the interpreter is not implemented yet.\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "6917302e-d7c5-59d3-b70d-a5976ccc9e53.py", line 20, in <module>
        assert result.returncode == 0
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
- RED: d3c434b0-f45e-597d-9535-7f5d28aaf557 (FEATURE-CommandInterface.md)
  intent: A halt signal sets the exit status, and filters consume from the same input iterator as the main loop.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "d3c434b0-f45e-597d-9535-7f5d28aaf557.py", line 6, in <module>
        from jqi.cli import main
    ModuleNotFoundError: No module named 'jqi.cli'
- RED: b425dc43-a3a4-5657-b337-74a92bbeed6e (FEATURE-CommandInterface.md)
  intent: Recursive descent over a deeply nested input completes without a crash.
  return code: 1
  stdout:
    2 jq: the interpreter is not implemented yet.
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '.. | empty'], returncode=2, stdout='', stderr='jq: the interpreter is not implemented yet.\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "b425dc43-a3a4-5657-b337-74a92bbeed6e.py", line 11, in <module>
        assert result.returncode == 0
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
- RED: 0a616cdd-3f4d-5e09-888c-56f4dfa1424e (FEATURE-CommandInterface.md)
  intent: Corpus cases for literals, access, iteration and compile rejection pass through the delivered executable.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 37,
        "error": 0,
        "skip": 3
      },
      "cases": [
        {
          "line": 8,
          "program": "true",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 12,
          "program": "false",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "false"
          ],
          "actual": []
        },
        {
          "line": 16,
          "program": "null",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "null"
          ],
          "actual": []
        },
        {
          "line": 20,
          "program": "1",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "1"
          ],
          "actual": []
        },
        {
          "line": 48,
          "program": ".",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "\"byte order mark\""
          ],
          "actual": []
        },
        {
          "line": 54,
          "program": "\"Aa\\r\\n\\t\\b\\f\\u03bc\"",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "\"Aa\\u000d\\u000a\\u0009\\u0008\\u000c\\u03bc\""
          ],
          "actual": []
        },
        {
          "line": 58,
          "program": ".",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "\"Aa\\u000d\\u000a\\u0009\\u0008\\u000c\\u03bc\""
          ],
          "actual": []
        },
        {
          "line": 63,
          "program": "\"u\\vw\"",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 127,
          "program": "{(0):1}",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 133,
          "program": "{1+2:3}",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 139,
          "program": "{non_const:., (0):1}",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 148,
          "program": ".foo",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "42"
          ],
          "actual": []
        },
        {
          "line": 152,
          "program": ".foo | .bar",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "42"
          ],
          "actual": []
        },
        {
          "line": 156,
          "program": ".foo.bar",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "42"
          ],
          "actual": []
        },
        {
          "line": 160,
          "program": ".foo_bar",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "2"
          ],
          "actual": []
        },
        {
          "line": 164,
          "program": ".[\"foo\"].bar",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "42"
          ],
          "actual": []
        },
        {
          "line": 168,
          "program": ".\"foo\".\"bar\"",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "20"
          ],
          "actual": []
        },
        {
          "line": 237,
          "program": ".[]",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "1",
            "2",
            "3"
          ],
          "actual": []
        },
        {
          "line": 243,
          "program": "1,1",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "1",
            "1"
          ],
          "actual": []
        },
        {
          "line": 248,
          "program": "1,.",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "1",
            "[]"
          ],
          "actual": []
        },
        {
          "line": 324,
          "program": ". as $foo | break $foo",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 548,
          "program": ". as [] | null",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 554,
          "program": ". as {} | null",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 560,
          "program": ". as $foo | [$foo, $bar]",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 566,
          "program": ". as {(true):$foo} | $foo",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 816,
          "program": "true",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 820,
          "program": "null,1,null",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "null",
            "1",
            "null"
          ],
          "actual": []
        },
        {
          "line": 1701,
          "program": ".foo[.baz]",
          "status": "fail",
          "detail": "exited 2: jq: the interpreter is not implemented yet.",
          "expect_failure": false,
          "expected": [
            "4"
          ],
          "actual": []
        },
        {
          "line": 1908,
          "program": "include \"c\"; [a, c]",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "[0,\"acmehbah\"]"
          ],
          "actual": []
        },
        {
          "line": 1921,
          "program": "include \"shadow1\"; e",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "2"
          ],
          "actual": []
        },
        {
          "line": 1925,
          "program": "include \"shadow1\"; include \"shadow2\"; e",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "3"
          ],
          "actual": []
        },
        {
          "line": 1934,
          "program": "module (.+1); 0",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 1940,
          "program": "module []; 0",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 1946,
          "program": "include \"a\" (.+1); 0",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 1952,
          "program": "include \"a\" []; 0",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 1958,
          "program": "include \"\\ \"; 0",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 1964,
          "program": "include \"\\(a)\"; 0",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 1988,
          "program": "%::wat",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 2075,
          "program": "{",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 2081,
          "program": "}",
          "status": "fail",
          "detail": "exited 2; a rejected program must exit 3",
          "expect_failure": true,
          "expected": [],
          "actual": []
        }
      ]
    }
    
    0 passed, 37 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=37 error=0 skip=3 total=40 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 37, 'error': 0, 'skip': 3}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "0a616cdd-3f4d-5e09-888c-56f4dfa1424e.py", line 20, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 37, 'error': 0, 'skip': 3}

## Post-build programmatic acceptance
- PASS: 7d5ab16f-d5d0-5151-bb1a-cdee5340f6d9 (FEATURE-CommandInterface.md)
  intent: Each input value is processed in order and written as one JSON line; empty input and a byte order mark are accepted.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    0 {"a":1,"b":[2,3]}
    [4,5]
    "x"
    null
     
    0  
    0  
    0 {"a":1,"b":[2,3]}
- PASS: 3f1ab5d2-c9b0-5346-b952-59433312d14d (FEATURE-CommandInterface.md)
  intent: Compile errors exit 3 before input is read, and runtime or input failures exit 5 after keeping earlier output.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    ['-c', '%::wat'] 3  jq: error: line 1: syntax error, unexpected '%'
    
    ['-c', '.a'] 5 1
     jq: error: Cannot index number with string ("a")
    
    ['-c', '.'] 5 1
     jq: error: Unfinished JSON term at EOF at line 1, column 3
    
    [] 2  usage: jq -c PROGRAM
    
    ['.'] 2  usage: jq -c PROGRAM
    
    ['-c'] 2  usage: jq -c PROGRAM
    
    ['-c', '.', 'extra'] 2  usage: jq -c PROGRAM
- PASS: 6917302e-d7c5-59d3-b70d-a5976ccc9e53 (FEATURE-CommandInterface.md)
  intent: The executable uses the project environment despite an unrelated Python on PATH, and explains a missing environment.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    0 1
     
    2  jq: missing environment /tmp/tmp4gdanm1g/bare/.venv.
    Create it with: cd "/tmp/tmp4gdanm1g/bare" && uv venv && uv sync
- PASS: d3c434b0-f45e-597d-9535-7f5d28aaf557 (FEATURE-CommandInterface.md)
  intent: A halt signal sets the exit status, and filters consume from the same input iterator as the main loop.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    7  
    0 2
    4
- PASS: b425dc43-a3a4-5657-b337-74a92bbeed6e (FEATURE-CommandInterface.md)
  intent: Recursive descent over a deeply nested input completes without a crash.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    0
- PASS: 0a616cdd-3f4d-5e09-888c-56f4dfa1424e (FEATURE-CommandInterface.md)
  intent: Corpus cases for literals, access, iteration and compile rejection pass through the delivered executable.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 37,
        "fail": 0,
        "error": 0,
        "skip": 3
      },
      "cases": [
        {
          "line": 1908,
          "program": "include \"c\"; [a, c]",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "[0,\"acmehbah\"]"
          ],
          "actual": []
        },
        {
          "line": 1921,
          "program": "include \"shadow1\"; e",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "2"
          ],
          "actual": []
        },
        {
          "line": 1925,
          "program": "include \"shadow1\"; include \"shadow2\"; e",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "3"
          ],
          "actual": []
        }
      ]
    }
    
    37 passed, 0 failed, 0 errored

## Build summary
I'll start by checking the build directory and the state of the application files.The `jq` launcher and most of `jqi` already exist, but `jqi/cli.py` is missing. I'll read the launcher, the package init, and the interpreter's public surface.The `jq` launcher is a plain `sh` script, and `jqi/__main__.py` is a stub. The spec requires `jqi.cli.main`, which doesn't exist yet. Next I'll read the interpreter's context, halt, and compile API.The interpreter core (`Context`, `Halt`, `compile_program`, `register_builtin`) is in place, so the CLI is mostly wiring. Before writing code I need to confirm the venv works, see what `CompileError` looks like, and check the existing test style and baseline.The baseline suite is green at 553 passing. I'll check whether any existing test pins the launcher's current shape before I change it.The only existing test pinned to the stub is `test_launcher_with_real_venv_reports_unimplemented`. It asserts exit 2 for a stub that no longer applies, so I'll update it once the real behaviour is in place. Before rewriting the launcher and `__main__.py`, I need to read them to satisfy the edit rules.Now I'll write the command runner, `jqi/cli.py`, implementing the specified loop, exit codes, and large-stack thread.Next, the `jq` file becomes the dual-format sh/Python file the spec calls for, and `jqi/__main__.py` delegates to the runner.Smoke-testing the launcher and the key paths by hand before writing the test file:The launcher and exit-code paths behave as specified. `error/1` and `halt_error/0` are reported as undefined because their builtins belong to later stories, not this block. Next I'll write the test file. It mirrors the four declared acceptance criteria and adds boundary and isolation tests, all reading back state rather than matching output text.Two of my tests use `error(...)` and `if`, which aren't implemented in this part of the stack. I'll replace them with a probe builtin that raises `JqError`, so the tests exercise the runner rather than missing language features.Two follow-ups: the UTF-8 test name overstates what an in-process `StringIO` check proves, and the stale stub test in `test_foundation.py` needs its expectation updated to real behaviour.The edited test uses `json`, which `test_foundation.py` doesn't import yet. I'll add it, then run the full suite.The suite is green at 578 passed (553 existing plus 25 new). Next is the declared conformance slice, run with the exact `--select ... --json` form the COMPASS prescribes. I'm not using `--list`.The declared slice passes: 37 passed, 0 failed, 0 errored, with the 3 skips being module-loader cases listed in `exclusions.txt`. The package docstring still names `jqi.command`, which doesn't match the spec's `jqi.cli`, so I'll correct it and check the git state.RESULT: SUCCESS

FILES CHANGED:
- jq
- jqi/cli.py
- jqi/__main__.py
- jqi/__init__.py
- tests/test_cli.py
- tests/test_foundation.py

SUMMARY:
Block 7 delivers `./jq -c PROGRAM` as specified.

- **`jqi/cli.py` (new):** `main(argv, stdin, stdout, stderr) -> int`. It checks arguments, compiles once before reading stdin, then runs one shared input iterator as `Context.inputs`. It flushes each compact output line. Exit codes: 0 ok, 2 usage, 3 compile error, 5 runtime error, malformed input or internal failure, and the `Halt` code for `halt`. Evaluation runs in a large-stack thread with a raised recursion limit, and both are restored afterwards. Process streams are switched to UTF-8. Diagnostics are one line, with no traceback.
- **`jq`:** rewritten as one file that is valid as both POSIX sh and Python, per the spec. The sh part selects `.venv/bin/python` (never PATH) and re-executes itself; a missing venv prints the `uv venv` hint and exits 2. The Python part calls `require_environment`, then `jqi.cli.main`.
- **`jqi/__main__.py`:** replaced the "not implemented" stub with a thin delegate to `jqi.cli.main`.
- **`jqi/__init__.py`:** the docstring said `jqi.command`; corrected to `jqi.cli` to match the spec.
- **`tests/test_cli.py` (new, 25 tests):** mirrors the four declared acceptance assertions. It also covers empty and whitespace input, BOM, compile errors without reading stdin, runtime and malformed-input partial output, non-string error values, usage variants, halt message and status, internal failures, recursion-limit restoration, and the missing-venv hint. Oracles are parsed JSON, exit statuses, and stream contents.
- **`tests/test_foundation.py`:** `test_launcher_with_real_venv_reports_unimplemented` pinned the old stub (expected exit 2). I changed it to assert the real behaviour: the program runs and prints `{}` with exit 0.

Choices you may want to redirect:
- `error/1`, `halt`, and `halt_error` are not registered yet, so `./jq -c 'halt_error'` currently reports a compile error (exit 3). The runner's halt path is proven through registered probe builtins. Those builtins belong to a later story.
- The launcher is `sh`-first with Python as the second half of the same file, following the spec's "valid as both" wording. The earlier version was a plain sh script that ran `-m jqi`.

Checks run (all in the build directory):
- `.venv/bin/python -m pytest -q`: **578 passed** (553 existing, 25 new). The new tests were green on the first run.
- Declared conformance slice, the `cli-conformance-slice` selector run as `--select <SELECT> --json` with `JQ="$PWD/jq"`: **exit 0**, `pass 37, fail 0, error 0, skip 3`. The 3 skips are module-loader cases listed in `exclusions.txt`.
- Manual smoke runs: BOM, empty input, compile error (exit 3), runtime error and malformed input (exit 5 with earlier output kept), usage (exit 2), 5000-deep `.. | empty` (exit 0), and a run with `PATH=/usr/bin:/bin` and with `env -i` (exit 0).
- Not run: the full corpus (`sh sources/full_test.sh`). This is a non-terminal story, so the COMPASS rules it out. I did not run `--list`.
- `sources/` is unchanged; `git status` shows only the files above.
