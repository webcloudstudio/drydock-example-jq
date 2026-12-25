---
drydock_blueprint_id: 772e6e72-9d98-4b4f-af6e-334ba699d8af
drydock_core_id: 772e6e72-9d98-4b4f-af6e-334ba699d8af
---
# FEATURE: Lexer

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Tokenization of jq programs as defined by upstream lexer.l. |
| Depends On  | ARCHITECTURE.md, FEATURE-NumbersAndOutput.md |
| Provides    | jqi.lexer.tokenize |
| Phase       | 1 |

## Purpose

Turn a jq program into tokens. `sources/lexer.l` is the authority: the longest match wins, and among equal lengths the earlier rule wins.

## Interface

`jqi.lexer.tokenize(program)` returns a list of tokens, with no end-of-input token. Each token has `kind`, `value`, `start`, `end` and `line`. `start` and `end` are character offsets, with `end` exclusive. `line` is the 1-based line of `start`, which `$__loc__` uses.

A lexical failure raises `jqi.errors.CompileError`.

| Kind | Value |
|---|---|
| `IDENT` | the name, including any `::` namespaces |
| `FIELD` | the name without the leading `.` |
| `BINDING` | the name without the leading `$` |
| `FORMAT` | the name without the leading `@` |
| `LITERAL` | a `JNum` that keeps the source spelling |
| `QQSTRING_TEXT` | the decoded text |
| `QQSTRING_START`, `QQSTRING_INTERP_START`, `QQSTRING_INTERP_END`, `QQSTRING_END` | `None` |
| keywords, operators and punctuation | `None`; `kind` is the exact spelling |

The keywords are `as import include module def if then else elif and or end reduce foreach try catch label break $__loc__`. `true`, `false` and `null` are `IDENT`.

The multi-character operators are `!= == // |= += -= *= /= %= //= <= >= .. ?//`. The single characters are `. ? = ; , : | + - * / % $ < > [ ] { } ( )`.

## Behavior

- Whitespace is space, carriage return, newline and tab.
- A number is `([0-9]+(\.[0-9]*)?|\.[0-9]+)([eE][+-]?[0-9]+)?`.
- A state stack tracks parentheses, brackets, braces, string interpolation, strings and comments. A closer that does not match the innermost opener is an invalid character.
- `#` starts a comment outside strings. The comment ends at a newline. An odd number of backslashes before the newline continues it onto the next line.
- Inside a string, `\(` starts an interpolation and its matching `)` returns to the string. A run of raw characters is one text token. A run of escapes is one text token decoded with JSON string rules. An invalid escape is a compile error.
- An unterminated string or an unclosed bracket yields the tokens read so far, and the parser rejects the program.

## Programmatic Acceptance

=== AC lexer-tokens ===
Intent: Keywords, names and multi-character operators split by longest match, and name tokens drop their prefixes.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.lexer import tokenize

tokens = tokenize(".foo ?// $__loc__ != $a | m::f //= .. |= .if ? @base64")
kinds = [token.kind for token in tokens]
assert kinds == ["FIELD", "?//", "$__loc__", "!=", "BINDING", "|", "IDENT",
                 "//=", "..", "|=", "FIELD", "?", "FORMAT"], kinds
assert tokens[0].value == "foo"
assert tokens[4].value == "a"
assert tokens[6].value == "m::f"
assert tokens[10].value == "if"
assert tokens[12].value == "base64"

assert [t.kind for t in tokenize(".E-1")] == ["FIELD", "-", "LITERAL"]
assert [t.kind for t in tokenize("asx as $__loc__x true")] == ["IDENT", "as", "BINDING", "IDENT"]
assert [t.kind for t in tokenize("$$$$v")] == ["$", "$", "$", "BINDING"]
=== END AC lexer-tokens ===

=== AC lexer-literals-and-positions ===
Intent: Number literals keep their spelling and tokens record their offset and line.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.lexer import tokenize
from jqi.values import JNum

source = "1.000 100e-2 9E999999999 .5 1."
tokens = tokenize(source)
assert [t.kind for t in tokens] == ["LITERAL"] * 5
assert all(isinstance(t.value, JNum) for t in tokens)
assert [t.value.literal for t in tokens] == source.split()

program = "1 |\n$__loc__"
last = tokenize(program)[-1]
assert last.line == 2
assert last.start == program.index("$")
assert last.end == len(program)
=== END AC lexer-literals-and-positions ===

=== AC lexer-strings ===
Intent: Interpolation nests inside a string and escaped text decodes back to the original characters.

import json
import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.lexer import tokenize

tail = "b#\n\t\"\\\u03bc"
program = '"a\\(1+[(2)])' + json.dumps(tail)[1:]
tokens = tokenize(program)
kinds = [t.kind for t in tokens]
split = kinds.index("QQSTRING_INTERP_END")
assert kinds[:split] == ["QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_INTERP_START",
                         "LITERAL", "+", "[", "(", "LITERAL", ")", "]"], kinds
assert kinds[-1] == "QQSTRING_END"
assert tokens[1].value == "a"
assert set(kinds[split + 1:-1]) == {"QQSTRING_TEXT"}
assert "".join(t.value for t in tokens[split + 1:-1]) == tail
=== END AC lexer-strings ===

=== AC lexer-comments ===
Intent: A comment continues past a newline only after an odd number of backslashes.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.lexer import tokenize

backslash = "\\"
for count in [0, 1, 2, 3]:
    program = "1 # note " + backslash * count + "\n2\n3"
    numbers = [float(t.value) for t in tokenize(program)]
    expected = [1, 3] if count % 2 else [1, 2, 3]
    assert numbers == expected, (count, numbers)
=== END AC lexer-comments ===

=== AC lexer-rejections ===
Intent: Invalid characters, mismatched closers and invalid escapes are compile errors.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.errors import CompileError
from jqi.lexer import tokenize

for program in [")", "(]", "[}", "{)", "!", "`", "\\", r'"u\vw"', r'"\ "', r'"\u12"', r'"\(1]"']:
    try:
        tokenize(program)
    except CompileError:
        continue
    raise AssertionError("accepted: " + repr(program))
=== END AC lexer-rejections ===

## User Acceptance

- None.

## Guardrails

- Follow `sources/lexer.l`; do not add token forms it does not define.
- A lexical failure is a compile error, never a runtime error.
- Do not read any file while tokenizing.
