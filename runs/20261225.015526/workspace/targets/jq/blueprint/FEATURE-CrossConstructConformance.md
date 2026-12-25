---
drydock_blueprint_id: 33df1dc8-05e5-4659-a02a-600e82e35682
drydock_core_id: 33df1dc8-05e5-4659-a02a-600e82e35682
---
# FEATURE: Cross-Construct Conformance

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Make the corpus cases that combine constructs from several stories pass together. |
| Depends On  | FEATURE-Introspection.md, FEATURE-SqlOperators.md, FEATURE-Math.md, FEATURE-DepthLimits.md, FEATURE-Collections.md, FEATURE-Ordering.md, FEATURE-Strings.md, FEATURE-Search.md, FEATURE-Formats.md, FEATURE-Dates.md, FEATURE-Assignment.md, FEATURE-DestructuringAlternatives.md |
| Provides    | cross-construct-conformance |
| Phase       | 1 |

## Purpose

Fix the seams between capabilities. The selectors below cover corpus programs that the per-story selectors in the governed story guidance do not reach. Overlap with other stories is harmless.

## Trigger

All listed dependencies are built.

## Behavior

Each selected case behaves as `sources/jq.test` records it. No new language feature is introduced. A failure is fixed in the module that owns the construct, without changing that module's declared interface.

Seams to check:

- `have_decnum` is `false`: arithmetic, `tostring`, `tojson`, `abs` and `length` on large literals use doubles, while unmodified literals keep their spelling on stdout.
- `try` and `catch` combined with `error`, conditionals, `$__loc__`, optional `?` and update assignment.
- Keywords used as object keys, variable names and label names.
- NaN and fractional indexes and slices.
- `walk` with `IN`, and `abs` or `length` with `unique`.
- Error message text where a case catches and prints it.

If another corpus case is found that no earlier selector reaches, add its program to one of these selectors. Do not replace the selectors with an unfiltered run.

Compile-rejection (`%%FAIL`) cases, regular expressions and streaming belong to other stories and are not selected here.

## Reads

`sources/jq.test` through the supplied harness only.

## Writes

Corrections to existing interpreter modules.

## Programmatic Acceptance

=== AC cross-numbers ===
Intent: Number literal, double precision and have_decnum cases pass with all constructs combined.
Suite: scoped

import json
import os
import subprocess
import sys

SELECT = "|".join([
    r'have_decnum',
    r'^map\(abs == length\)',
    r'^map\((f?abs)\)$',
    r'^abs$',
    r'^map\(\. == 1\)$',
    r'^\.\[\] as \$n \| \$n\+0',
    r'^1e\+0\+0\.001e3$',
    r'^\(1e999999999, ',
    r'^\{x:-1\},',
    r'^\.e0, ',
    r'^\. \|= try ',
])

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC cross-numbers ===

=== AC cross-errors ===
Intent: Nested try, catch, error and optional cases pass when combined with other constructs.
Suite: scoped

import json
import os
import subprocess
import sys

SELECT = "|".join([
    r'^try \(try error',
    r'^try \(\(try error',
    r'^try \(\["hi","ho"\]',
    r'^"foo" \| try ',
    r'^\.\[\]\|\(try ',
    r'^try -\.',
    r'^try \(\.-\.\)',
    r'^try \(1[/%]',
    r'^try \(0/0\)',
    r'^try error\("',
    r'^\[\.\[\]\|try if ',
    r'^\[\[\.\[\]\|\[\.a,\.a\]\]\?\]$',
    r'^\[if error ',
    r'^try \["OK", \(\.\[\] \| error\)\]',
    r'^map\(try \.a',
    r'^first\(\.\?,\.\?\)$',
    r'^\{foo: "bar"\} \| \.foo \|= \.\?',
    r'^\.\[\] \|= try tonumber',
    r'^any\(keys\[\]',
    r'^\{x: try 1',
    r'^\{x: 1 \+ 2',
    r'^"x" \* range',
])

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC cross-errors ===

=== AC cross-logic-and-keywords ===
Intent: Conditional, boolean generator, keyword-name and IN cases pass together.
Suite: scoped

import json
import os
import subprocess
import sys

SELECT = "|".join([
    r'^\[-?if ',
    r'^\{x: if ',
    r'^\[\.\[\] \| \[\.foo\[\] // ',
    r'^\.\[\] //= ',
    r'^\[\{"foo":\[1,2,',
    r'^\. as \$dot\|(any|all)\(',
    r'^(any|all)\(not\)$',
    r'^\[any,all\]$',
    r'^isempty\(range',
    r'^123 as \$label',
    r'^\[ label \$if',
    r'^reduce \.\[\] as \$then',
    r'^1 as \$foreach',
    r'^\[ foreach \.\[\] as \$try',
    r'^\{if:0,',
    r'^"x" as \$x',
    r'^"-1"\|IN\(',
    r'^walk\(select\(IN',
])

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC cross-logic-and-keywords ===

=== AC cross-indexes ===
Intent: NaN, fractional, negative and optional index and slice cases pass.
Suite: scoped

import json
import os
import subprocess
import sys

