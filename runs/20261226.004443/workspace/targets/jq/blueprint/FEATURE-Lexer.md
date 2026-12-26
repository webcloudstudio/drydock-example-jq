---
drydock_blueprint_id: 1baebae8-e1da-45af-ba4f-103363d560d5
drydock_core_id: 1baebae8-e1da-45af-ba4f-103363d560d5
---
# FEATURE: Lexer

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Tokenization of jq programs following sources/lexer.l. |

## Purpose

`jqlib.lexer` turns program text into the token sequence the parser consumes. `sources/lexer.l` is the authority.

## Interface

`jqlib.lexer.tokenize(source: str) -> list` returns tokens in source order, with no end marker. Each token has `kind`, `value` and `pos` (character offset in `source`).

| `kind` | `value` |
|---|---|
| `IDENT` | Name, including any `::` namespaces |
| `FIELD` | Name without the leading `.` |
| `BINDING` | Name without the leading `$`, including namespaces |
| `FORMAT` | Name without the leading `@` |
| `LITERAL` | Number text exactly as written |
| `QQSTRING_START`, `QQSTRING_END` | The quote |
| `QQSTRING_TEXT` | Decoded string content |
| `QQSTRING_INTERP_START`, `QQSTRING_INTERP_END` | The source text `\(` or `)` |
| `INVALID_CHARACTER` | The offending character |
| Keyword or operator text | The same text |

Keywords: `as import include module def if then else elif and or end reduce foreach try catch label break`, plus `$__loc__`.

Operators and punctuation: `!= == // |= += -= *= /= %= //= <= >= .. ?// . ? = ; , : | + - * / % $ < > [ ] { } ( )`.

`true`, `false`, `null` and `not` are `IDENT`.

## Matching Rules

- The longest match wins. At equal length a keyword beats `IDENT`, and `$__loc__` beats `BINDING`.
- A number is `([0-9]+(\.[0-9]*)?|\.[0-9]+)([eE][+-]?[0-9]+)?`.
- Space, tab, carriage return and newline separate tokens.
- Any other unmatched character yields `INVALID_CHARACTER`.

## State Stack

- `(`, `[`, `{`, a string and an interpolation each push a state. The matching closer pops it.
- A closer that does not match the current state, including one with an empty stack, yields `INVALID_CHARACTER` and pops nothing.
- Inside a string only `\(`, `"`, escapes and plain text are recognized, so `#` is ordinary text.
- Inside `\( )` the normal rules apply, including nested strings. Its closing `)` returns to the enclosing string.

## Comments

`#` outside a string starts a comment that ends at a newline. If the newline is preceded by an odd number of backslashes, the next line is also comment.

## Strings

- Escapes follow JSON: `\"`, `\\`, `\/`, `\b`, `\f`, `\n`, `\r`, `\t` and `\uXXXX`.
- A surrogate pair becomes one code point and a lone surrogate becomes U+FFFD.
- Any other escape, or `\u` without four hex digits, raises `JqCompileError`.
- Raw newlines and other raw characters are kept as text.
- An unterminated string or bracket produces no closing token. The parser rejects it.

## Programmatic Acceptance

=== AC lexer-operators ===
Intent: Every operator, punctuation mark and keyword tokenizes as itself, using the longest match.

import sys

sys.path.insert(0, ".")
from jqlib.lexer import tokenize

operators = "!= == // |= += -= *= /= %= //= <= >= .. ?// . ? = ; , : | + - * / % $ < >".split()
keywords = "as import include module def if then else elif and or end reduce foreach try catch label break $__loc__".split()
brackets = "( [ { } ] )".split()
for expected in (operators, keywords, brackets):
    kinds = [t.kind for t in tokenize(" ".join(expected))]
    assert kinds == expected, kinds

assert [t.kind for t in tokenize("?//.//=..")] == ["?//", ".", "//=", ".."]
=== END AC lexer-operators ===

=== AC lexer-names ===
Intent: Names, fields, namespaced bindings, formats and literals carry the right text.

import sys

sys.path.insert(0, ".")
from jqlib.lexer import tokenize

source = ".foo $a::b @base64 1.50e+2 .5 c::d asx $__locx $if .if true"
tokens = [(t.kind, t.value) for t in tokenize(source)]
expected = [
    ("FIELD", "foo"),
    ("BINDING", "a::b"),
    ("FORMAT", "base64"),
    ("LITERAL", "1.50e+2"),
    ("LITERAL", ".5"),
    ("IDENT", "c::d"),
    ("IDENT", "asx"),
    ("BINDING", "__locx"),
    ("BINDING", "if"),
    ("FIELD", "if"),
    ("IDENT", "true"),
]
assert tokens == expected, tokens

assert [t.kind for t in tokenize(".E-1")] == ["FIELD", "-", "LITERAL"]
assert [t.kind for t in tokenize("$$$$v")] == ["$", "$", "$", "BINDING"]
=== END AC lexer-names ===

=== AC lexer-strings ===
Intent: Nested interpolation tokenizes with correct nesting and string escapes decode by JSON rules.

import json
import sys

sys.path.insert(0, ".")
from jqlib.errors import JqCompileError
from jqlib.lexer import tokenize

tokens = tokenize(r'"a\("b\(.c)#")d"')
kinds = [t.kind for t in tokens]
expected = [
    "QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_INTERP_START",
    "QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_INTERP_START",
    "FIELD", "QQSTRING_INTERP_END", "QQSTRING_TEXT", "QQSTRING_END",
    "QQSTRING_INTERP_END", "QQSTRING_TEXT", "QQSTRING_END",
]
assert kinds == expected, kinds
assert [t.value for t in tokens if t.kind == "QQSTRING_TEXT"] == ["a", "b", "#", "d"]

text = "q\" b\\ n\n t\t r\r f\f b\b u\u03bc p\U0001F600 z\x00"
parts = tokenize(json.dumps(text))
decoded = "".join(t.value for t in parts if t.kind == "QQSTRING_TEXT")
assert decoded == text, repr(decoded)

for bad in (r'"u\vw"', r'"\ "', r'"\u12"'):
    try:
        tokenize(bad)
    except JqCompileError:
        continue
    raise AssertionError(f"invalid escape accepted: {bad}")
=== END AC lexer-strings ===

=== AC lexer-comments-closers ===
Intent: Comments continue only after an odd number of backslashes, and a mismatched closer is an invalid character.

import sys

sys.path.insert(0, ".")
from jqlib.lexer import tokenize

source = "1 # a \\\n2\n3 # b \\\\\n4 # c \\\\\\\r\n5\n6"
values = [t.value for t in tokenize(source)]
assert values == ["1", "3", "4", "6"], values

for bad in ("(]", ")", "[}", "{)"):
    kinds = [t.kind for t in tokenize(bad)]
    assert kinds[-1] == "INVALID_CHARACTER", (bad, kinds)
assert [t.kind for t in tokenize("`")] == ["INVALID_CHARACTER"]
=== END AC lexer-comments-closers ===

## User Acceptance

- None.

## Guardrails

- Follow `sources/lexer.l`; do not read it or any other file under `sources/` at run time.
- An invalid escape is a compile failure, never a run-time error or traceback.
