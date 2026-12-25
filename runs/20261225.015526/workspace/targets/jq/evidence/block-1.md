# Evidence: Block 1 · Foundational (block-1)

- block type: block
- date: 2026-12-24
- resulting state: closed/verified
- story points (combined assembled cost): 12359
- execution id: 20261225.023837.992Z-5108ff6d

## Stories built
- Establish the Python project root, package skeleton, environment manifest and test runner. (foundation) [story]

## Acceptance tooling authorization
- ARCHITECTURE.md#3d57f853-c0f5-54fb-977f-dba43357d583: python-package=pytest; scope=test; authorization=existing Target environment

## Stacked context
- implements: python.md (SP 1735)
- compass: COMPASS.md (SP 5223)
- implements: ARCHITECTURE.md (SP 2338)
- stack: common.md (SP 2776)

## Build directory changes
- .gitignore
- jqi/__init__.py
- pyproject.toml
- tests/test_foundation.py
- uv.lock

## Pre-build acceptance observation
- RED: 9075f52b-754f-5cfe-9a31-c5b1ba03929e (ARCHITECTURE.md)
  intent: The jqi package imports from the application root, not from anywhere else on the path.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "9075f52b-754f-5cfe-9a31-c5b1ba03929e.py", line 6, in <module>
        import jqi
    ModuleNotFoundError: No module named 'jqi'
- RED: 579ed0e4-3a13-5543-9372-13baeef0a66f (ARCHITECTURE.md)
  intent: The project manifest and lockfile declare no runtime dependency.
  return code: 1
  stderr:
    --- drydock: values at failure ---
      self = PosixPath('uv.lock')
      mode = 'r'
      buffering = -1
      encoding = 'utf-8'
      errors = None
      newline = None
    --- drydock: end values ---
    Traceback (most recent call last):
      File "579ed0e4-3a13-5543-9372-13baeef0a66f.py", line 7, in <module>
        lock = tomllib.loads(Path("uv.lock").read_text(encoding="utf-8"))
                             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/pathlib.py", line 1027, in read_text
        with self.open(mode='r', encoding=encoding, errors=errors) as f:
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/pathlib.py", line 1013, in open
        return io.open(self, mode, buffering, encoding, errors, newline)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    FileNotFoundError: [Errno 2] No such file or directory: 'uv.lock'
- RED: 3d57f853-c0f5-54fb-977f-dba43357d583 (ARCHITECTURE.md)
  intent: The project test runner collects and passes the project's own tests.
  return code: 1
  stdout:
    no tests ran in 0.05s
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['/home/barlo/projects/drydock/.venv/bin/python3', '-m', 'pytest', '-q'], returncode=5, stdout='\nno tests ran in 0.05s\n', stderr='')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "3d57f853-c0f5-54fb-977f-dba43357d583.py", line 7, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 5

## Post-build programmatic acceptance
- PASS: 9075f52b-754f-5cfe-9a31-c5b1ba03929e (ARCHITECTURE.md)
  intent: The jqi package imports from the application root, not from anywhere else on the path.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 579ed0e4-3a13-5543-9372-13baeef0a66f (ARCHITECTURE.md)
  intent: The project manifest and lockfile declare no runtime dependency.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 3d57f853-c0f5-54fb-977f-dba43357d583 (ARCHITECTURE.md)
  intent: The project test runner collects and passes the project's own tests.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    .....                                                                    [100%]
    5 passed in 0.02s

## Build summary
The parent directory has a `pyproject.toml` with pytest options (`--maxprocesses`) that this project doesn't have plugins for. I'll give this project its own pytest configuration so it stops at its own root.All five tests pass and the lock is consistent. Next I'll run the three declared acceptance assertions from the application root, and check git status.The foundation for the `jq` interpreter is in place: the `jqi` package, a `pyproject.toml` with no runtime dependencies, a committed `uv.lock`, and a pytest suite. The three declared acceptance checks pass, and the 5 project tests pass under `pytest -q`.

RESULT: SUCCESS

FILES CHANGED:
- pyproject.toml
- uv.lock
- .gitignore
- jqi/__init__.py
- tests/test_foundation.py

SUMMARY:
- **Project manifest:** `pyproject.toml` is now named `jqi` (it was `jq`), requires Python 3.11 or newer, and has `dependencies = []`. pytest is a dev-group dependency only, added with `uv add --dev pytest` (pytest 9.2.0).
- **Lockfile:** `uv.lock` was generated by uv, and `uv lock --check` passes.
- **Package:** `jqi/__init__.py` exposes only `__version__ = "0.1.0"`. Later stories add the lexer, parser, compiler and builtins.
- **Tests:** `tests/test_foundation.py` has 5 tests covering the import location, the version, the exports, the empty runtime dependency list, and pytest as a dev-only dependency.
- **Acceptance checks:** I ran the three declared checks (`foundation-package`, `foundation-no-runtime-dependency`, `foundation-test-runner`) from the application root. All three pass.
- **`.gitignore`:** ignores `.venv/`, `__pycache__/`, `*.pyc` and `.pytest_cache/`.
- **`sources/`:** untouched.

Choices I made that you may want to change:
- **pytest config:** the parent directory has its own `pyproject.toml` with pytest options (`--maxprocesses`) that this project can't use. I added `[tool.pytest.ini_options] testpaths = ["tests"]` to this project's `pyproject.toml`, so pytest stops at this project's root.
- **`.gitignore`:** I added it because the stack requires `.venv` to stay out of Git.

BLOCKERS:
- The build block asked me to record the pipeline and module ownership in `ARCHITECTURE.md`. That file is under `targets/jq/blueprint/`, which is a protected Drydock path, so I did not edit it. It already contains this content, so nothing is missing from the spec itself.
- I did not run `bin/` launchers or the `check_environment.py` startup check. The architecture says this package has no third-party imports, so the check is not needed here.
- No Git commit was made, as the build instructions require.