SELECT = "|".join([
    r'^\[range\((10|5|3)\)\] \| ',
    r'^\[\[range\(10\)\]',
    r'^try \(\[range\(',
    r'^try \("foobar"',
    r'^has\(nan\)$',
    r'^del\(\.\[nan',
    r'^\[\.\[\]\|\.foo\?\.bar\?\]$',
    r'^\[\.\[\]\|\.\[\]\?\]$',
    r'^\[\.\[\]\|\.\[1:3\]\?\]$',
    r'^\[\.\[-4,',
    r'^\.\[2:4\] = ',
    r'^reduce range\(65540',
    r'^\[\]\[\.\]$',
    r'^map\(\[1,2\]\[0:\.\]\)$',
    r'^\.foo\[\.baz\]$',
    r'^keys$',
    r'^\(\.\[\{\}\] = 0\)\?$',
])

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC cross-indexes ===

=== AC cross-paths-and-assignment ===
Intent: Path, deletion and assignment cases that involve other constructs pass.
Suite: scoped

import json
import os
import subprocess
import sys

SELECT = "|".join([
    r'^path\(\.\[\] \| select',
    r'^try path\(',
    r'^\[paths\]$',
    r'^\["foo",1\] as \$p',
    r'^map\((getpath|delpaths)',
    r'^try delpaths\(0\)',
    r'^del\(\.\), del',
    r'^(try )?pick\(',
    r'^try \(\.(foo)?\[-?[0-9]+\] = 0\)',
    r'^try \["(ok|OK)", setpath',
    r'^\[\.\[\] % 7\]$',
    r'^def inc\(x\)',
    r'^\.\[\] \| try \(getpath',
    r'^\(\.\[\] \| select\(\. >= 2\)\)',
    r'^\.\[\] \|= select',
    r'^\.foo\[1,4,2,3\]',
    r'^try \(\(map\(select',
    r'^def x: \.\[1,2\]',
    r'^try \(def x:',
    r'^\.\[\] = 1$',
    r'^\.sum = add',
    r'^\.\[\] \| \.error = ',
    r'^\[\{a:1\}\] \| ',
    r'^\(\.a as \$x',
    r'^\(\.\. \| select',
])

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC cross-paths-and-assignment ===

=== AC cross-values ===
Intent: String, arithmetic and object-merge cases that no single operator story selects pass.
Suite: scoped

import json
import os
import subprocess
import sys

SELECT = "|".join([
    r'^"Aa',
    r'^\[1,2,3\] \+ ',
    r'^\{"a":1\} \+ ',
    r'^"asdf" \+ ',
    r'^"\\u0000',
    r'^\[1,2,3,4,1\] - ',
    r'^\[-1 as \$x',
    r'^\[10 \* 20',
    r'^"123\\u0000456"',
    r'^"true\\u0000x"',
    r'^\[1,2,empty',
    r'^add\(\{',
    r'^\[\.\[\] \* ',
    r'^\[\. \* \(nan',
    r'^\. \* 1',
    r'^try \(\. \* ',
    r'^\[\.\[\] / ',
    r'^\{"k": ',
    r'^\{"a": \{"b": 1\}',
])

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC cross-values ===

=== AC cross-builtin-errors ===
Intent: Builtin error, conversion and date-input cases pass when caught and combined with generators.
Suite: scoped

import json
import os
import subprocess
import sys

SELECT = "|".join([
    r'^\[\.\[\] \| try utf8bytelength',
    r'^\.\[\] as \[\$x, \$y\] \| try',
    r'^try ltrimstr',
    r'^try fromjson',
    r'^try _strindices',
    r'^try trim ',
    r'^join\(","\)$',
    r'^try join\(',
    r'^\.\[\] \| join\(',
    r'^\[\.\[\]\|join\(',
    r'^map\(try implode',
    r'^try 0\[implode\]',
    r'^tojson \| fromjson$',
    r'^\.\[\] \| try \(fromjson',
    r'^try flatten\(-1\)',
    r'^try \["OK", bsearch',
    r'^try (strf|mktime)',
    r'^try \["OK", strf',
])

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC cross-builtin-errors ===

=== AC cross-generators-and-functions ===
Intent: Multi-output generator, closure, fold and recursion cases pass together.
Suite: scoped

import json
import os
import subprocess
import sys

SELECT = "|".join([
    r'^\[\(\.,1\),',
    r'^\[\(\[5,5\]\[\]\)',
    r'^\[range\(0,1(,2)?;4',
    r'^\[range\(3,5\)\]$',
    r'^\[label \$out',
    r'^\[foreach ',
    r'^\[skip\(0',
    r'^try skip',
    r'^\[first\(range',
    r'^\[nth\(',
    r'^\[limit\(5,7',
    r'^def f: 1; def g',
    r'^def f\(a;b;c;d;e;f;g',
    r'^\[1,2,3\]$',
    r'^\(\[1,2\] \+ ',
    r'^\(add / length\)',
    r'^def x\(a;b\)',
    r'^\[\[20,10\]',
    r'^reduce \.\[\] as \[\$i, \{j',
    r'^reduce \[\[1,2,10\]',
    r'^\[range\(-99/2',
])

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC cross-generators-and-functions ===

## User Acceptance

- None.

## Guardrails

- Do not edit any file under `sources/`.
- Do not special-case corpus program text or inputs in the interpreter.
- Do not run the harness without a selector in this story.
