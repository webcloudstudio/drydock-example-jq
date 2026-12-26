<!-- Compacted from ARCHITECTURE.md sha256=0fb62f29a92b19107aae5978eb29a77a22b3573082e242c13c8d459f8c213d76 on 2026-12-25 by drydock build agent -->

# ARCHITECTURE: jq (consumer contract)

- Executable: `./jq -c '<program>'` at application root. Reads JSON on stdin, writes compact JSON per output line.
- Launcher `jq`: uses `<root>/.venv/bin/python` if present (re-exec when `sys.prefix` differs), else `python3`. Calls `jqlib.check_environment.require_environment([])`, delegates to `jqlib.cli.main(argv) -> int`, exits with its return.
- Package `jqlib` (must not be named `jq`). Stdlib only at runtime. Nothing under `jqlib` reads `sources/` at run time.
- Pipeline: parse args -> tokenize (`jqlib.lexer.tokenize`) -> parse (`jqlib.parser.parse`) -> static checks -> decode stdin (`jqlib.jsonin.parse_stream`) -> evaluate generator (`jqlib.interp.run`) -> encode (`jqlib.jsonout.dumps`). Stages 2-4 complete before any input is evaluated.
- Module owners: cli (args, stdio, exit status; only module touching stdin/stdout), errors, values, jsonin, jsonout, lexer, parser, interp, prelude (jq-defined builtins as package text), paths, regex, dates.
- Errors (`jqlib.errors`):
  - `JqCompileError(message)`: `.message`, `exit_code = 3`.
  - `JqRuntimeError(value)`: `.value` (any jq value), `exit_code = 5`.
  - `BreakSignal(label)`: `.label`.
  - `HaltSignal(exit_code=0, message=None)`: `.exit_code`, `.message` (raw stderr text).
  - Break and halt derive from `Exception` only, never from the jq error classes.
- Values (`jqlib.values`): null=`None`, boolean=`bool`, number=`float` or `JqNumber(literal)` (float subclass, `.literal` keeps text; arithmetic yields plain float), string=`str`, array=`list`, object=`dict` with str keys, insertion ordered. Values are immutable by convention.
  - `type_name(v)` -> "null"|"boolean"|"number"|"string"|"array"|"object".
  - `is_truthy(v)`: false only for None and False.
- Verification: `pytest -q` (uv-managed `.venv`, `pyproject.toml`, committed `uv.lock`), Python >= 3.11.
