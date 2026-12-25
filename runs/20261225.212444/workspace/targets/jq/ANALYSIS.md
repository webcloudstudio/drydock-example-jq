# Blueprint Analysis: drydock jq Uat Kit

## Commander Expectations

- assert the product is an executable named `jq` at the application root, run as `./jq -c '<program>'` with JSON on stdin
- assert the product writes each produced value to stdout as one compact JSON value per line
- assert the product exits `0` on completion, `3` on a compile error and `5` on a runtime error
- assert the interpreter is written in Python from the specification, using the standard library only
- assert filters are evaluated as backtracking generators that yield zero, one or many outputs
- assert `sh sources/full_test.sh` exits zero, with every corpus case that runs passing and only the declared exclusions skipped
- assert the four scoring assets are never modified
- assert a concise `README.md` documents the stdin/stdout interface, the exit codes and the scoring command

## Crew

| Crew | Charge |
|---|---|
| Commander | Defines intent and decides what done means. |
| Team Lead | Confirms epic completeness and stakeholder expectations. |
| Planning Crew | Authors atomic specifications and the ordered Manifest. |
| Shipyard Crew | Builds the tickets without synchronous Commander access. |

## Story List

### Feature: Command-Line Filter Interface

| ID | Story | High-level AC |
|---|---|---|
| CLI-001 | Run identity and literal programs over stdin JSON | `./jq -c` reads JSON and writes compact values, one per line, with exit `0` |
| CLI-002 | Report compile and runtime failures | Failures use exit `3` or `5`, with diagnostics on stderr only |

### Feature: Program Front End

| ID | Story | High-level AC |
|---|---|---|
| PARSE-001 | Tokenize programs, comments, strings and escapes | Tokens and escapes follow `lexer.l`, and invalid escapes are rejected |
| PARSE-002 | Parse every syntactic form with upstream precedence | Precedence and associativity follow `parser.y`, and malformed programs are rejected |
| PARSE-003 | Reject static errors | Undefined names and labels, bad object keys and bad patterns exit `3` |

### Feature: Generator Core

| ID | Story | High-level AC |
|---|---|---|
| EVAL-001 | Compose filters with pipe, comma, field access, iteration and recursive descent | Output streams have the correct values and order |
| EVAL-002 | Construct arrays and objects | Multi-output expressions form the correct cartesian products |
| EVAL-003 | Index and slice arrays and strings | Negative, fractional and out-of-range indices behave as specified |
| EVAL-004 | Apply arithmetic operators across value types | Results and type errors match the corpus |
| EVAL-005 | Compare values and apply boolean and alternative operators | Ordering, equality, truthiness and `//` behave as specified |

### Feature: Bindings and Functions

| ID | Story | High-level AC |
|---|---|---|
| BIND-001 | Bind variables and destructure arrays and objects | Bindings are lexically scoped and patterns bind correctly |
| BIND-002 | Try alternative destructuring patterns | `?//` falls through on mismatch or error and nulls unmatched names |
| BIND-003 | Define and call functions | Arity, closures, value parameters, redefinition and recursion work |

### Feature: Control Flow

| ID | Story | High-level AC |
|---|---|---|
| CTRL-001 | Branch with conditionals | Each condition output selects its own branch |
| CTRL-002 | Raise, catch and suppress errors | `error`, `try`/`catch` and `?` preserve outputs produced before an error |
| CTRL-003 | Accumulate with reduce and foreach | Intermediate and final values follow generator semantics |
| CTRL-004 | Control generators with labels, limits and ranges | `label`/`break`, `limit`, `skip`, `first`, `last`, `nth`, `isempty`, `range`, `while`, `until` and `repeat` terminate correctly |

### Feature: Paths and Assignment

| ID | Story | High-level AC |
|---|---|---|
| PATH-001 | Query and edit values by path | `path`, `paths`, `getpath`, `setpath`, `delpaths`, `del` and `pick` work, and invalid paths raise |
| PATH-002 | Assign and update through path expressions | Plain, update, arithmetic and alternative assignment behave as specified |

### Feature: Builtin Library

| ID | Story | High-level AC |
|---|---|---|
| LIB-001 | Inspect types, lengths, keys and containment | Type selectors, `has`, `in`, `contains`, `inside`, `any` and `all` match the manual |
| LIB-002 | Order and search collections | Sort, group, unique, min, max and binary search follow jq ordering |
| LIB-003 | Transform arrays and objects | Map, add, flatten, reverse, transpose, combinations, entry conversion, walk and recurse work |
| LIB-004 | Process strings | Split, join, trim, affix, search, explode, implode and case builtins handle Unicode codepoints |
| LIB-005 | Convert and format values | JSON, number, boolean and string conversions and every `@` format work |
| LIB-006 | Match and substitute with regular expressions | `test`, `match`, `capture`, `scan`, `split`, `splits`, `sub` and `gsub` match the manual examples |
| LIB-007 | Compute math functions and special numbers | Math builtins, `nan` and `infinite` behave as specified |
| LIB-008 | Parse, format and convert dates | ISO 8601 and broken-down time operations match the corpus |
| LIB-009 | Process streamed forms | `tostream`, `fromstream` and `truncate_stream` match the manual examples |
| LIB-010 | Use SQL-style operators and builtin discovery | `INDEX`, `JOIN`, `IN` and `builtins` match the manual |
| LIB-011 | Use input, diagnostic, halt and environment builtins | `input`, `inputs`, `debug`, `stderr`, `halt`, `halt_error`, `env` and `$__loc__` work |

