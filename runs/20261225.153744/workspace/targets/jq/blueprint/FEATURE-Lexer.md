---
drydock_blueprint_id: 04e8aad0-a8d7-42d4-a4fb-f42c4679fded
drydock_core_id: 04e8aad0-a8d7-42d4-a4fb-f42c4679fded
---
# FEATURE: Lexer

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Tokenizer for jq programs that follows sources/lexer.l. |
| Depends On  | FEATURE-JsonValues.md |
| Provides    | jqi.lexer.tokenize |
| Phase       | 1 |

## Purpose

Turn program text into tokens with source positions, exactly as `sources/lexer.l` does.

## Interface

`jqi.lexer.tokenize(source: str) -> list[Token]`. The list ends with one `EOF` token.

`Token` has `kind`, `value`, `start`, `end` (character offsets) and `line` (1-based).

| `kind` | `value` |
|---|---|
| `IDENT` | Name, possibly module-qualified with `::` |
| `FIELD` | Name without the dot |
| `BINDING` | Name without `$` |
| `FORMAT` | Name without `@` |
| `LITERAL` | `jqi.values.Number` holding the source text |
| `QQSTRING_TEXT` | Decoded text |
| `QQSTRING_START`, `QQSTRING_INTERP_START`, `QQSTRING_INTERP_END`, `QQSTRING_END`, `INVALID_CHARACTER`, `EOF` | `None` |
| Keywords, operators and punctuation | The kind is the source text, such as `as`, `?//`, `//=`, `(` or `$__loc__`; value `None` |

`jqi.lexer.CompileError` is the single compile error type of the front end.

## Rules

- Longest match wins; on a tie the earlier rule in `sources/lexer.l` wins. So `and` is a keyword, `andy` and `as::b` are identifiers, `.and` is a `FIELD`, and `$__loc__x` is a `BINDING`.
- `true`, `false` and `null` are identifiers.
- A state stack tracks parentheses, brackets, braces, strings and interpolation. A closing delimiter that does not match the open state yields `INVALID_CHARACTER`. Interpolation may nest.
- A comment runs from `#` to end of line. It continues onto the next line when it ends in an odd number of backslashes. LF and CRLF both end a line.
- Inside a string, a run of adjacent escapes is one `QQSTRING_TEXT`, decoded with `jqi.jsonio` JSON rules. An invalid escape raises `CompileError`.
- A character no rule matches yields `INVALID_CHARACTER`. The parser rejects it.

## Programmatic Acceptance

=== AC lexer-operators ===
Intent: Multi-character operators, bindings, fields and literals are tokenized by longest match.

import sys

sys.path.insert(0, ".")
from jqi.lexer import tokenize

literal = "1.5e+3"
tokens = tokenize(". as [$a] ?// $b | .c //= " + literal)
kinds = [token.kind for token in tokens]
expected = [".", "as", "[", "BINDING", "]", "?//", "BINDING", "|", "FIELD", "//=", "LITERAL", "EOF"]
assert kinds == expected, kinds
names = [token.value for token in tokens if token.kind in ("BINDING", "FIELD")]
assert names == ["a", "b", "c"], names
assert tokens[-2].value == float(literal) and tokens[-2].value.literal == literal
=== END AC lexer-operators ===

=== AC lexer-words ===
Intent: Keywords, identifiers, qualified names, fields, bindings and formats are told apart.

import sys

sys.path.insert(0, ".")
from jqi.lexer import tokenize

kinds = [t.kind for t in tokenize("and andy as::b $__loc__ $__loc__x .and @base64d true")]
expected = ["and", "IDENT", "IDENT", "$__loc__", "BINDING", "FIELD", "FORMAT", "IDENT", "EOF"]
assert kinds == expected, kinds
=== END AC lexer-words ===

=== AC lexer-interpolation ===
Intent: Nested interpolation and escapes produce the string token sequence with decoded text.

import sys

sys.path.insert(0, ".")
from jqi.lexer import tokenize

tokens = tokenize(r'"a\n\(1 + "b\(2)")c"')
kinds = [t.kind for t in tokens]
start, text, end = "QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_END"
opening, closing = "QQSTRING_INTERP_START", "QQSTRING_INTERP_END"
expected = [start, text, text, opening, "LITERAL", "+", start, text, opening, "LITERAL",
            closing, end, closing, text, end, "EOF"]
assert kinds == expected, kinds
texts = [t.value for t in tokens if t.kind == text]
newline = chr(10)
assert texts == ["a", newline, "b", "c"], texts
=== END AC lexer-interpolation ===

=== AC lexer-comments ===
Intent: An odd number of trailing backslashes continues a comment and an even number does not.

import sys

sys.path.insert(0, ".")
from jqi.lexer import tokenize

lines = ["1 # first \\", "still comment", "+ 2 # second \\\\", "- 3"]
kinds = [t.kind for t in tokenize("\n".join(lines))]
assert kinds == ["LITERAL", "+", "LITERAL", "-", "LITERAL", "EOF"], kinds
=== END AC lexer-comments ===

=== AC lexer-invalid ===
Intent: Invalid escapes raise CompileError and a mismatched closer is an invalid character.

import sys

sys.path.insert(0, ".")
from jqi.lexer import CompileError, tokenize

for source in [r'"u\vw"', r'"\ "', r'"\u12"']:
    try:
        tokenize(source)
    except CompileError:
        continue
    raise AssertionError(("accepted", source))

for source in ["(]", "[}", "}", "^"]:
    kinds = [t.kind for t in tokenize(source)]
    assert "INVALID_CHARACTER" in kinds, (source, kinds)
=== END AC lexer-invalid ===

=== AC lexer-positions ===
Intent: Tokens carry offsets and line numbers for later stages.

import sys

sys.path.insert(0, ".")
from jqi.lexer import tokenize

first, second = ".a", ".c"
source = first + "\n  " + second
token = tokenize(source)[1]
assert source[token.start:token.end] == second, (token.start, token.end)
assert token.line == 2, token.line
=== END AC lexer-positions ===

## User Acceptance

- None.

## Guardrails

- `sources/lexer.l` is the authority. Do not read it at run time.
