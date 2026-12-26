# Blueprint Analysis: drydock jq Uat Kit

## Commander Expectations

- assert the product is an executable `./jq` at the application root that runs `./jq -c '<program>'` with JSON on stdin
- assert each produced value is written to stdout as one compact JSON value per line
- assert exit `0` means completion, `3` a compile error and `5` a runtime error
- assert every non-excluded case in the supplied corpus passes, with zero failures and zero errors
- assert `sh sources/full_test.sh` exits zero and is the sole acceptance verdict
- assert the interpreter is written from the specification in Python using only the standard library
- assert filters evaluate as generators with backtracking semantics
- assert a concise `README.md` documents the interface, exit codes and scoring command

## Crew

| Crew | Charge |
|---|---|
| Commander | Defines intent and decides what done means. |
| Team Lead | Confirms epic completeness and stakeholder expectations. |
| Planning Crew | Authors atomic specifications and the ordered Manifest. |
| Shipyard Crew | Builds the tickets without synchronous Commander access. |

## Story List

### Feature: Program Front End

| ID | Story | High-level AC |
|---|---|---|
| LANG-001 | Run identity and literal filters through `./jq -c` | An executable `./jq` reads stdin JSON, including a leading byte order mark, and writes compact values with exit `0` |
| LANG-002 | Reject syntactically invalid programs | Invalid syntax exits `3` with a diagnostic on stderr |
| LANG-003 | String literals, escapes and interpolation | Escapes and `\(...)` produce correct strings, and invalid escapes exit `3` |
| LANG-004 | Module grammar and static metadata rejection | Invalid module, import and include forms exit `3` without filesystem access |

### Feature: Generator Core

| ID | Story | High-level AC |
|---|---|---|
| GEN-001 | Access, iteration, pipe and comma | Field, index, iterator, optional and recursive-descent filters yield ordered streams |
| GEN-002 | Array and object construction | Collection gathers every output, and multi-output keys and values form cartesian products |
| GEN-003 | Arithmetic and type-dependent operators | `+ - * / %` and negation behave per operand type and raise catchable errors |
| GEN-004 | Comparison, equality, ordering and boolean logic | Comparisons follow the jq total order, and `and`, `or`, `not` follow jq truthiness |
| GEN-005 | Array and string slices | Negative, omitted, fractional and NaN bounds slice as the corpus states |

### Feature: Control Flow and Backtracking

| ID | Story | High-level AC |
|---|---|---|
| FLOW-001 | Conditionals, `select`, `empty` and alternative `//` | Multi-output conditions branch per value, and `//` yields only truthy left values or the fallback |
| FLOW-002 | Errors, `try`/`catch` and `?` | Raised values are catchable, and outputs produced before an uncaught error are kept |
| FLOW-003 | `reduce` and `foreach` | Accumulation and intermediate extraction work over generators and patterns |
| FLOW-004 | Labels, `break` and generator limiting | `limit`, `skip`, `first`, `nth`, `isempty`, `any` and `all` stop consuming when satisfied |
| FLOW-005 | Ranges, loops and recursion | `range`, `while`, `until`, `repeat` and `recurse` generate the specified streams |

### Feature: Bindings and Functions

| ID | Story | High-level AC |
|---|---|---|
| FUNC-001 | Variables and destructuring patterns | `as` bindings destructure arrays and objects with lexical scope |
| FUNC-002 | Destructuring alternative `?//` | Alternatives are retried on match or body errors, and unmatched variables are `null` |
| FUNC-003 | User-defined functions and closures | Arity, filter and value parameters, redefinition and recursion resolve lexically |
| FUNC-004 | Static name and constant-key errors | Undefined variables, functions and labels, and non-string constant keys, exit `3` |

### Feature: Paths and Assignment

| ID | Story | High-level AC |
|---|---|---|
| PATH-001 | Path expressions, path access and streaming | `path`, `paths`, `getpath`, `setpath` and the streaming builtins behave as specified, and invalid paths raise |
| PATH-002 | Path deletion and projection | `del`, `delpaths` and `pick` handle multiple, negative and slice paths |
| PATH-003 | Assignment operators | `=`, `\|=` and every compound form update all selected paths |

