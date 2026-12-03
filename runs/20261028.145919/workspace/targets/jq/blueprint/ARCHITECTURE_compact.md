<!-- Compacted from ARCHITECTURE.md sha256=67f41aee3510051129bfd19baddad26b11ae3479571be1cf23c3fa1ab5a405ac on 2026-10-28 by drydock build agent -->

Package `jq_interpreter` exposes distinct `CompileError` and interpreter `RuntimeError` contracts; `lexer.tokenize`, `parser.parse`, and lazy `evaluator.evaluate` boundaries; immutable lexical environments; builtin registration; and a command entry point mapping compile/runtime failures to exit codes 3/5. Root executable `jq` is required. Standard library only.
