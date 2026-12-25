# Blueprint Analysis: drydock jq Uat Kit

## Commander Expectations

- assert the deliverable is an executable `./jq` that runs `-c '<program>'` against JSON on stdin and writes one compact JSON value per line
- assert `sh sources/full_test.sh` exits zero, with no failed or errored case and only the declared exclusions skipped
- assert filters are generators with backtracking evaluation
- assert exit status distinguishes success (0), compile rejection (3) and runtime error (5)
- assert the interpreter is written from the specification in Python using only the standard library
- assert no third-party jq implementation, binding or system `jq` binary is used
- assert the scoring assets stay byte-identical to the import
- assert no network access or package installation is needed at any point

## Crew

| Crew | Charge |
|---|---|
| Commander | Defines intent and decides what done means. |
| Team Lead | Confirms epic completeness and stakeholder expectations. |
| Planning Crew | Authors atomic specifications and the ordered Manifest. |
| Shipyard Crew | Builds the tickets without synchronous Commander access. |

## Story List

### Feature: Harness and Interface

| ID | Story | High-level AC |
|---|---|---|
| HARN-001 | Conformance harness readiness | The corpus parses, the exclusions apply and the harness lists cases from the staged `sources/` directory |
| HARN-002 | Executable entry point and process contract | `./jq -c '.'` round-trips stdin to stdout and reports exit codes per the contract |

### Feature: Language Front End

| ID | Story | High-level AC |
|---|---|---|
| LANG-001 | Tokenize jq programs | Tokens, comments, string interpolation and escapes follow `lexer.l` |
| LANG-002 | Parse programs into an AST | Every syntactic form, precedence and associativity follows `parser.y` |
| LANG-003 | Reject invalid programs at compile time | Syntax, static-reference, constant-key and module-grammar errors exit 3 |

### Feature: JSON Values

| ID | Story | High-level AC |
|---|---|---|
| JSON-001 | Read JSON input values | Input with a byte order mark, escapes, NaN or Infinity decodes as the corpus requires |
| JSON-002 | Represent numbers and write JSON output | Unmodified literals keep their spelling on stdout and computed numbers behave as doubles |

### Feature: Generator Core

| ID | Story | High-level AC |
|---|---|---|
| CORE-001 | Evaluate identity, literals, pipe, comma, empty and collection | Output streams have the correct number and order of values |
| CORE-002 | Access fields, indexes, slices, iteration and recursive descent | Access forms and their `?` variants yield the specified values or errors |
| CORE-003 | Construct objects | Multi-output keys and values produce the cartesian product in order |
| CORE-004 | Apply arithmetic operators by type | `+ - * / %` and negation follow the per-type rules and error messages |
| CORE-005 | Compare values and apply boolean and alternative operators | Ordering, equality, `and`, `or`, `not` and `//` match jq semantics |
| CORE-006 | Interpolate strings | Interpolations, including multi-output ones, produce the specified strings |

### Feature: Paths and Assignment

| ID | Story | High-level AC |
|---|---|---|
| PATH-001 | Evaluate path expressions and path builtins | `path`, `paths`, `getpath`, `setpath`, `delpaths`, `del` and `pick` behave as specified |
| PATH-002 | Apply assignment operators | `=`, `\|=`, arithmetic update and `//=` operate over path expressions |

### Feature: Control Flow

| ID | Story | High-level AC |
|---|---|---|
| FLOW-001 | Evaluate conditionals | `if`/`elif`/`else` branches once per condition output |
| FLOW-002 | Raise and catch errors | `error`, `try`/`catch` and `?` propagate and suppress errors correctly |
| FLOW-003 | Fold streams with reduce and foreach | Accumulation and extraction order match the corpus, including multiple initial values |
| FLOW-004 | Exit generators early | `label`/`break`, `limit`, `skip`, `first`, `last`, `nth`, `isempty`, `any` and `all` short-circuit |
| FLOW-005 | Generate sequences by range and repetition | `range`, `while`, `until`, `repeat` and `recurse` yield the specified streams |

### Feature: Functions and Bindings

