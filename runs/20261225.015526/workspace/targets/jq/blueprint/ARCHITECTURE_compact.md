<!-- Compacted from ARCHITECTURE.md sha256=e132a10a1c8c8f1ab188cafa81e5950e4e23c10b70ab0312db42df4c68c34a8d on 2026-12-24 by drydock build agent -->

# ARCHITECTURE: jq Interpreter (compact)

- Product: executable `jq` at application root, invoked `./jq -c '<program>'`; Python >=3.11, stdlib only at runtime; reads JSON on stdin, writes one compact JSON value per line per output.
- Package `jqi/` with `jqi/__init__.py`; `pyproject.toml` name `jqi`, empty runtime `dependencies`, pytest only in dev group; committed `uv.lock`; tests in `tests/`, run by `pytest -q`; `.venv` via `uv venv`. The `jq` root executable is not created by the foundation story.
- Pipeline: lex -> parse (AST) -> static resolution -> compile to generator closures -> evaluate each stdin JSON value -> compact encode stdout.
- Exit codes: 0 completed; 3 compile failure (steps 1-4); 5 uncaught runtime error (step 5). Diagnostics to stderr only.
- Value model: null=`None`; boolean=`bool` (never a number); number=`float` or `jqi.values.JNum` (float subclass carrying source literal); string=`str`; array=`list`; object=`dict` with `str` keys, insertion order. Values immutable by convention.
- Evaluation: `values(value, env)` yields outputs lazily in order (backtracking = resuming); `paths(value, path, env)` yields `(output, path)` or `None` path. Yielded outputs stay valid if a later step raises. Environment immutable; new bindings create new env.
- Module ownership: `jqi/values.py` JNum; `jqi/encoder.py` `dumps`; `jqi/decoder.py` `read_values`, `JsonError`; `jqi/errors.py` `CompileError`, `JqError`, error descriptions; `jqi/lexer.py`; `jqi/parser.py`; `jqi/compiler.py`; `jqi/ops/` (access, objects, arithmetic, comparison, interpolation); `jqi/builtins` `register` + native builtins; `jqi/prelude.py` jq-source builtins; `jqi/main.py` args, input loop, output, exit codes (only module reading stdin / writing program output); `jq` delegates to `jqi/main.py`.
- Each module is created by the first story that needs it. No persistence, configuration, file-store, or external-service boundary.
- Guardrails: no third-party jq implementation/binding; never run system `jq`; never write/modify/regenerate/substitute any file under `sources/`; no network or package install at run time; preserve generator order, multiplicity, backtracking, partial output before a runtime error; keep 3 and 5 distinct.
