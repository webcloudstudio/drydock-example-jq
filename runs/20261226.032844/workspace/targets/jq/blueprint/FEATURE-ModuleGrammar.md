---
drydock_blueprint_id: 4028551e-a1e5-49c8-a7a9-dd18b0bedf28
drydock_core_id: 4028551e-a1e5-49c8-a7a9-dd18b0bedf28
---
# FEATURE: Module Grammar

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Module, import and include syntax with static rejection and no filesystem access. |
| Depends On  | FEATURE-SyntaxErrors.md |
| Provides    | jqlang.module-grammar |
| Phase       | 1 |

## Purpose

Parse the module directives of `sources/parser.y` far enough to accept or reject them (story LANG-004). Module loading is out of scope.

## Grammar

A program is an optional `module` declaration, then zero or more imports, then the main query:

| Directive | Form |
|---|---|
| module | `module Query ;` |
| import | `import String as $NAME [Query] ;` or `import String as NAME [Query] ;` |
| include | `include String [Query] ;` |

A directive out of this order, a repeated `module`, or a missing `;` is a syntax error.

## Outcomes

| Program | Outcome |
|---|---|
| `module` with constant object metadata | accepted; the declaration has no effect and the program runs |
| `module` with non-constant metadata | exit `3` |
| `module` with constant non-object metadata | exit `3` |
| `import` or `include` with a non-constant path, such as an interpolation | exit `3` |
| `import` or `include` with invalid metadata | exit `3` |
| any well-formed `import` or `include` | exit `3` |
| `%::wat` | exit `3` |

A constant expression is a literal, an array or object built only from constants, or an arithmetic operation on constants. An expression that reads `.`, a variable or a function is not constant.

Diagnostics go to stderr. Their wording is never compared.

## Programmatic Acceptance

=== AC lang-004-module-accepted ===
Intent: A constant object module declaration is accepted and the program after it runs.

import json
import subprocess

payload = {"a": 1}
program = 'module {"name": "m", "version": 1}; .'
result = subprocess.run(["./jq", "-c", program], input=json.dumps(payload), capture_output=True, text=True, timeout=10)
print(result.stdout)
print(result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == payload
=== END AC lang-004-module-accepted ===

=== AC lang-004-loading-rejected ===
Intent: Well-formed import and include directives exit 3 even when a matching module file is in the working directory.

import os
import subprocess
import tempfile
from pathlib import Path

jq = os.path.abspath("jq")
programs = [
    'import "a" as a; .',
    'import "a" as $a; .',
    'include "a"; .',
    'include "a" {"search": "./"}; .',
    "module {}; module {}; .",
]
with tempfile.TemporaryDirectory() as workdir:
    Path(workdir, "a.jq").write_text("def f: 1;\n")
    Path(workdir, "a.json").write_text("{}\n")
    for program in programs:
        result = subprocess.run([jq, "-c", program], input="null", cwd=workdir, capture_output=True, text=True, timeout=10)
        print(program, result.returncode, result.stdout, result.stderr)
        assert result.returncode == 3, program
        assert result.stdout == "", program
=== END AC lang-004-loading-rejected ===

## User Acceptance

- None.

## Guardrails

- Never open, list or stat a module path, search path or home-directory file.
- Excluded loader cases in `sources/exclusions.txt` are not targets; do not implement module loading for them.