### Feature: Numeric Fidelity and Limits

| ID | Story | High-level AC |
|---|---|---|
| NUM-001 | Preserve number literals with double-precision computation | Unmodified literals survive output, and computed results follow the non-decNumber branch |
| NUM-002 | Enforce structural depth limits | Deep structures succeed or raise catchable errors as the corpus specifies |

### Feature: Module Syntax

| ID | Story | High-level AC |
|---|---|---|
| MOD-001 | Parse module directives without loading modules | Invalid module syntax exits `3` with no filesystem access |

### Feature: Conformance Acceptance

| ID | Story | High-level AC |
|---|---|---|
| CONF-001 | Deliver a documented, fully conformant interpreter | The unfiltered supplied suite succeeds and `README.md` documents use |

## Story Guidance

Named stories planning must produce. Authoritative record: `STORY_GUIDANCE.json`.

None.

## Surfaced Acceptance Criteria

The analyze step has surfaced these acceptance criteria for `drydock plan` to fold into the relevant story's typed specification.

| ID | Story ID | Criterion |
|---|---|---|
| AC-001 | CLI-001 | The program runs once for each JSON value on stdin, in order. Empty or whitespace-only stdin produces no output and exit `0`. |
| AC-002 | CLI-001 | The built program runs without reading any file under `sources/`. |
| AC-003 | CLI-001 | An invocation other than `-c <program>` writes a usage line to stderr, writes nothing to stdout and exits non-zero. |
| AC-004 | CLI-002 | Malformed JSON on stdin produces a stderr diagnostic and exit `5`, and values already written remain. |
| AC-005 | CLI-002 | The first uncaught runtime error stops processing of any remaining input values. |
| AC-006 | CLI-002 | No Python traceback reaches the user. An internal failure, including recursion exhaustion, exits `3` during compilation and `5` during execution. |
| AC-007 | NUM-001 | An unmodified number literal is written to stdout with its original value. `tojson`, `tostring`, arithmetic, comparison and error messages use its double-precision form. |
| AC-008 | NUM-001 | `have_literal_numbers` returns `true`, while `have_decnum` returns `false`. |
| AC-009 | MOD-001 | A syntactically valid program using `import` or `include` exits `3` without filesystem access. A `module` directive with constant object metadata is accepted. |
| AC-010 | MOD-001 | `modulemeta` raises a runtime error without filesystem access. |
| AC-011 | LIB-006 | An invalid pattern, or a regex feature the standard library cannot honor (including flag `l`), raises a runtime error. |
| AC-012 | LIB-006 | Acceptance runs the manual's regex worked examples through `./jq -c`, because the corpus supplies no regex slice. |
| AC-013 | LIB-009 | Acceptance runs the manual's streaming worked examples through `./jq -c`, because the corpus supplies no streaming slice. |
| AC-014 | LIB-007 | A manual-listed math function with no standard-library support is still defined and raises a runtime error when called. |
| AC-015 | LIB-011 | `input_filename` returns `null` for stdin input. |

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
| `sources/INSTRUCTIONS.md` | instruction-to-test | `sources/full_test.sh` | It names the script as the single scoring entry point | One terminal story runs it |
| `sources/full_test.sh` | dependency | `sources/run_conformance.py` | The script executes the runner with `JQ` set | Stage both |
| `sources/run_conformance.py` | dependency | `sources/jq.test`, `sources/exclusions.txt` | `CORPUS` and `EXCLUSIONS` are opened beside the runner | Stage both; a stale exclusion exits `2` |
| `sources/jq.test` | test-kit-to-implementation | `./jq` | Each case invokes `-c` with one input line | Story slices use `--select` |
| `sources/lexer.l`, `sources/parser.y` | parser-to-normalizer | Evaluator | Tokens, precedence and syntax forms are defined there | Front end precedes evaluation |
| `sources/builtin.jq` | reference-to-replacement | Builtin library | jq-defined semantics for many builtins | Generator core, functions and `try` precede the builtins that use them |
| `sources/jq-manual.txt` | dependency | All interpreter stories | Declared normative specification | Cite it in every story |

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

