---
drydock_blueprint_id: 56f73df8-d12b-4f5b-81a2-7d276cb41b0e
drydock_core_id: 56f73df8-d12b-4f5b-81a2-7d276cb41b0e
---
# FEATURE: Splitting and Regular Expressions

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Literal splitting and the regular expression builtins on the Python re module. |

## Purpose

Provide `jqlang.regex`: `split/1`, `split/2`, `splits`, `test`, `match`, `capture`, `scan`, `sub` and `gsub`.

## Behavior

### Literal split

- `split($s)` splits on the literal string `$s`.
  - An empty separator yields one string per codepoint.
  - An empty input yields `[]`.
  - A non-string input or separator raises.

### Match primitive

- `_match_impl(re; mode; testonly)` compiles the translated pattern and applies the flags.
  - `testonly` true yields a boolean.
  - Otherwise it yields an array of match objects.
- A match object has `offset`, `length`, `string` and `captures`.
- Each capture has `offset`, `length`, `string` and `name`. `name` is `null` for unnamed groups.
- A group that did not participate has `offset` -1, `length` 0 and `string` null.
- Offsets and lengths are codepoints.
- A non-string input or regex raises. Flags must be a string or `null`.

### Flags

| Flag | Meaning |
|---|---|
| `g` | all matches |
| `i` | ignore case |
| `x` | extended syntax (`re.VERBOSE`) |
| `n` | ignore empty matches |
| `s` | `^` matches only at the start; `$` matches at the end or before a final newline |
| `m` | `.` matches newlines (`re.DOTALL`) |
| `p` | both `s` and `m` |

Flag `l` and any unknown flag raise a runtime error.

### Pattern translation

- `(?<name>...)` becomes a Python named group, and `\k<name>` becomes a named backreference.
- An inline option group such as `(?i)` or `(?-i)` applies from its position to the end of the enclosing group. It is rewritten as a scoped group.
- A POSIX bracket class is translated only when `re` has an exact equivalent. Otherwise it raises; it is never passed to `re` as literal set members.
- A construct that `re` cannot reproduce raises a runtime error instead of returning a different match.
- An invalid pattern raises a runtime error, not a compile error.

### jq-level wrappers

- `test`, `match`, `capture`, `scan`, `split/2` and `splits` are defined as in `sources/builtin.jq`, including the `[regex, flags]` array forms.
- `splits` indexes the input with a `{start, end}` object, which behaves as a slice.
- `sub` and `gsub` keep the semantics of the `sources/builtin.jq` definitions:
  - Each replacement is evaluated with the named captures as its input.
  - The k-th output joins, for every match that has a k-th replacement, the preceding gap and that replacement, followed by the remaining tail.
  - With no output, the input is returned.
- The reference `sub` uses assignment operators. This story does not depend on `jqlang.assignment`, so implement the same accumulation without them.

## Programmatic Acceptance

=== AC regex-split-literal ===
Intent: Literal split yields one string per codepoint for an empty separator, yields an empty array for empty input, and raises for a non-string input.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value) + "\n", capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


assert run('split("")', "ab") == [["a", "b"]]
assert run('split(",")', "a,b") == [["a", "b"]]
assert run('split(",")', "") == [[]]

raised = subprocess.run(["./jq", "-c", 'split(",")'], input="5\n", capture_output=True, text=True)
print(raised.stdout)
print(raised.stderr, file=sys.stderr)
assert raised.returncode == 5, raised.returncode
=== END AC regex-split-literal ===

=== AC regex-match-examples ===
Intent: test, match and capture reproduce manual examples, including flags, inline options and an unmatched named group.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


assert run(r'.[] | test("a b c # spaces are ignored"; "ix")', ["xabcd", "ABC"]) == [True, True]
assert run(r'.[] | test("(?i)te(?-i)st")', ["test", "TEst", "teST", "TEST"]) == [True, True, False, False]

word = "abc"
text = " ".join([word, word])
expected = [
    {
        "offset": start,
        "length": len(word),
        "string": word,
        "captures": [{"offset": start, "length": len(word), "string": word, "name": None}],
    }
    for start in (0, len(word) + 1)
]
assert run(r'match("(abc)+"; "g")', text) == expected

first = "foo bar foo"
second = "foo  foo"
text = " ".join([first, second])
group = "bar"
name = "bar123"
expected = [
    {
        "offset": 0,
        "length": len(first),
        "string": first,
        "captures": [{"offset": text.index(group), "length": len(group), "string": group, "name": name}],
    },
    {
        "offset": len(first) + 1,
        "length": len(second),
        "string": second,
        "captures": [{"offset": -1, "length": 0, "string": None, "name": name}],
    },
]
assert run(r'match("foo (?<bar123>bar)? foo"; "ig")', text) == expected

key = "xyzzy"
number = "14"
assert run(r'capture("(?<a>[a-z]+)-(?<n>[0-9]+)")', "-".join([key, number])) == [{"a": key, "n": number}]
=== END AC regex-match-examples ===

=== AC regex-scan-split-sub ===
Intent: scan, splits, split/2, sub and gsub reproduce manual examples, including multi-output replacements.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


pairs = [["a", "b"], ["aa", "bb"], ["aaa", "bbb"]]
assert run(r'scan("(a+)(b+)")', "".join("".join(pair) for pair in pairs)) == pairs

parts = ["ab", "cd", "ef"]
assert run(r'split(", *"; null)', "ab,cd, ef") == [parts]

parts = ["ab", "cd", "ef", "gh"]
assert run(r'splits(", *")', "ab,cd,   ef, gh") == parts
assert run(r'splits(",? *"; "n")', "ab,cd ef,  gh") == parts

assert run(r'sub("[^a-z]*(?<x>[a-z]+)"; "Z\(.x)"; "g")', "123abc456def") == ["ZabcZdef"]
assert run(r'[sub("(?<a>.)"; "\(.a|ascii_upcase)", "\(.a|ascii_downcase)")]', "aB") == [["AB", "aB"]]
assert run(r'gsub("(?<x>.)[^a]*"; "+\(.x)-")', "Abcabc") == ["+A-+a-"]
assert run(r'[gsub("p"; "a", "b")]', "p") == [["a", "b"]]
=== END AC regex-scan-split-sub ===

=== AC regex-unsupported-flag ===
Intent: The unsupported longest-match flag raises a runtime error rather than returning a different match.

import json
import subprocess
import sys

result = subprocess.run(
    ["./jq", "-c", r'test("a"; "l")'], input=json.dumps("a"), capture_output=True, text=True
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 5, result.returncode
=== END AC regex-unsupported-flag ===

## User Acceptance

- None.

## Guardrails

- Use only the standard library `re` module.
- Never return a silently different match for an unsupported construct or flag.
- Do not modify any file under `sources/`.
