# FEATURE: Regular Expressions

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Match, split and substitute with regular expressions over the standard library engine. |
| Depends On  | FEATURE-Strings.md, FEATURE-Collections.md |
| Provides    | regex-builtins |
| Phase       | 2 |

## Purpose

Provide `test/1,2`, `match/1,2`, `capture/1,2`, `scan/1,2`, `split/2`, `splits/1,2`, `sub/2,3` and `gsub/2,3`.

## Behavior

A native `_match_impl(re; mode; testmode)` runs over Python `re`. All other builtins use the jq-level definitions in `sources/builtin.jq`.

`_match_impl` returns a boolean in test mode. Otherwise it returns an array of match objects. A match object has `offset`, `length`, `string` and `captures`. Each capture has `offset`, `length`, `string` and `name`, with `name` `null` when unnamed. An unmatched group has `offset` -1, `length` 0 and `string` `null`. Offsets and lengths count codepoints.

`split/1` keeps its literal-string meaning from the string builtins. Only `split/2` uses a regex.

### Flags

A `null` mode means no flags.

| Flag | Meaning |
|---|---|
| `g` | all non-overlapping matches |
| `i` | case insensitive |
| `x` | extended syntax: ignore whitespace and `#` comments (`re.VERBOSE`) |
| `n` | ignore empty matches |
| `s` | single-line anchors: `^` and `$` anchor the subject, which is the default behavior of `re` without `MULTILINE` |
| `m` | `.` also matches newlines (`re.DOTALL`) |
| `p` | both `s` and `m` |
| `l` | unsupported: runtime error |

Any other flag character raises `<flags> is not a valid modifier string`.

### Pattern translation

- `(?<name>...)` becomes `(?P<name>...)`. Lookbehind `(?<=` and `(?<!` is left unchanged.
- `\k<name>` becomes `(?P=name)`.
- An inline option toggle such as `(?i)` or `(?-i)` in the middle of a pattern applies to the rest of its enclosing group. Translate it to a scoped group `(?i:...)` or `(?-i:...)`.
- POSIX bracket classes such as `[[:alpha:]]` are translated to equivalent ranges, never passed to `re` unchanged.
- Escaped characters and character classes are scanned correctly, so that a literal `(?<` inside them is not rewritten.

### Errors

An invalid pattern, or a construct that `re` cannot express, raises a catchable runtime error (exit `5` when uncaught). A non-string subject raises `<type> (<value>) cannot be matched, as it is not a string`. A non-string pattern or flags value raises `<type> (<value>) is not a string`. No Python exception or traceback escapes.

## Programmatic Acceptance

=== AC regex-test ===
Intent: test honors the manual's flag examples, including inline option toggles and extended syntax.
Suite: scoped

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


assert run('test("foo")', "foo") == [True]
assert run('.[] | test("a b c # spaces are ignored"; "ix")', ["xabcd", "ABC"]) == [True, True]
assert run(r'test("a\\sb"; "x")', "a b") == [True]
words = ["test", "TEst", "teST", "TEST"]
assert run('.[] | test("(?i)te(?-i)st")', words) == [w[2:] == "st" for w in words]
=== END AC regex-test ===

=== AC regex-match ===
Intent: match and capture report codepoint offsets, named groups and unmatched groups as the manual shows.
Suite: scoped

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


def found(text, offset, length, captures):
    return {"offset": offset, "length": length, "string": text[offset:offset + length], "captures": captures}


def group(text, offset, length, name):
    return {"offset": offset, "length": length, "string": text[offset:offset + length], "name": name}


text = "abc abc"
assert run('match("(abc)+"; "g")', text) == [
    found(text, start, 3, [group(text, start, 3, None)]) for start in (0, 4)
]
text = "foo bar foo"
assert run('match("foo")', text) == [found(text, 0, 3, [])]
text = "foo bar FOO"
assert run('match(["foo", "ig"])', text) == [found(text, start, 3, []) for start in (0, 8)]
text = "foo bar foo foo  foo"
missing = {"offset": -1, "length": 0, "string": None, "name": "bar123"}
assert run('match("foo (?<bar123>bar)? foo"; "ig")', text) == [
    found(text, 0, 11, [group(text, 4, 3, "bar123")]),
    found(text, 12, 8, [missing]),
]
subject = "abc"
assert run('[match("."; "g")] | length', subject) == [len(subject)]
assert run('capture("(?<a>[a-z]+)-(?<n>[0-9]+)")', "xyzzy-14") == [{"a": "xyzzy", "n": "14"}]
=== END AC regex-match ===

=== AC regex-scan-split ===
Intent: scan, split/2 and splits produce the manual's streams and arrays.
Suite: scoped

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


assert run('scan("c")', "abcdefabc") == ["c", "c"]
assert run('scan("(a+)(b+)")', "abaabbaaabbb") == [["a", "b"], ["aa", "bb"], ["aaa", "bbb"]]
assert run('split(", *"; null)', "ab,cd, ef") == [["ab", "cd", "ef"]]
assert run('splits(", *")', "ab,cd,   ef, gh") == ["ab", "cd", "ef", "gh"]
assert run('splits(",? *"; "n")', "ab,cd ef,  gh") == ["ab", "cd", "ef", "gh"]
=== END AC regex-scan-split ===

=== AC regex-substitute ===
Intent: sub and gsub interpolate named captures and expand replacement streams, including inside walk.
Suite: scoped

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


assert run(r'sub("[^a-z]*(?<x>[a-z]+)"; "Z\(.x)"; "g")', "123abc456def") == ["ZabcZdef"]
assert run(r'[sub("(?<a>.)"; "\(.a|ascii_upcase)", "\(.a|ascii_downcase)")]', "aB") == [["AB", "aB"]]
assert run(r'gsub("(?<x>.)[^a]*"; "+\(.x)-")', "Abcabc") == ["+A-+a-"]
assert run('[gsub("p"; "a", "b")]', "p") == [["a", "b"]]
value = [{"_a": {"__b": 2}}]
program = 'walk( if type == "object" then with_entries( .key |= sub( "^_+"; "") ) else . end )'
assert run(program, value) == [[{"a": {"b": 2}}]]
=== END AC regex-substitute ===

=== AC regex-errors ===
Intent: Invalid patterns and unsupported flags are runtime errors that exit 5 and can be caught.
Suite: scoped

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(program, result.returncode, result.stdout, result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


for program in ('test("(")', 'test("a"; "l")', 'match("a"; "q")'):
    code, values = run(program, "a")
    assert code == 5, (program, code)
    assert values == [], values

marker = "caught"
code, values = run('try test("(") catch "caught"', "a")
assert code == 0, code
assert values == [marker]
=== END AC regex-errors ===

## User Acceptance

- None.

## Guardrails

- Use only `re` from the standard library; no third-party regex engine.
- Offsets count codepoints.
- Do not modify any file under `sources/`.