### Feature: Builtin Library

| ID | Story | High-level AC |
|---|---|---|
| BLT-001 | Types, length, keys and containment | `type`, `length`, `utf8bytelength`, `keys`, `has`, `in`, `contains` and `inside` match the manual |
| BLT-002 | Mapping, entries, aggregation and type selectors | `map`, `map_values`, the entry builtins, `add` and the type selectors work |
| BLT-003 | Sorting, grouping, extrema and binary search | `sort`, `group_by`, `unique`, `min`, `max`, their `_by` forms and `bsearch` use jq ordering |
| BLT-004 | Array restructuring | `flatten`, `transpose`, `reverse` and `combinations` match the specification |
| BLT-005 | String search, trimming, case and codepoints | Index, prefix, suffix, trim, join, case and explode/implode builtins work on Unicode |
| BLT-006 | Splitting and regular expressions | `split`, `splits`, `test`, `match`, `capture`, `scan`, `sub` and `gsub` pass the manual's examples |
| BLT-007 | Value conversions | `tostring`, `tonumber`, `toboolean`, `tojson` and `fromjson` convert or raise as specified |
| BLT-008 | Format strings | Every `@` format works as a filter and with interpolation |
| BLT-009 | Math and numeric edge cases | Math functions, NaN, infinity, large literals and `have_decnum` satisfy the corpus |
| BLT-010 | Date and time builtins | Parsing, formatting and broken-down time conversions work and reject invalid input |
| BLT-011 | SQL-style operators, `walk` and `builtins` | `INDEX`, `JOIN`, `IN`, `walk` and `builtins` behave as specified |
| BLT-012 | Input, diagnostics, environment and halting | `input`, `inputs`, `debug`, `stderr`, `env`, `$ENV`, `halt` and `halt_error` work |

### Feature: Robustness and Delivery

| ID | Story | High-level AC |
|---|---|---|
| SHIP-001 | Deep-structure limits | Depth-limit cases succeed or raise the expected catchable errors without crashing |
| SHIP-002 | Full conformance verification and README | `sh sources/full_test.sh` exits zero, and `README.md` documents the interface |

## Story Guidance

Named stories planning must produce. Authoritative record: `STORY_GUIDANCE.json`.