| ID | Story | High-level AC |
|---|---|---|
| FUNC-001 | Define and call functions | Arity, filter and value parameters, closures, redefinition and recursion resolve lexically |
| FUNC-002 | Bind variables and destructure | Array and object patterns bind variables with lexical scope |
| FUNC-003 | Try destructuring alternatives | `?//` falls through on pattern or body errors and nulls unmatched variables |

### Feature: Builtins

| ID | Story | High-level AC |
|---|---|---|
| BLTN-001 | Inspect values and containment | `type`, `length`, `utf8bytelength`, `keys`, `has`, `in`, type selectors, `contains` and `inside` match the manual |
| BLTN-002 | Transform arrays and objects | `map`, `add`, entry conversions, `walk`, `flatten`, `transpose`, `reverse` and `combinations` match the manual |
| BLTN-003 | Sort, group and search | `sort`, `group_by`, `unique`, `min`, `max` and `bsearch` use jq's total ordering |
| BLTN-004 | Manipulate strings | Split, join, trim, affix, case and codepoint builtins match the manual |
| BLTN-005 | Locate subsequences | `indices`, `index` and `rindex` work on strings and arrays by codepoint |
| BLTN-006 | Convert between types and JSON text | `tostring`, `tonumber`, `toboolean`, `tojson` and `fromjson` return the specified values and errors |
| BLTN-007 | Compute math and special numbers | Math functions and NaN and infinity predicates match the manual |
| BLTN-008 | Apply format strings | `@text`, `@json`, `@html`, `@uri`, `@urid`, `@csv`, `@tsv`, `@sh`, `@base64` and `@base64d` encode correctly |
| BLTN-009 | Match regular expressions | `test`, `match`, `capture` and `scan` reproduce the manual's examples |
| BLTN-010 | Split and substitute by regular expression | `split/2`, `splits`, `sub` and `gsub` reproduce the manual's examples |
| BLTN-011 | Handle dates and times | Parse, format and broken-down-time builtins operate as specified in UTC |
| BLTN-012 | Stream JSON structures | `tostream`, `fromstream` and `truncate_stream` reproduce the manual's examples |
| BLTN-013 | Apply SQL-style operators | `INDEX`, `JOIN` and `IN` match the reference definitions |
| BLTN-014 | Expose I/O, environment and introspection builtins | `input`, `inputs`, `debug`, `stderr`, `halt`, `env`, `$__loc__`, `builtins` and `have_decnum` behave as specified |

### Feature: Limits and Robustness

| ID | Story | High-level AC |
|---|---|---|
| ROBUST-001 | Enforce nesting-depth limits without crashing | Deep structures succeed at the corpus boundaries and raise the specified errors beyond them |

### Feature: Delivery

| ID | Story | High-level AC |
|---|---|---|
| DLVR-001 | Document the interface | `README.md` states the stdin/stdout interface, exit codes and scoring command |
| DLVR-002 | Verify complete conformance | `sh sources/full_test.sh` returns exit status zero |

## Story Guidance

Named stories planning must produce. Authoritative record: `STORY_GUIDANCE.json`.

