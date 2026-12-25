"""jqi: a standalone Python interpreter for the jq language.

Stage boundaries (each stage consumes only the public interface of earlier stages):

    program text -> jqi.lexer.tokenize -> jqi.parser.parse -> jqi.checks.check
                 -> jqi.interp.compile_program -> filter
    stdin text   -> jqi.jsonio.parse_stream -> filter -> jqi.jsonio.dumps -> stdout

Module ownership:

    jqi.values    jq value model, number formatting, type names, JqError
    jqi.jsonio    JSON reader and writer
    jqi.lexer     tokens and CompileError
    jqi.nodes     AST node types
    jqi.parser    grammar
    jqi.checks    static name resolution and constant checks
    jqi.interp    generator evaluator and builtin registration
    jqi.ops       operator semantics and value ordering
    jqi.builtins  native builtins and the package-owned jq prelude
    jqi.cli       argument handling, input/output loop, exit codes

Boundaries: stdin, stdout and stderr belong to jqi.cli; the process environment and the
clock belong to jqi.builtins. The package reads nothing from sources/ at run time.
"""