| Story ID | Provenance | Gate | Note |
|---|---|---|---|
| LANG-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(?:true|false|null|1|-1|\.|\{\}|\[\])$` | Suggested order step 1: lexer and parser |
| GEN-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(?:\.foo(?: \| \.bar|\.bar|_bar)?|\.\["foo"\]\.bar|\."foo"\."bar"|\.\[\]|1,1|1,\.)$` | Suggested order step 2: generator core |
| GEN-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(?:\[\.\.\]|\[\.\]|\[\[2\]\]|\[\{\}\]|\[\.\[\]\]|\{a: 1\}|\{a,b,\(\.d\):\.a,e:\.b\}|\[\.\[\]\|\.foo\?\]|\[\.\[\]\|\.\[\]\?\]|\[\(\[5,5\]\[\]\),\.,\.\[\]\])$` | Suggested order step 2: generator core |
| LANG-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(?:\{|\}|\{1\+2:3\}|\. as \[\] \| null|\. as \{\} \| null)$` | Suggested order step 1: reject invalid programs |
| GEN-003 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(?:1\+1|2-1|2-\(-1\)|\.\+4|\.\+null|null\+\.|\.a\+\.b|1 \+ 2 \* 2 \+ 10 / 2|25 % 7|49732 % 472|42 - \.|\[1,2,3\] \+ \[\.\])$` | Suggested order step 2: arithmetic |
| GEN-004 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[10 >=? 0, |^\[ 10 == 10|^\["hello" ==|^\[\[1,2,3\] ==|^\[\{"foo":42\} ==|^\.\[\] \| \[\.\[0\] and|^\[\.\[\] \| not\]$` | Suggested order step 2: comparison |
| LANG-003 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(?:"inter|"Aa|"u\\vw")` | Suggested order step 1: string interpolation |
| LANG-004 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(?:module |include "a" |include "\\|%::wat)` | Declared exclusions section: module grammar |
| FLOW-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[-?if (?!error)|^\{x: if |^\[\.\[\] \| if \.(?:foo|baz)|^\[\.\[\] \| \[\.foo\[\] // ` | Suggested order step 4: control flow |
| FLOW-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^try error\(0\)|^1, try error|^1 \+ try 2|^\.\[\] \| try error catch \.$|^\[if error|^try \(\(?try error catch` | Suggested order step 4: try and catch |
| GEN-005 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[\.\[3:2\]|^\[\.\[\]\|\.\[1:3\]\?\]$` | Corpus Slices section |
| FUNC-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^1 as \$x \| 2 as|^\[1,2,3\]\[\] as|^42 as \$x|^1 \+ 2 as|^\. as \{as:|^\.\[\] as \[\$a, \$b\] \| \[|^\. as \$i \||^\. as \[\$i\] \||^\[1, \{c:3|^\. as \{\$a, ` | Suggested order step 5: variables and destructuring |
| FUNC-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select \?//` | Suggested order step 5: alternative operator |
| FUNC-003 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^def (?:f|a|id|fac)\b|^def x\(a;b\)|^\[\[20,10\]` | Suggested order step 5: functions |
| FLOW-003 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^reduce (?:\.\[\] as|\[\[1,2,10\]|\. as)|^\[-?reduce |^\[foreach \.\[\]|^\[-foreach|^foreach \.\[\] as \$x` | Suggested order step 4: reduce and foreach |
| FLOW-004 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[\(label \$here|^\[limit\([013];|^try (?:limit|skip)\(|^\[skip\(|^nth\(1;|^first\(1,error|^isempty\((?:empty|1)|^(?:any|all)\((?:true|false|not)|^\[any,all\]$|^\. as \$dot\|(?:any|all)\(` | Suggested order step 4: label, limit and first |
| FLOW-005 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[range\((?:0|3,5)|^\[while\(|\|until\(|^\[first\(range|^\[nth\(` | Suggested order step 4: loops and recursion |
| FUNC-004 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\. as \$foo \||^\. as \{\(true\)|^\{\(0\):1\}$|^\{non_const` | Corpus static-error cases |
| PATH-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^path\(|^\[paths\]$|^setpath\(\[-1\]` | Suggested order step 3: paths |
| PATH-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\["foo",1\] as \$p|^del\(\.(?:\)|\[[12])|^delpaths\(\[\[-200|^try delpaths\(0\)|^pick\(` | Suggested order step 3: deletion |
| PATH-003 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\.message = |^\.foo \|?= |^\.foo \+= |^\.\[\] \+= 2|^\.\[0\]\.a \|=|^\(\.\[\] \| select\(\. >= 2\)\) \|= empty|^\.\[\] \|= select|^\.foo\[1,4,2,3\]|^\.\[2\]\[3\] = 1|^\.foo\[2\]\.bar = 1` | Suggested order step 3: assignment |
| BLT-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[\.\[\] \| length\]$|^utf8bytelength$|^keys$|^\[\("foo" \| contains|^\[contains\(|^\{foo: \{baz|^\[\(\{foo: 12` | Suggested order step 6: builtins |
| BLT-002 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^(?:map\(add\)|map_values\(\.\+1\)|to_entries|from_entries|with_entries\(.*)$|^\[\.\[\]\|(?:arrays|objects|iterables|scalars|values|booleans|nulls)\]$|^\[add\(null\)|^\.sum = add|^map\((?:keys|has\()` | Suggested order step 6: builtins |
| BLT-003 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^sort$|^\(sort_by|^unique$|^\[min, ?max|^bsearch\(|^try \["OK", bsearch` | Suggested order step 6: sorting and grouping |
| BLT-004 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^flatten|^try flatten|^transpose$` | Suggested order step 6: arrays |
| BLT-005 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[\.\[\]\|(?:startswith|endswith|ltrimstr|rtrimstr|trimstr)\(|^trim, ltrim, rtrim$|^map\(trim\)|^ascii_upcase$|^implode\|explode$|^\[\(index\(|^indices\(|^index\(|^join\(","` | Suggested order step 6: strings |
| BLT-006 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[\.\[\] ?\| ?split\(|^split\(""\)$` | Suggested order step 6: strings and regular expressions |
| BLT-007 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^map\(toboolean\)$|^\.\[\] \| try toboolean|^\.\[\] \| tostring|^\[\.\[\]\|tojson\|fromjson\]$|^1 \+ tonumber|^tojson \| fromjson$|^try fromjson catch` | Suggested order step 6: conversions |
| BLT-008 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^@` | Suggested order step 6: format strings |
| BLT-009 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^\[\.\[\]\|(?:floor|sqrt)\]$|^atan \*|^\[\(3\.141592|^\[\(infinite|^\[nan % 1|^map\(abs\)$|^map\(fabs\)$|^abs$|^\[range\(-|^9E999999999|^\. - 10$|^\(13911860366432393` | Suggested order step 7: numbers and edge cases |
| BLT-010 | plan | `python3 sources/run_conformance.py --jq ./jq --select strftime|strptime|mktime|gmtime|strflocaltime` | Suggested order step 6: date functions |
| BLT-011 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^INDEX\(|^JOIN\(|\|IN\(|^IN\(|^\[?walk\(|^builtins|^all\(builtins` | Suggested order step 6: builtins |
| BLT-012 | plan | `python3 sources/run_conformance.py --jq ./jq --select ^try input catch \.$|^debug$` | Suggested order step 6: input and debug |
| SHIP-001 | plan | `python3 sources/run_conformance.py --jq ./jq --select range\((?:9999|1000[01])\)` | Corpus depth regression cases |
| SHIP-002 | plan | `sh sources/full_test.sh` | Definition of Done: terminal full-corpus run |

## Surfaced Acceptance Criteria

| ID | Story ID | Criterion |
|---|---|---|
| AC-001 | LANG-001 | The program runs once for each whitespace-separated JSON value on stdin, and empty stdin produces no output with exit `0`. |
| AC-002 | LANG-001 | Malformed JSON on stdin writes a diagnostic to stderr and exits `5`. |
| AC-003 | LANG-001 | A missing program or an unsupported option writes a one-line usage message to stderr and exits `2`. No help option is added. |
| AC-004 | LANG-001 | The interpreter runs without reading any file under `sources/`; jq-defined builtins it needs are carried in its own package. |
| AC-005 | LANG-004 | A constant object `module` declaration is accepted. A syntactically valid `import` or `include` exits `3` without reading the filesystem. |
| AC-006 | BLT-006 | A regular expression construct or flag that the standard library cannot reproduce, including flag `l`, raises a runtime error instead of returning a different match. |
| AC-007 | BLT-009 | `have_decnum` and `have_literal_numbers` return `false`. Arithmetic, comparison, `tostring`, `tojson` and error messages use IEEE754 double values. |
| AC-008 | BLT-009 | A number that reaches stdout unmodified from a program or input literal is written with its original literal value, so large integers and large exponents survive structural comparison. |
| AC-009 | BLT-009 | A math function named by the manual that the standard library cannot compute is defined and raises a runtime error. |
| AC-010 | BLT-010 | Day and month names are English regardless of the host locale. |
| AC-011 | BLT-012 | `halt` exits `0`. `halt_error` writes its input raw to stderr and exits with the requested code, default `5`. |
| AC-012 | BLT-012 | `input_filename` yields `null` for stdin, `$JQ_BUILD_CONFIGURATION` is an empty string, and `modulemeta` raises a runtime error. |
| AC-013 | SHIP-001 | No program or input causes a Python traceback or exit `1`; internal resource failures exit `5`. |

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
| sources/INSTRUCTIONS.md | instruction-to-test | sources/run_conformance.py | "Run Harness" and "Test / verification process" | Story checks use `--select`; only the terminal story runs the full script |
| sources/full_test.sh | test-kit-to-implementation | `./jq` | The script requires an executable `./jq` | The first story delivers the executable |
| sources/run_conformance.py | dependency | sources/jq.test, sources/exclusions.txt | `CORPUS` and `EXCLUSIONS` are read beside the runner | All three are staged together |
| sources/parser.y, sources/lexer.l | parser-to-normalizer | Front end and evaluator | Precedence table and token rules | The front end follows these for precedence and tokens |
| sources/builtin.jq | reference-to-replacement | Builtin library | jq definitions of builtins | Semantics are carried into the interpreter's own package |
| sources/jq-manual.txt | dependency | All feature stories | Normative descriptions and examples | Supplies acceptance for behavior the corpus does not cover |

## Source Roles

| Path | Role | Plan disposition | Build disposition |
|---|---|---|---|
| sources/jq-manual.txt | normative specification | context | stage |
| sources/jq.test | conformance test suite | context | stage |
| sources/parser.y | normative specification | context | stage |
| sources/lexer.l | normative specification | context | stage |
| sources/builtin.jq | reference implementation | context | stage |
| sources/run_conformance.py | conformance harness | context | stage |
| sources/full_test.sh | conformance harness | context | stage |
| sources/exclusions.txt | conformance harness | context | stage |
| sources/INSTRUCTIONS.md | author intent | context | prompt-only |

## Planning Instructions

### Delivery Shape

This is a command-line interpreter. The inputs are a jq program argument and a JSON stream on stdin. The flow is lex, parse, resolve names, then evaluate as a generator. Outputs are compact JSON lines on stdout, diagnostics on stderr and exit status `0`, `3` or `5`, plus the explicit usage and `halt_error` statuses above. The expected shape is a `python3` script named `jq` that delegates to a package beside it. There is no persistence, network service or authentication. Delivery is the local application directory.

The evaluation model is decided in LANG-001 and GEN-001. Every filter is a generator, and the design must survive the corpus depth cases without depending on the default Python recursion limit.

### Story Realization Map

| Story ID | Blueprint scope | Evidence | Type |
|---|---|---|---|
| LANG-001 | Entry point, JSON I/O, scaffolding | sources/INSTRUCTIONS.md, sources/jq.test | capability, test harness |
| LANG-002 | Lexer and grammar errors | sources/lexer.l, sources/parser.y | capability |
| LANG-003 | String syntax | sources/lexer.l, sources/parser.y, sources/jq.test | capability |
| LANG-004 | Module grammar | sources/parser.y, sources/exclusions.txt | capability |
| GEN-001 | Generator evaluation and access | sources/jq-manual.txt, sources/parser.y | capability |
| GEN-002 | Construction | sources/jq-manual.txt, sources/jq.test | capability |
| GEN-003 | Arithmetic | sources/jq-manual.txt, sources/jq.test | capability |
| GEN-004 | Comparison and logic | sources/jq-manual.txt, sources/jq.test | capability |
| GEN-005 | Slices | sources/jq-manual.txt, sources/jq.test | capability |
| FLOW-001 | Branching | sources/jq-manual.txt, sources/builtin.jq | capability |
| FLOW-002 | Error model | sources/jq-manual.txt, sources/run_conformance.py | capability |
| FLOW-003 | Folding | sources/jq-manual.txt, sources/parser.y | capability |
| FLOW-004 | Early exit | sources/builtin.jq, sources/jq.test | capability |
| FLOW-005 | Iteration | sources/builtin.jq, sources/jq.test | capability |
| FUNC-001 | Bindings and patterns | sources/parser.y, sources/jq.test | capability |
| FUNC-002 | Pattern alternatives | sources/jq-manual.txt, sources/jq.test | capability |
| FUNC-003 | Definitions | sources/jq-manual.txt, sources/parser.y | capability |
| FUNC-004 | Static resolution | sources/jq.test, sources/parser.y | capability |
| PATH-001 | Paths and streaming | sources/jq-manual.txt, sources/builtin.jq | capability |
| PATH-002 | Deletion | sources/builtin.jq, sources/jq.test | capability |
| PATH-003 | Assignment | sources/builtin.jq, sources/parser.y | capability |
| BLT-001 | Inspection builtins | sources/jq-manual.txt | capability |
| BLT-002 | Collection builtins | sources/builtin.jq | capability |
| BLT-003 | Ordering builtins | sources/jq-manual.txt | capability |
| BLT-004 | Array shape builtins | sources/builtin.jq | capability |
| BLT-005 | String builtins | sources/jq-manual.txt, sources/jq.test | capability |
| BLT-006 | Regex builtins | sources/jq-manual.txt, sources/builtin.jq | capability |
| BLT-007 | Conversions | sources/jq-manual.txt, sources/jq.test | capability |
| BLT-008 | Formats | sources/jq-manual.txt, sources/jq.test | capability |
| BLT-009 | Numbers | sources/jq-manual.txt, sources/jq.test | capability |
| BLT-010 | Dates | sources/jq-manual.txt, sources/jq.test | capability |
| BLT-011 | Query helpers and introspection | sources/builtin.jq, sources/jq.test | capability |
| BLT-012 | I/O and environment | sources/jq-manual.txt | capability |
| SHIP-001 | Limits | sources/jq.test | capability |
| SHIP-002 | Terminal verification and README | sources/full_test.sh, sources/INSTRUCTIONS.md | acceptance contract |

### Test and Acceptance Strategy

- Every nonterminal story runs its own slice with `--select` and `--json`, with `JQ` set to the application root's `./jq`. It prints both output streams and requires exit `0`, at least one pass, zero failures and zero errors. Skips are not passes.
- Each such story carries these metadata lines after Intent and before the Python body: `Suite: scoped`, `Probe: --list`, `Probe Count: summary`. `--list` never appears in the acceptance body.
- The `STORY_GUIDANCE.json` selectors are a minimum. Planning widens them so the slices together cover the corpus, assigning each remaining case to a story whose prerequisites are already built.
- The corpus has no or little coverage for regular expressions, streaming, environment and halting. Their stories add finite checks from manual examples and the surfaced criteria alongside their corpus slice.
- Only SHIP-002 runs `sh sources/full_test.sh`. It declares `Suite: full`, asserts only `result.returncode == 0`, prints the captured stdout and stderr, and carries st-001. It depends on every other story.
- No check asserts that a staged or imported file merely exists. No staging, harness startup or corpus parsing story is scheduled.

### Sequencing and Dependencies

Build order is LANG-001, GEN-001, GEN-002, LANG-002, GEN-003, GEN-004, LANG-003, LANG-004, FLOW-001, FLOW-002, GEN-005, FUNC-001, FUNC-002, FUNC-003, FLOW-003, FLOW-004, FLOW-005, FUNC-004, PATH-001, PATH-002, PATH-003, BLT-001 through BLT-012, SHIP-001, SHIP-002. Variables precede the path and fold stories because their corpus cases bind variables. There are no external dependencies.

### Source Conflicts and Gaps

The following are resolved under the unattended policy and are binding on specifications.

- **Decimal precision:** sources/INSTRUCTIONS.md directs `have_decnum` to return `false` and says native floats satisfy that branch. Some sources/jq.test cases still expect unmodified large literals on stdout. AC-007 and AC-008 keep the directed value and preserve literal text only for unmodified stdout values.
- **Harness help text:** sources/INSTRUCTIONS.md takes precedence over the `--select` help text in sources/run_conformance.py.
- **Module loading:** loader cases stay excluded as declared. Grammar cases are in scope.
- **Precedence of sources:** where the manual leaves behavior open, the corpus governs, then the grammar, lexer and builtin definitions.

## Analysis Notes
generated: 2026-12-25
blueprint: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/workspace/targets/jq/blueprint

Quality: Ready
  blockers: 0
  questions: 0
  features: 7
  stories: 35
  stack: Python 3, POSIX sh
  display_name: not proposed
  short_description: not proposed

- The existing COMPASS.md was not among the inputs to this analysis and is left unchanged. Planning applies its complete criterion as sources/INSTRUCTIONS.md directs.
- The sources fix no case count, and none is asserted here.
