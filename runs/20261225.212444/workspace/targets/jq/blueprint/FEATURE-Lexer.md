# FEATURE: Lexer

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Tokenize jq programs, comments, strings, interpolation and escapes as lexer.l does. |

## Purpose

`sources/lexer.l` is the authority for tokens. The existing literal and identity behavior is
routed through this lexer.

## Interface

`jqi.lexer.tokenize(source: str) -> list` returns tokens in source order, with no end marker.
Each token has `kind`, `value` and its source position and line.

| Token | `kind` | `value` |
|-------|--------|---------|
| Identifier, including namespaced `a::b` | `IDENT` | the name |
| `.name` | `FIELD` | the name without the dot |
| `$name`, including `$a::b` | `BINDING` | the name without `$` |
| Number | `LITERAL` | the literal source text |
| `@name` | `FORMAT` | the name without `@` |
| String parts | `QQSTRING_START`, `QQSTRING_TEXT`, `QQSTRING_INTERP_START`, `QQSTRING_INTERP_END`, `QQSTRING_END` | decoded text for `QQSTRING_TEXT` |
| Unrecognized or mismatched character | `INVALID_CHARACTER` | the character |
| Keywords, operators and punctuation | the source text itself | the source text |

Keywords are `as`, `import`, `include`, `module`, `def`, `if`, `then`, `else`, `elif`, `and`,
`or`, `end`, `reduce`, `foreach`, `try`, `catch`, `label`, `break` and `$__loc__`. Operators
include `?//`, `//=`, `//`, `..`, `|=`, `+=`, `-=`, `*=`, `/=`, `%=`, `==`, `!=`, `<=` and `>=`.

## Rules

- The longest match wins. At equal length a keyword wins over `IDENT` or `BINDING`.
- A state stack tracks `()`, `[]`, `{}`, strings and interpolation. A closer that does not match
  the open state is `INVALID_CHARACTER`. Inside an interpolation, the matching `)` is
  `QQSTRING_INTERP_END`.
- Whitespace is space, tab, carriage return and newline.
- `#` starts a comment that ends at the newline. An odd number of backslashes before the newline
  continues the comment onto the next line.
- String text may arrive as several consecutive `QQSTRING_TEXT` tokens.
- String escapes follow JSON rules, including surrogate pairs. A high surrogate without its low
  surrogate is invalid. A lone low surrogate becomes U+FFFD.
- An invalid escape raises `jqi.errors.CompileError`, and `./jq` exits `3`.

## Programmatic Acceptance

=== AC lexer-slice ===
Intent: The corpus string escape cases pass, including rejection of an invalid escape.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\"(Aa|u.vw)"

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": f"{os.getcwd()}/jq"},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC lexer-slice ===

=== AC lexer-tokens ===
Intent: Multi-character operators, prefixed names and keyword-like identifiers follow longest match.

import sys

sys.path.insert(0, ".")
from jqi.lexer import tokenize

source = "?// //= // ? .. |= %= $__loc__ @base64 .foo $a::b a::b as assert $__loc__x .5 1.5e-3"
expected = [
    ("?//", "?//"),
    ("//=", "//="),
    ("//", "//"),
    ("?", "?"),
    ("..", ".."),
    ("|=", "|="),
    ("%=", "%="),
    ("$__loc__", "$__loc__"),
    ("FORMAT", "base64"),
    ("FIELD", "foo"),
    ("BINDING", "a::b"),
    ("IDENT", "a::b"),
    ("as", "as"),
    ("IDENT", "assert"),
    ("BINDING", "__loc__x"),
    ("LITERAL", ".5"),
    ("LITERAL", "1.5e-3"),
]
observed = [(token.kind, token.value) for token in tokenize(source)]
print(observed)
assert observed == expected
=== END AC lexer-tokens ===

=== AC lexer-state ===
Intent: Nested interpolation closes in the right state, mismatched closers are invalid, and only an odd run of backslashes continues a comment.

import sys

sys.path.insert(0, ".")
from jqi.lexer import tokenize

source = r'"x\(1 + ("y\(.a)"))z"'
kinds = [token.kind for token in tokenize(source)]
print(kinds)
assert kinds == [
    "QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_INTERP_START", "LITERAL", "+", "(",
    "QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_INTERP_START", "FIELD",
    "QQSTRING_INTERP_END", "QQSTRING_END", ")", "QQSTRING_INTERP_END",
    "QQSTRING_TEXT", "QQSTRING_END",
]

for bad in ("(]", "[}", "{)", ")", "}", "&"):
    assert "INVALID_CHARACTER" in [token.kind for token in tokenize(bad)], bad

backslash = "\\"
odd = "1 # x " + backslash + "\n2\n3"
even = "1 # x " + backslash * 2 + "\n2\n3"
assert [token.value for token in tokenize(odd)] == ["1", "3"]
assert [token.value for token in tokenize(even)] == ["1", "2", "3"]
=== END AC lexer-state ===

=== AC lexer-strings ===
Intent: Valid escapes decode as JSON does, and invalid escapes are compile errors with exit 3.

import json
import subprocess
import sys

sys.path.insert(0, ".")
from jqi.errors import CompileError
from jqi.lexer import tokenize

source = r'"a\tb\"c\\d\/e\u0041\ud83d\ude00"'
decoded = "".join(t.value for t in tokenize(source) if t.kind == "QQSTRING_TEXT")
assert decoded == json.loads(source)

for bad in (r'"\v"', r'"\x41"', r'"\u12"'):
    try:
        tokenize(bad)
    except CompileError:
        pass
    else:
        raise AssertionError(f"accepted {bad}")
    result = subprocess.run(["./jq", "-c", bad], input="null", capture_output=True, text=True)
    print(bad, result.returncode, result.stderr)
    assert result.returncode == 3, result.returncode
    assert result.stdout == ""
=== END AC lexer-strings ===

=== AC lexer-corpus ===
Intent: Every runnable corpus program that must compile tokenizes without an invalid character.

import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
sys.path.insert(0, ".")
import run_conformance as harness
from jqi.lexer import tokenize

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
bad = []
for case in cases:
    if case.expect_failure or case.line in excluded:
        continue
    try:
        kinds = [token.kind for token in tokenize(case.program)]
    except Exception as exc:
        bad.append((case.line, repr(exc)))
        continue
    if "INVALID_CHARACTER" in kinds:
        bad.append((case.line, case.program))
print(f"{len(bad)} programs failed to tokenize")
print(bad[:20])
assert not bad
=== END AC lexer-corpus ===

## User Acceptance

- None.

## Guardrails

- Compile failures exit `3`, never `5`.
- Do not edit `sources/lexer.l` or any other file under `sources/`.