The product is a command-line filter with this pipeline: program argument, lexer, parser, static checks, generator evaluator, compact JSON writer. JSON values arrive on stdin. Values leave on stdout, diagnostics leave on stderr, and the exit status is `0`, `3` or `5`. `halt_error` can set a different status.

Decide the generator evaluation model in the first front-end and core stories, before any builtin. The entry point is an executable Python script named `jq` that delegates to a package beside it. Builtin definitions live in the delivered package.

### Story Realization Map

Each Story ID is one durable Blueprint scope. Selectors are seeds for `sources/run_conformance.py --select`. Plan must check each with `--list`, then narrow any case that needs a later story and move it to that story. Assign every unmatched case to the latest story whose constructs it needs.

- **CLI-001**: capability and test harness. Evidence: `sources/INSTRUCTIONS.md`, `sources/full_test.sh`. Selector: `^(true|false|null|1|\{\}|\[\]|\.)$`
- **PARSE-001**: capability. Evidence: `sources/lexer.l`. Selector: `^"(Aa|u.vw)`
- **PARSE-002**: capability. Evidence: `sources/parser.y`. Selector: `^[{}]$`
- **PARSE-003**: capability. Evidence: `sources/parser.y`, `sources/jq.test`. Selector: `^(\{\(0\)|\{1\+2|\{non_const|\. as \$foo \||\. as (\[\]|\{\}) \||\. as \{\(true\))`
- **EVAL-001**: capability. Evidence: manual "Basic filters". Selector: `^(\.foo( \| \.bar|\.bar|_bar)?|\.\[\]|1,1|1,\.|\[\.\]|\[\.\.\])$`
- **CLI-002**: acceptance contract. Evidence: `sources/INSTRUCTIONS.md` exit table. Selector: `^[{}]$`, plus focused exit `5` checks.
- **EVAL-002**: capability. Evidence: manual "Types and Values". Selector: `^(\{a: 1\}|\{a,b,\(|\[\[2\]\]|\[\{\}\]|\[\.\[\]\])`
- **EVAL-003**: capability. Evidence: manual indexing and slicing entries. Selector: `^\[\.\[(3:2|-4)`
- **EVAL-004**: capability. Evidence: manual operator entries. Selector: `^(1\+1|2-1|25 % 7|49732 % 472|1 \+ 2 \* 2|\[16 / 4|\.a\+\.b|"asdf" \+|"inter)`
- **EVAL-005**: capability. Evidence: manual "Conditionals and Comparisons". Selector: `^(\[10 >|\[ 10 ==|\["hello" ==|\[\[1,2,3\] ==|\[\.\[\] \| not\]|\[\.\[\] \| \[\.foo\[\] //)`
- **BIND-001**: capability. Evidence: manual variable binding entry. Selector: `^(1 as \$x|\. as \{(as|\$a)|\.\[\] as \[\$a, \$b\])`
- **BIND-002**: capability. Evidence: manual `?//` entry. Selector: `\?//`
- **BIND-003**: capability. Evidence: manual "Defining Functions" and "Scoping". Selector: `^def (f|fac|a|id)\b|^def x\(`
- **CTRL-001**: capability. Evidence: manual `if-then-else-end`. Selector: `^\[(\.\[\] \| )?if \.|^\[if (1|empty|null|true|false)`
- **CTRL-002**: capability. Evidence: manual `try-catch`. Selector: `^(try error\(0\)|1, try error|1 \+ try|\.\[\] \| try error catch|\[\.\[\]\|try if)`
- **CTRL-003**: capability. Evidence: manual `reduce` and `foreach`. Selector: `^(reduce (\.|\[\[)|\[-?reduce |\[foreach \.\[\]|foreach \.\[\])`
- **CTRL-004**: capability. Evidence: manual generator entries, `sources/builtin.jq`. Selector: `label \$|^\[(limit|skip|range|while|first|nth)\(|^(isempty|nth|first)\(`
- **PATH-001**: capability. Evidence: manual path entries. Selector: `^(try )?path\(|^(\[paths\]|del\(|pick\(|delpaths|map\(getpath|map\(delpaths)`
- **PATH-002**: capability. Evidence: manual "Assignment", `sources/builtin.jq`. Selector: `^(\.message = |\.foo (=|\|=|\+=) |\.\[\] (\+=|=) |def inc|\.\[2\]\[3\] = )`
- **LIB-001**: capability. Evidence: manual builtin entries. Selector: `^(map\(keys\)|map\(has|\[\.\[\] \| length\]|\[\.\[\]\|(arrays|objects|iterables|scalars|values|booleans|nulls)\]|\[contains|\[any,all\]|any\(|all\()`
- **LIB-002**: capability. Evidence: manual sort and search entries. Selector: `sort_by|^(sort$|unique$|\[min|bsearch)`
- **LIB-003**: capability. Evidence: manual, `sources/builtin.jq`. Selector: `^(map\(add\)|map_values|flatten|transpose$|to_entries|from_entries|with_entries|walk\((\.|1)\))`
- **LIB-004**: capability. Evidence: manual string entries. Selector: `^(\[\.\[\] ?\| ?split|split\(""\)|\[\.\[\]\|(ltrimstr|rtrimstr|trimstr|startswith|endswith)|indices|index\(|trim, |ascii_upcase|join|implode)`
- **LIB-005**: capability. Evidence: manual conversion and format entries. Selector: `^(@|\[\.\[\]\|tojson|\.\[\] \| try toboolean|map\(toboolean|1 \+ tonumber|fromjson)`
- **LIB-006**: capability. Evidence: manual "Regular expressions". No corpus selector; use manual examples.
- **LIB-007**: capability. Evidence: manual "Math". Selector: `^(\[\.\[\]\|(floor|sqrt)\]|atan|\[\(3\.141592|map\(fabs\))`
- **LIB-008**: capability. Evidence: manual "Dates". Selector: `strftime|strptime|mktime|gmtime|strflocaltime`
- **LIB-009**: capability. Evidence: manual "Streaming", `sources/builtin.jq`. No corpus selector; use manual examples.
- **LIB-010**: capability. Evidence: manual "SQL-Style Operators" and `builtins`. Selector: `^(INDEX|JOIN|IN\(|builtins)|\|IN\(range`
- **LIB-011**: integration. Evidence: manual "I/O", `halt` and `$ENV` entries. Selector: `^(try input|debug$)|\$__loc__`
- **NUM-001**: capability. Evidence: manual "Identity", `sources/jq.test` number cases. Selector: `have_decnum|^9E999|^\. - 10|^map\(abs\)`
- **NUM-002**: capability. Evidence: `sources/jq.test` depth cases. Selector: `range\((9999|1000[01])\)`
- **MOD-001**: capability. Evidence: `sources/parser.y`, `sources/exclusions.txt`. Selector: `^(module|include) |^%::wat`
- **CONF-001**: acceptance contract. Evidence: `sources/INSTRUCTIONS.md`, `sources/full_test.sh`. Runs the full suite.