| Story ID | Provenance | Gate | Note |
|---|---|---|---|
| HARN-001 | plan | `python3 sources/run_conformance.py --list` | INSTRUCTIONS.md: Test / verification process |
| HARN-002 | plan | — | INSTRUCTIONS.md: Interface contract |
| LANG-001 | plan | — | INSTRUCTIONS.md: Suggested implementation order, step 1 |
| LANG-002 | plan | — | INSTRUCTIONS.md: Suggested implementation order, step 1 |
| LANG-003 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(\{$|\}$|\{\(0\):1\}|\{1\+2:3\}|\{non_const|"u\\vw"|module |include "a" |include "\\|%::wat|\. as \[\] \||\. as \{\} \||\. as \$foo \| |\. as \{\(true\))` | INSTRUCTIONS.md: step 1 and Declared exclusions |
| JSON-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\.$` | jq.test: Simple value tests |
| CORE-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(true|false|null|1|-1|\[\]|\[\.\]|\[\[2\]\]|1,1|1,\.|null,1,null)$` | INSTRUCTIONS.md: step 2 |
| CORE-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(\.foo|\.foo \| \.bar|\.foo\.bar|\.foo_bar|\.\["foo"\]\.bar|\."foo"\."bar"|\.\[\]|\[\.\[\]\]|\[\.\.\]|\[\.\[\]\|\.foo\?\])$|^\[\.\[3:2\]` | INSTRUCTIONS.md: step 2 |
| CORE-003 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(\{\}|\[\{\}\]|\{a: 1\}|\{a,b,\(\.d\):\.a,e:\.b\}|\{x: \(1,2\)\},\{x:3\} \| \.x)$` | jq.test: Dictionary construction syntax |
| CORE-004 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(1\+1|2-1|2-\(-1\)|\.\+4|\.\+null|null\+\.|\.a\+\.b|42 - \.|25 % 7|49732 % 472|1 \+ 2 \* 2 \+ 10 / 2)$|^\[16 / 4 / 2,` | INSTRUCTIONS.md: step 2 |
| CORE-005 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[10 >= 0,|^\[10 > 0,|^\[ 10 == 10,|^\["hello" == |^\[\[1,2,3\] == |^\[\{"foo":42\} == |^\[\.\[\] \| not\]$|^\.\[\] \| \[\.\[0\] and ` | INSTRUCTIONS.md: step 2 |
| CORE-006 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^"inter|^\{"a",b,` | lexer.l: string states; parser.y: QQString |
| JSON-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(9E999999999|5E500000000|1e-19 \+ 1e-20|1 / 1e-17$|\. - 10$|\.\[0\] - 10$|\.x - 10$)` | INSTRUCTIONS.md: step 7 |
| PATH-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^path\(\.foo|^path\(\.\)$|^path\(\.a\[path|^delpaths\(\[\[-200|^setpath\(\[-1\]|^del\(\.\[2:4\]|^del\(\.\[1\], ` | INSTRUCTIONS.md: step 3 |
| PATH-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\.message = |^\.foo = \.bar$|^\.foo \|= \.\+1$|^\.\[\] \+= 2,|^\.foo \+= \.foo$|^\.\[-[12]\] = 5$|^\.\[2\]\[3\] = 1$|^\.foo\[2\]\.bar = 1$|^\.\[0\]\.a \|= ` | INSTRUCTIONS.md: step 3 |
| FLOW-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[if (1|empty|null)[ ,]|^if (true|false) then|^\[\.\[\] \| if \.(foo|baz) then` | INSTRUCTIONS.md: step 4 |
| FLOW-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^try error\(0\) // 1$|^1, try error\(2\), 3$|^1 \+ try 2 catch 3 \+ 4$|^\[-try \.\]$|^\.\[\] \| try error catch \.$|^\[\.\[\]\|\(\.a, \.a\)\?\]$` | INSTRUCTIONS.md: step 4 |
| FLOW-003 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^reduce \.\[\] as \$x \(0; |^\[-foreach |^\[foreach \.\[\] / |^reduce \. as \$n|^\[-reduce |^\[reduce \.\[\] / |^foreach \.\[\] as \$x \(0, 1` | INSTRUCTIONS.md: step 4 |
| FLOW-004 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[\(label \$here|^\[limit\([013];|^try limit\(-1|^\[skip\(3;|^first\(1,error|^nth\(1;|^isempty\(empty\)$|^isempty\(1,|^any\(true, error|^all\(false, error` | INSTRUCTIONS.md: step 4 |
| FLOW-005 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[range\(0;(10|-5)(;-?[0-9])?\)\]$|^\[range\(0,1;3,4\)\]$|^\[while\(\.<100|^\[\.\[\]\|\[\.,1\]\|until` | INSTRUCTIONS.md: step 4 |
| FUNC-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^def f: \. \+ 1;|^def f: \(1000,2000\)|^def f\(a;b;c;d;e;f\)|^def a: 0;|^def fac:|^def f\(x\): x \| x;|^def f: \.\+1; def g|^def id\(x\)` | INSTRUCTIONS.md: step 5 |
| FUNC-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^1 as \$x \||^\[1,2,3\]\[\] as \$x|^42 as \$x|^1 \+ 2 as|^\[1, \{c:3|^\. as \{as: \$kw|^\.\[\] as \[\$a, \$b\]|^\. as \{\$a, \$?b:|^\. as \[\$i\]|^\. as \$i \|` | INSTRUCTIONS.md: step 5 |
| FUNC-003 | plan | `python3 sources/run_conformance.py --jq ./jq --select \?//` | INSTRUCTIONS.md: step 5 |
| BLTN-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[\.\[\] \| length\]$|^utf8bytelength$|^map\(keys\)$|^map\(has\(|^\[\.\[\]\|(arrays|objects|iterables|scalars|values|booleans|nulls)\]$|^\[contains\(|^\[\("foo" \| contains|^\{foo: \{baz: 12|^\[\(\{foo: 12, bar:13\}|^map\(\.\[1\] as \$needle` | jq-manual.txt: Builtin operators and functions |
| BLTN-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^map\(add\)$|^\[add\(null\)|^map_values\(\.\+1\)$|^to_entries$|^from_entries$|^with_entries|^walk\((\.|1)\)$|^\[walk|^transpose$|^flatten` | INSTRUCTIONS.md: step 6 |
| BLTN-003 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^sort$|^unique$|^\[min, ?max|^bsearch\(|^\(sort_by` | INSTRUCTIONS.md: step 6 |
| BLTN-004 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[\.\[\] ?\| ?split\(|^split\(""\)$|^\[\.\[\]\|(ltrimstr|rtrimstr|trimstr|startswith|endswith)\(|^join\(",","/"\)$|^ascii_upcase$|^implode\|explode$|^trim, ltrim, rtrim$|^map\(trim\)` | INSTRUCTIONS.md: step 6 |
| BLTN-005 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^indices\(|^\[\(index\(|^\[ index\(|^index\(|^\.\[:rindex` | jq-manual.txt: indices, index, rindex |
| BLTN-006 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^map\(toboolean\)$|^1 \+ tonumber|^\.\[\] \| try toboolean|^\[\.\[\]\|tojson\|fromjson\]$` | jq-manual.txt: Convert to/from JSON |
| BLTN-007 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[\.\[\]\|(floor|sqrt)\]$|^atan |^\[\(3\.141592|^fromjson \| isnan$|^\[nan % 1|^\[\(infinite, -infinite\)|^\[range\(-52;52;1\)\]` | jq-manual.txt: Math |
| BLTN-008 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^@` | jq-manual.txt: Format strings and escaping |
| BLTN-009 | plan | — | jq-manual.txt: Regular expressions |
| BLTN-010 | plan | — | jq-manual.txt: Regular expressions |
| BLTN-011 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^strftime\(|^strflocaltime\(|^mktime$|^gmtime|^\[strptime|^last\(range\(365` | jq-manual.txt: Dates |
| BLTN-012 | plan | — | jq-manual.txt: Streaming |
| BLTN-013 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^INDEX\(|^JOIN\(|IN\(range` | jq-manual.txt: SQL-Style Operators |
| BLTN-014 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^try input catch \.$|^debug$|^\{ a, \$__loc__|^builtins\||^all\(builtins` | jq-manual.txt: I/O |
| ROBUST-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select range\((9999|10000|10001)\)` | jq.test: depth-limit regression tests |
| DLVR-001 | plan | — | INSTRUCTIONS.md: Definition of Done |
| DLVR-002 | plan | `sh sources/full_test.sh` | INSTRUCTIONS.md: exactly one acceptance check runs the whole corpus |

## Surfaced Acceptance Criteria

| ID | Story ID | Criterion |
|---|---|---|
| AC-001 | HARN-002 | An invocation other than `-c <program>` writes a usage diagnostic to stderr, writes nothing to stdout and exits 2 |
| AC-002 | HARN-002 | Stdin holding several JSON values runs the program once per value in order, and empty stdin produces no output and exits 0 |
| AC-003 | HARN-002 | An internal interpreter failure is reported as a one-line stderr diagnostic with exit 5, never as a Python traceback |
| AC-004 | JSON-001 | Malformed JSON on stdin produces a stderr diagnostic and exit 5 |
| AC-005 | JSON-002 | A number literal that no operation has modified is written to stdout in its source spelling when that spelling is valid JSON, including `1000000000000000002` and `9E999999999` |
| AC-006 | JSON-002 | Arithmetic, comparison, `tojson`, `tostring` and error messages use the IEEE754 double value of a number |
| AC-007 | JSON-002 | A computed NaN is written as `null` and a computed infinity as the largest finite double with its sign |
| AC-008 | LANG-003 | A syntactically valid `import` or `include` of a module is rejected with exit 3 without reading the filesystem |
| AC-009 | BLTN-014 | `modulemeta` raises a runtime error, because no module loader exists |
| AC-010 | BLTN-014 | `have_decnum` and `have_literal_numbers` return `false` |
| AC-011 | BLTN-014 | `input` past the last value raises the error `break`, and `inputs` then ends without error |
| AC-012 | BLTN-014 | `debug` and `stderr` write only to stderr, and `halt` and `halt_error` stop all further output with exit 0 or the given code |
| AC-013 | BLTN-009 | Named groups written as `(?<name>...)` work, and the flags `g`, `i`, `m`, `n`, `p`, `s` and `x` follow the manual |
| AC-014 | BLTN-009 | The `l` flag, which the standard library cannot honor, raises a runtime error |
| AC-015 | BLTN-009 | An invalid regular expression or flag raises a catchable runtime error |
| AC-016 | ROBUST-001 | Recursion within the corpus limits never surfaces Python's `RecursionError` |
| AC-017 | DLVR-001 | `README.md` is the reference entry point and states that `-c` is the only supported option and that module loading is unsupported |

## Source Inventory

| Path | Content kind | Disposition | Reason |
|---|---|---|---|
| `sources/INSTRUCTIONS.md` | markdown | analyzed | readable UTF-8 |
| `sources/builtin.jq` | text | analyzed | readable UTF-8 |
| `sources/exclusions.txt` | text | analyzed | readable UTF-8 |
| `sources/full_test.sh` | code | analyzed | readable UTF-8 |
| `sources/jq-manual.txt` | text | chunked | split into 11 bounded chunks |
| `sources/jq.test` | text | chunked | split into 5 bounded chunks |
| `sources/lexer.l` | text | analyzed | readable UTF-8 |
| `sources/parser.y` | text | analyzed | readable UTF-8 |
| `sources/run_conformance.py` | code | analyzed | readable UTF-8 |

## Relationship Model

| Source or group | Relationship type | Related source or group | Evidence | Delivery implication |
|---|---|---|---|---|
| `sources/INSTRUCTIONS.md` | instruction-to-test | `sources/full_test.sh` | "Run Harness" names it the single scoring entry point | One terminal story runs it |
| `sources/jq.test` | test-kit-to-implementation | interpreter | "Correctness is measured by ... `sources/jq.test`" | Each story runs its own slice |
| `sources/run_conformance.py` | implementation-to-helper | `sources/jq.test`, `sources/exclusions.txt` | `CORPUS` and `EXCLUSIONS` are opened from its own directory | All three are staged together |
| `sources/full_test.sh` | dependency | `sources/run_conformance.py` | Executes `python3 sources/run_conformance.py` | Both are staged |
| `sources/lexer.l`, `sources/parser.y` | dependency | interpreter front end | Authorities on tokens and grammar | Lexer precedes parser, which precedes evaluation |
| `sources/builtin.jq` | reference-to-replacement | builtin stories | Defines many builtins in jq | Read as semantics for BLTN and FLOW stories |
| `sources/jq-manual.txt` | instruction-to-test | builtin stories | Worked examples per builtin | Supplies acceptance where the corpus has no case |

## Source Roles

| Path | Role | Plan disposition | Build disposition |
|---|---|---|---|
| `sources/jq-manual.txt` | normative specification | context | stage |
| `sources/jq.test` | conformance test suite | context | stage |
| `sources/parser.y` | normative specification | context | stage |
| `sources/lexer.l` | normative specification | context | stage |
| `sources/builtin.jq` | reference implementation | context | stage |
| `sources/run_conformance.py` | conformance harness | context | stage |
| `sources/full_test.sh` | conformance harness | context | stage |
| `sources/exclusions.txt` | conformance harness | context | stage |
| `sources/INSTRUCTIONS.md` | author intent | context | prompt-only |

## Planning Instructions

### Delivery Shape

The product is a command-line filter. Its flow is: program argument, lexer, parser, static checks, then generator evaluation of each JSON value from stdin, then compact JSON on stdout. Compile failures exit 3, runtime errors exit 5 and diagnostics go to stderr. The deliverable is an executable `jq` at the application root, backed by a Python package, plus `README.md`.

### Story Realization Map

| Story ID | Blueprint scope | Evidence | Related files | Type |
|---|---|---|---|---|
| HARN-001 | harness readiness | `sources/INSTRUCTIONS.md` | `sources/run_conformance.py`, `sources/exclusions.txt` | test harness |
| HARN-002 | entry point | `sources/INSTRUCTIONS.md` | `sources/full_test.sh` | integration |
| LANG-001 | lexer | `sources/lexer.l` | `sources/jq.test` | capability |
| LANG-002 | parser | `sources/parser.y` | `sources/lexer.l` | capability |
| LANG-003 | static errors | `sources/parser.y`, `sources/jq.test` | `sources/exclusions.txt` | capability |
| JSON-001 | input decoder | `sources/jq.test` | `sources/jq-manual.txt` | capability |
| JSON-002 | number model and encoder | `sources/jq.test`, `sources/jq-manual.txt` | `sources/run_conformance.py` | capability |
| CORE-001 | generator core | `sources/INSTRUCTIONS.md`, `sources/jq-manual.txt` | `sources/jq.test` | capability |
| CORE-002 | access filters | `sources/jq-manual.txt` | `sources/parser.y` | capability |
| CORE-003 | object construction | `sources/jq-manual.txt` | `sources/parser.y` | capability |
| CORE-004 | arithmetic | `sources/jq-manual.txt` | `sources/jq.test` | capability |
| CORE-005 | comparison and logic | `sources/jq-manual.txt` | `sources/jq.test` | capability |
| CORE-006 | interpolation | `sources/lexer.l`, `sources/parser.y` | `sources/jq.test` | capability |
| PATH-001 | paths | `sources/jq-manual.txt` | `sources/builtin.jq` | capability |
| PATH-002 | assignment | `sources/jq-manual.txt` | `sources/builtin.jq` | capability |
| FLOW-001 | conditionals | `sources/jq-manual.txt` | `sources/parser.y` | capability |
| FLOW-002 | errors | `sources/jq-manual.txt` | `sources/jq.test` | capability |
| FLOW-003 | folds | `sources/jq-manual.txt` | `sources/parser.y` | capability |
| FLOW-004 | early exit | `sources/builtin.jq` | `sources/jq.test` | capability |
| FLOW-005 | sequence generators | `sources/builtin.jq` | `sources/jq-manual.txt` | capability |
| FUNC-001 | functions | `sources/jq-manual.txt` | `sources/parser.y` | capability |
| FUNC-002 | bindings | `sources/jq-manual.txt` | `sources/parser.y` | capability |
| FUNC-003 | alternatives | `sources/jq-manual.txt` | `sources/jq.test` | capability |
| BLTN-001 | inspection builtins | `sources/jq-manual.txt` | `sources/builtin.jq` | capability |
| BLTN-002 | collection builtins | `sources/jq-manual.txt` | `sources/builtin.jq` | capability |
| BLTN-003 | ordering builtins | `sources/jq-manual.txt` | `sources/builtin.jq` | capability |
| BLTN-004 | string builtins | `sources/jq-manual.txt` | `sources/builtin.jq` | capability |
| BLTN-005 | search builtins | `sources/jq-manual.txt` | `sources/builtin.jq` | capability |
| BLTN-006 | conversion builtins | `sources/jq-manual.txt` | `sources/jq.test` | capability |
| BLTN-007 | math builtins | `sources/jq-manual.txt` | `sources/jq.test` | capability |
| BLTN-008 | formats | `sources/jq-manual.txt` | `sources/lexer.l` | capability |
| BLTN-009 | regex matching | `sources/jq-manual.txt` | `sources/builtin.jq` | capability |
| BLTN-010 | regex rewriting | `sources/jq-manual.txt` | `sources/builtin.jq` | capability |
| BLTN-011 | dates | `sources/jq-manual.txt` | `sources/jq.test` | capability |
| BLTN-012 | streaming | `sources/jq-manual.txt` | `sources/builtin.jq` | capability |
| BLTN-013 | SQL-style operators | `sources/jq-manual.txt` | `sources/builtin.jq` | capability |
| BLTN-014 | I/O and introspection | `sources/jq-manual.txt` | `sources/jq.test` | capability |
| ROBUST-001 | depth limits | `sources/jq.test` | `sources/run_conformance.py` | capability |
| DLVR-001 | documentation | `sources/INSTRUCTIONS.md` | `sources/full_test.sh` | acceptance contract |
| DLVR-002 | terminal verification | `sources/INSTRUCTIONS.md` | `sources/full_test.sh`, `sources/jq.test` | acceptance contract |

### Test and Acceptance Strategy

- Focused story tests run `sources/run_conformance.py` with `--select` scoped to the story and `JQ` (or `--jq ./jq`) supplied. Each declares `Suite: scoped` and asserts `returncode == 0`.
- The selectors in `STORY_GUIDANCE.json` were written from reading the corpus and have not been run. Plan inspects each with `--list`, confirms it matches at least one case, and widens it to the story's remaining cases. The slices together must cover every non-excluded case. A selector must not pull in cases that need a later story.
- HARN-001 is the only story whose check uses `--list`.
- HARN-002, LANG-001, LANG-002, BLTN-009, BLTN-010, BLTN-012 and DLVR-001 have no suitable corpus slice. They use direct `./jq -c` invocations, taken from the manual's worked examples where applicable. DLVR-001 checks content, not mere file presence.
- DLVR-002 is the only story that runs the whole corpus. It depends on every implementation story, declares `Suite: full`, asserts only `result.returncode == 0`, prints captured stdout and stderr, and carries st-001.
- No check parses the summary line, asserts a case count or merely asserts that a staged file exists.

### Sequencing and Dependencies

- Decide the generator and backtracking evaluation model before writing any builtin.
- Order: harness and entry point, lexer, parser, values, core, paths and assignment, control flow, functions, builtins, limits, documentation, terminal gate.
- The number model (JSON-002) is fixed with the value representation, even though its corpus slice runs after CORE-005.
- Early stories that need `$var` binding (`reduce`, `foreach`) include simple binding. FUNC-002 adds patterns.
- Builtins defined in terms of jq (`sources/builtin.jq`) need function support in place before a jq-source prelude can be used.
- No external dependencies exist.

### Source Conflicts and Gaps

No blockers or open questions remain. These selected behaviors are binding:

- **Harness edits:** `sources/INSTRUCTIONS.md` permits path correction in `full_test.sh` and also declares it hash-verified and read-only. Do not edit it; stage assets so its `sources/` paths resolve as written.
- **`--select` help text:** `sources/INSTRUCTIONS.md` overrides the harness help text.
- **Numbers:** `have_decnum` is `false`, while unmodified literals keep their spelling on stdout (AC-005 to AC-007). The corpus needs both. This also overrides the manual's platform-specific remark about printing `1E1234567890` as the largest double.
- **Modules:** the grammar is parsed and validated, but no loader is built (AC-008, AC-009).
- **Command line:** only `-c` is implemented.
- **Regular expressions:** the manual specifies Oniguruma, but only the standard library is allowed. Translate the supported syntax to `re` (AC-013 to AC-015).
- **Internal `$$$$name` syntax:** support it only if the builtin prelude needs it.

## Analysis Notes
generated: 2026-12-24
blueprint: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/workspace/targets/jq/blueprint

Quality: Ready
  blockers: 0
  questions: 0
  features: 10
  stories: 40
  stack: Python
  display_name: not proposed
  short_description: not proposed

Project type: cli. The unattended policy applies, so ambiguities are resolved above. `PROVENANCE.md` is cited by the job description and the manual but was not imported. No story depends on it.
