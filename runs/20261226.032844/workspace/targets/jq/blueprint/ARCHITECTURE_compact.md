<!-- Compacted from ARCHITECTURE.md sha256=8d1889462dbdd74076a06eedb137bb9176e12c8eff2ba51552a6630d3545d400 on 2026-12-25 by drydock build agent -->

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