### Test and Acceptance Strategy

- Every implementation story declares `Suite: scoped`. It runs `sources/run_conformance.py --select <expression>` with `JQ` set and asserts `returncode == 0`.
- LIB-006 and LIB-009 have no corpus slice. They use finite checks of the manual's worked examples, never an empty selector.
- No story acceptance uses `--list`, asserts that a file exists or reads the summary text.
- Only CONF-001 declares `Suite: full`. It runs `sh sources/full_test.sh`, asserts only `returncode == 0`, prints captured stdout and stderr, and carries st-001.
- CONF-001 depends on every other story.
- Case totals are never asserted.

### Sequencing and Dependencies

1. CLI-001, then PARSE-001 to PARSE-003.
2. EVAL-001, CLI-002, then EVAL-002 to EVAL-005.
3. BIND and CTRL stories. CTRL-002 precedes the generator limits that use `error`.
4. PATH-001 before PATH-002.
5. LIB stories, then NUM and MOD. NUM-001 number representation must be designed in CLI-001 so it is not retrofitted. NUM-002 depends on paths, containment, ordering and merge.
6. CONF-001 last.

No external service, package installation or network dependency exists.

### Source Conflicts and Gaps

All items below are settled under the unattended policy. None remains open.

- **Number handling:** `sources/INSTRUCTIONS.md` says native floats satisfy the non-decNumber branch. `sources/jq.test` also requires some unmodified large literals to survive output. The selected behavior is AC-007: retain literal text for output and compute in doubles.
- **Harness help text:** the `--select` help text differs from `sources/INSTRUCTIONS.md`, which states that it governs.
- **Slice coverage:** `sources/INSTRUCTIONS.md` expects every story to run a slice, but regex and streaming have no matching corpus cases. AC-012 and AC-013 apply.
- **Exclusion count:** the short description states a different number of exclusions from the entries visible in `sources/exclusions.txt`. The file governs, and no count is asserted.
- **Unstated behaviors:** input framing, usage errors, unsupported features and module loading are settled by AC-001 to AC-015.

## Analysis Notes
generated: 2026-12-25
blueprint: /home/barlo/projects/drydock/uat/jq/runs/20261225.212444/workspace/targets/jq/blueprint

Quality: Ready
  blockers: 0
  questions: 0
  features: 10
  stories: 34
  stack: Python
  display_name: not proposed
  short_description: not proposed

Project type is `cli`. Authentication, persistence, external services and shared-state concurrency do not apply. The deployment target is a local executable run from the application root. Guardrails st-002 to st-004 restrict how the product is built; the st-001 script exit status remains the conformance verdict.
