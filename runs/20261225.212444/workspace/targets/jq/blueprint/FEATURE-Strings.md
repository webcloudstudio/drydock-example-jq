# FEATURE: String Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Split, join, trim, search and convert Unicode strings. |
| Depends On  | FEATURE-Conversion.md |
| Provides    | string-builtins |
| Phase       | 2 |

## Purpose

Provide `split/1`, `join/1`, `trim`, `ltrim`, `rtrim`, `ltrimstr/1`, `rtrimstr/1`, `trimstr/1`, `startswith/1`, `endswith/1`, `indices/1`, `index/1`, `rindex/1`, `_strindices/1`, `explode`, `implode`, `ascii_downcase` and `ascii_upcase`.

## Behavior

`join`, `ltrimstr`, `rtrimstr`, `trimstr`, `indices`, `index`, `rindex`, `ascii_downcase` and `ascii_upcase` use the definitions in `sources/builtin.jq`. The rest are native builtins in the builtin registry.

- All offsets and lengths count Unicode codepoints.
- `_strindices` finds every start position, including overlapping matches. An empty needle gives `[]`.
- `indices` on arrays uses `.[$i]`, so sub-array search also reports overlapping positions.
- `split(sep)` splits on a literal string. An empty separator splits into codepoints. An empty input gives `[]`.
- `trim`, `ltrim` and `rtrim` strip exactly the Unicode White_Space set: U+0009 to U+000D, U+0020, U+0085, U+00A0, U+1680, U+2000 to U+200A, U+2028, U+2029, U+202F, U+205F and U+3000. Python's `str.strip()` uses a different set and must not be used without an explicit argument.
- `explode` gives codepoint numbers.
- `implode` truncates non-integer numbers toward zero. Values below 0, above 1114111, or in 55296 to 57343 become U+FFFD.
- `ascii_downcase` and `ascii_upcase` change only ASCII letters.

### Errors

Messages are catchable runtime errors with these texts, where `<type> (<value>)` uses the shared jq error rendering.

| Builtin | Condition | Message |
|---|---|---|
| `trim`, `ltrim`, `rtrim` | non-string input | `trim input must be a string` |
| `startswith`, `ltrimstr` | non-string input or argument | `startswith() requires string inputs` |
| `endswith`, `rtrimstr` | non-string input or argument | `endswith() requires string inputs` |
| `_strindices` | non-string input | `<type> (<value>) cannot be searched, as it is not a string` |
| `_strindices` | non-string argument | `<type> (<value>) is not a string` |
| `implode` | non-array input | `implode input must be an array` |
| `implode` | non-numeric or NaN element | `<type> (<value>) can't be imploded, unicode codepoint needs to be numeric` |
| `explode` | non-string input | `explode input must be a string` |
| `split` | non-string input or separator | `split input and separator must be strings` |

`join` errors come from `+`, as its definition implies.

## Programmatic Acceptance

=== AC strings-corpus ===
Intent: The corpus cases for splitting, joining, trimming, searching and codepoint conversion pass, including error texts.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(\[\.\[\] ?\| ?split|split\(""\)|\[\.\[\]\|(ltrimstr|rtrimstr|trimstr|startswith|endswith)|indices|index\(|trim, |ascii_upcase|join|implode|\.\[\] \| join|\[\.\[\]\|join|try join|map\(try implode|try 0\[implode\]|map\(trim\)|try trim|\[\(index\(|\[ index\(|try _strindices|\.\[:rindex|try ltrimstr|\.\[\] as \[\$x, \$y\] \| try)'

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": os.path.abspath("jq")},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC strings-corpus ===

=== AC strings-manual ===
Intent: Search, join and codepoint builtins give the manual's results, and overlapping matches are all reported.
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


hay, needle = "aaaa", "aa"
positions = [i for i in range(len(hay)) if hay.startswith(needle, i)]
assert run('indices("aa")', hay) == [positions]

text = "a,b, cd, efg, hijk"
assert run('[indices(", "), index(", "), rindex(", ")]', text) == [[[3, 7, 12], 3, 12]]
numbers = [0, 1, 2, 3, 1, 4, 2, 5, 1, 2, 6, 7]
assert run("[index([1,2]), rindex([1,2])]", numbers) == [[1, 8]]

parts = ["a", "b,c,d", "e"]
assert run('join(", ") | split(", ")', parts) == [parts]
mixed = ["a", 1, 2.3, True, None, False]
assert run('join(" ") | split(" ")', mixed) == [["a", "1", "2.3", "true", "", "false"]]

word = "foobar"
assert run("explode", word) == [[ord(c) for c in word]]
assert run("explode | implode", word) == [word]
=== END AC strings-manual ===

## User Acceptance

- None.

## Guardrails

- Offsets count codepoints, never UTF-8 bytes.
- Do not modify any file under `sources/`.
- Use only the Python standard library.
