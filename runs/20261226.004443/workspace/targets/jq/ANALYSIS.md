# Blueprint Analysis: drydock jq Uat Kit

## Commander Expectations

- assert the product is an executable `./jq` that runs `./jq -c '<program>'` over JSON on stdin and writes one compact JSON value per line
- assert every corpus case that runs passes, with none failed and none errored, and the skips match the declared exclusions
- assert the exit status of `sh sources/full_test.sh` is the whole acceptance verdict
- assert exit codes distinguish success (`0`), compile failure (`3`), and run-time failure (`5`)
- assert filters are evaluated as backtracking generators
- assert the interpreter is written in Python from the specification, with no third-party jq implementation, no system `jq`, and no third-party runtime dependency
- assert build and test need no network access or installation step
- assert the four read-only scoring assets are never modified
- assert a concise `README.md` documents the interface, exit codes, and scoring command

## Crew

| Crew | Charge |
|---|---|
| Commander | Defines intent and decides what done means. |
| Team Lead | Confirms epic completeness and stakeholder expectations. |
| Planning Crew | Authors atomic specifications and the ordered Manifest. |
| Shipyard Crew | Builds the tickets without synchronous Commander access. |

## Story List

### Feature: Command Interface

| ID | Story | High-level AC |
|---|---|---|
| CLI-001 | Executable `./jq -c` filter entry point | A program argument runs against stdin JSON and writes each result as one compact line |
| CLI-002 | JSON input decoding | Standard JSON, byte order mark, and NaN and Infinity forms decode into jq values |
| CLI-003 | JSON output encoding and number representation | Values encode compactly, with unmutated number literals preserved on stdout |
| CLI-004 | Exit codes and diagnostics | Success, compile failure, and run-time failure exit `0`, `3`, and `5`, with diagnostics on stderr |

### Feature: Language Front End

| ID | Story | High-level AC |
|---|---|---|
| LANG-001 | Tokenizer | Tokens, comments, escapes, and nested string interpolation follow `lexer.l` |
| LANG-002 | Operator and term parser | Precedence, associativity, suffixes, and object syntax follow `parser.y` |
| LANG-003 | Binding and control syntax parser | `def`, `as`, patterns, `label`, `reduce`, `foreach`, `if`, and `try` parse into an AST |
| LANG-004 | Static compile checks | Undefined names, unseen labels, and invalid constant keys exit `3` |
| LANG-005 | Module syntax handling | Invalid module forms are rejected without filesystem access |

### Feature: Generator Core

| ID | Story | High-level AC |
|---|---|---|
| CORE-001 | Generator evaluation of identity, literals, pipe, comma, and empty | Outputs appear in jq order and number, including cartesian products |
| CORE-002 | Indexing, slicing, iteration, and recursive descent | Field, index, slice, `.[]`, `?`, and `..` forms behave as the manual states |
| CORE-003 | Arithmetic operators | Arithmetic follows jq's per-type rules and error messages |
| CORE-004 | Comparison, ordering, boolean, and alternative operators | Equality, total ordering, `and`, `or`, `not`, and `//` behave as specified |
| CORE-005 | Array and object construction | Collection and object construction handle generator keys and values |
| CORE-006 | String interpolation | Interpolated expressions expand once per produced value |

### Feature: Paths and Assignment

| ID | Story | High-level AC |
|---|---|---|
| PATH-001 | Path expressions | `path(f)` yields paths and rejects invalid path expressions with jq's messages |
| PATH-002 | Path builtins | `getpath`, `setpath`, `delpaths`, `del`, `pick`, and `paths` operate on nested values |
| PATH-003 | Update assignment | `|=` and arithmetic update operators apply over every selected path, deleting on `empty` |
| PATH-004 | Plain and slice assignment | `=` emits one result per right-hand value and supports array slices |

### Feature: Control Flow

| ID | Story | High-level AC |
|---|---|---|
| CTRL-001 | Conditionals | `if`, `elif`, and `else` evaluate once per condition output |
| CTRL-002 | Error raising and catching | `error`, `try`/`catch`, and `?` preserve outputs produced before a raise |
| CTRL-003 | Reduction | `reduce` and `foreach` follow jq's backtracking semantics |
| CTRL-004 | Early termination | `label`/`break`, `limit`, `skip`, `first`, `last`, `nth`, and `isempty` stop generators |
| CTRL-005 | Iteration and recursion builtins | `range`, `while`, `until`, `repeat`, `recurse`, and `walk` produce specified streams |
| CTRL-006 | Stream predicates and SQL-style builtins | `any`, `all`, `IN`, `INDEX`, and `JOIN` match their definitions |

### Feature: Functions and Bindings

| ID | Story | High-level AC |
|---|---|---|
| FUNC-001 | User-defined functions | Arity, filter and `$` parameters, closures, redefinition, and recursion work lexically |
| FUNC-002 | Variables and destructuring | `as` bindings and array and object patterns bind as specified |
| FUNC-003 | Destructuring alternative | `?//` tries patterns in order, including after downstream errors |

### Feature: Runtime Environment

| ID | Story | High-level AC |
|---|---|---|
| IO-001 | Additional input reading | `input`, `inputs`, and `input_line_number` consume the shared stdin stream |
| IO-002 | Diagnostic output and halting | `debug`, `stderr`, `halt`, and `halt_error` behave as the manual states |
| IO-003 | Introspection bindings | `env`, `$ENV`, `$__loc__`, `builtins`, and build-configuration builtins are available |

### Feature: Data Builtins

| ID | Story | High-level AC |
|---|---|---|
| DATA-001 | Type inspection, length, and type selectors | `type`, `length`, `utf8bytelength`, and selector filters match the manual |
| DATA-002 | Object and entry builtins | `keys`, `has`, `in`, entry conversions, `map`, and `map_values` match the manual |
| DATA-003 | Array combination builtins | `add`, `flatten`, `transpose`, `combinations`, and `reverse` match the manual |
| DATA-004 | Ordering builtins | Sort, group, unique, min, max, and `bsearch` follow jq's total order |
| DATA-005 | Containment and search | `contains`, `inside`, `indices`, `index`, and `rindex` match the manual |
| DATA-006 | Value conversion | `tostring`, `tonumber`, `toboolean`, `tojson`, and `fromjson` convert or raise as specified |

### Feature: Strings and Formats

| ID | Story | High-level AC |
|---|---|---|
| STR-001 | Trimming builtins | Prefix, suffix, and whitespace trimming match the corpus |
| STR-002 | Splitting, joining, and codepoint builtins | `split`, `join`, `explode`, `implode`, and ASCII case conversion match the corpus |
| STR-003 | Format strings | Every manual `@` format works as a filter and with interpolation |

### Feature: Regular Expressions

| ID | Story | High-level AC |
|---|---|---|
| REGEX-001 | Matching builtins | `test`, `match`, and `capture` honor jq flags and result shapes |
| REGEX-002 | Regex scanning and splitting | `scan`, `splits`, and two-argument `split` yield the manual's results |
| REGEX-003 | Substitution | `sub` and `gsub` support named captures and replacement streams |

### Feature: Numbers and Math

| ID | Story | High-level AC |
|---|---|---|
| MATH-001 | One-input math functions | The manual's zero-argument math functions return double results |
| MATH-002 | Multi-input math functions | The manual's two-argument and three-argument math functions ignore the input |
| MATH-003 | Special numbers and absolute value | NaN, infinity, classification builtins, and `abs` behave as specified |

### Feature: Dates

| ID | Story | High-level AC |
|---|---|---|
| DATE-001 | Time conversion | `now`, `gmtime`, `localtime`, and `mktime` convert broken-down time |
| DATE-002 | Time formatting and parsing | `strptime`, `strftime`, `strflocaltime`, and ISO 8601 builtins round-trip |

### Feature: Streaming

| ID | Story | High-level AC |
|---|---|---|
| STREAM-001 | Stream form builtins | `tostream`, `fromstream`, and `truncate_stream` match the manual |

### Feature: Conformance and Delivery

| ID | Story | High-level AC |
|---|---|---|
| CONF-001 | Full-corpus verification and README | The unfiltered scoring script exits zero and the README documents the contract |

## Story Guidance

Named stories planning must produce. Authoritative record: `STORY_GUIDANCE.json`.

None.

## Surfaced Acceptance Criteria

| ID | Story ID | Criterion |
|---|---|---|
| AC-001 | CLI-001 | When the program argument is missing, `./jq` writes a usage line to stderr and exits `2`. |
| AC-002 | CLI-002 | When stdin holds several JSON values, the program runs once for each value that `input` has not consumed. |
| AC-003 | CLI-002 | When stdin holds invalid JSON, `./jq` writes a diagnostic to stderr and exits `5`. |
| AC-004 | CLI-002 | JSON nested beyond the corpus depth limit raises the corpus's "Exceeds depth limit for parsing" error. |
| AC-005 | CLI-003 | An unmutated number literal, including a large integer or huge exponent, is written to stdout in a form that decodes to the same value as the literal. |
| AC-006 | CLI-003 | `tostring`, `tojson`, and error-message dumps render numbers in IEEE754 double form, consistent with `have_decnum` returning `false`. |
| AC-007 | CLI-003 | Serializing a value nested beyond the depth limit emits the corpus's `<skipped: too deep>` marker. |
| AC-008 | CLI-004 | No accepted or rejected input ends in a Python traceback; an internal recursion or resource failure is reported on stderr with exit `5`. |
| AC-009 | CLI-004 | Values produced before an uncaught run-time error are written to stdout before exit `5`. |
| AC-010 | CORE-001 | Recursion and nesting at the depths the corpus exercises complete without exhausting the Python stack and within the harness's per-case timeout. |
| AC-011 | CORE-003 | Recursive object merge beyond the depth limit raises "Object merge too deep". |
| AC-012 | CORE-004 | Equality and ordering beyond the depth limit raise the corpus's "Equality check too deep" and "Comparison too deep" errors. |
| AC-013 | PATH-002 | Path operations beyond the depth limit raise "Path too deep". |
| AC-014 | DATA-005 | Containment beyond the depth limit raises "Containment check too deep". |
| AC-015 | LANG-005 | A syntactically valid `import` or `include` exits `3` without reading any file; a `module` directive with constant object metadata is accepted. |
| AC-016 | LANG-005 | `modulemeta` raises a run-time error, because module loading is outside this kit. |
| AC-017 | REGEX-001 | jq named-group syntax `(?<name>...)` is accepted and match offsets and lengths count codepoints. |
| AC-018 | REGEX-001 | An invalid regular expression or unsupported flag raises a catchable run-time error. |
| AC-019 | IO-002 | `halt` exits `0`; `halt_error` exits with its argument, default `5`, after writing its input raw to stderr. |
| AC-020 | DATE-002 | UTC builtins give the same results regardless of the host timezone and locale. |
| AC-021 | MATH-001 | A listed math function that Python cannot provide is defined and raises a run-time error when called. |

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
| `sources/INSTRUCTIONS.md` | instruction-to-test | `sources/full_test.sh` | Names it the single scoring entry point | Terminal story gates on it |
| `sources/full_test.sh` | dependency | `sources/run_conformance.py` | Executes the runner with `JQ="$PWD/jq"` | Stage both; `./jq` must be executable |
| `sources/run_conformance.py` | test-kit-to-implementation | `sources/jq.test`, `sources/exclusions.txt` | Reads both from its own directory | Stage all three together |
| `sources/lexer.l`, `sources/parser.y` | dependency | LANG stories | Define tokens and grammar | Front end precedes evaluation |
| `sources/builtin.jq` | reference-to-replacement | Builtin stories | Defines builtins in jq | Functions, paths, and control flow precede builtins that rely on them |
| `sources/jq-manual.txt` | instruction-to-test | `sources/jq.test` | Normative description with worked examples | Supplies story assertions where the corpus has no case |

## Source Roles

| Path | Role | Plan disposition | Build disposition |
|---|---|---|---|
| sources/INSTRUCTIONS.md | author intent | context | prompt-only |
| sources/jq-manual.txt | normative specification | context | stage |
| sources/jq.test | conformance test suite | context | stage |
| sources/parser.y | normative specification | context | stage |
| sources/lexer.l | normative specification | context | stage |
| sources/builtin.jq | reference implementation | context | stage |
| sources/run_conformance.py | conformance harness | context | stage |
| sources/full_test.sh | conformance harness | context | stage |
| sources/exclusions.txt | conformance harness | context | stage |

## Planning Instructions

### Delivery Shape

The product is a `cli` filter: an executable `jq` script at the application root that delegates to a Python package beside it. The flow is: parse arguments, tokenize, parse, run static checks, decode stdin, evaluate as a generator, encode each output. Input is a program argument and JSON on stdin. Outputs are JSON lines on stdout, diagnostics on stderr, and an exit code. The package must not depend on `sources/` at run time; jq-defined builtins live inside the package.

Decide the evaluation model in CORE-001, before any builtin. It must support backtracking, early exit, and the corpus's deep recursion.

Numbers follow one selected behavior. `have_decnum` returns `false`. Arithmetic, comparison, `tostring`, `tojson`, and error dumps use doubles. A number keeps its source literal for stdout until an operation changes it.

### Story Realization Map

The slice focus column names the constructs each story's `--select` expression should target. All evidence paths are under `sources/`.

| Story ID | Blueprint scope | Evidence | Capability type | Slice focus |
|---|---|---|---|---|
| CLI-001 | entry point | `INSTRUCTIONS.md`, `run_conformance.py` | capability | trivial literal programs |
| CLI-002 | input codec | `jq.test`, `jq-manual.txt` | capability | byte order mark, identity, NaN input |
| CLI-003 | output codec | `jq.test`, `jq-manual.txt` | capability | number literal programs |
| CLI-004 | exit contract | `INSTRUCTIONS.md`, `run_conformance.py` | acceptance contract | `%%FAIL` and raising programs |
| LANG-001 | lexer | `lexer.l` | capability | string escapes, comments |
| LANG-002 | expression grammar | `parser.y` | capability | precedence expressions |
| LANG-003 | statement grammar | `parser.y` | capability | binding and control forms |
| LANG-004 | static checks | `parser.y`, `jq.test` | capability | undefined variable and label, constant keys |
| LANG-005 | module syntax | `parser.y`, `exclusions.txt` | capability | `module`, `include`, `%::wat` |
| CORE-001 | evaluator | `INSTRUCTIONS.md`, `jq-manual.txt` | capability | pipe, comma, `empty` |
| CORE-002 | indexing | `jq-manual.txt`, `jq.test` | capability | field, slice, iterator |
| CORE-003 | arithmetic | `jq-manual.txt`, `parser.y` | capability | `+ - * / %` |
| CORE-004 | comparisons and logic | `jq-manual.txt`, `jq.test` | capability | comparisons, `//` |
| CORE-005 | construction | `jq-manual.txt`, `parser.y` | capability | array and object literals |
| CORE-006 | interpolation | `lexer.l`, `jq.test` | capability | `\(` programs |
| PATH-001 | path expressions | `jq-manual.txt`, `jq.test` | capability | `path(` |
| PATH-002 | path builtins | `jq-manual.txt`, `builtin.jq` | capability | `getpath`, `setpath`, `delpaths`, `del`, `pick` |
| PATH-003 | update assignment | `builtin.jq`, `jq.test` | capability | `|=`, `+=` |
| PATH-004 | plain assignment | `builtin.jq`, `jq.test` | capability | ` = ` |
| CTRL-001 | conditionals | `jq-manual.txt` | capability | `if` |
| CTRL-002 | errors | `jq-manual.txt`, `jq.test` | capability | `try`, `catch` |
| CTRL-003 | reduction | `jq-manual.txt` | capability | `reduce`, `foreach` |
| CTRL-004 | early termination | `builtin.jq`, `jq.test` | capability | `label`, `limit`, `first` |
| CTRL-005 | iteration builtins | `builtin.jq` | capability | `range`, `while`, `walk` |
| CTRL-006 | stream predicates | `builtin.jq` | capability | `any`, `all`, `IN` |
| FUNC-001 | functions | `jq-manual.txt`, `parser.y` | capability | `def ` |
| FUNC-002 | bindings | `jq-manual.txt`, `jq.test` | capability | ` as ` |
| FUNC-003 | pattern alternative | `jq-manual.txt`, `jq.test` | capability | `?//` |
| IO-001 | input builtins | `jq-manual.txt`, `builtin.jq` | capability | `input` |
| IO-002 | diagnostics and halt | `jq-manual.txt` | capability | `debug` |
| IO-003 | introspection | `jq-manual.txt`, `jq.test` | capability | `builtins`, `__loc__` |
| DATA-001 | type builtins | `jq-manual.txt`, `builtin.jq` | capability | `length`, selectors |
| DATA-002 | object builtins | `builtin.jq` | capability | `keys`, `has`, entries |
| DATA-003 | array builtins | `builtin.jq` | capability | `add`, `flatten`, `transpose` |
| DATA-004 | ordering builtins | `jq-manual.txt` | capability | `sort`, `unique`, `bsearch` |
| DATA-005 | search builtins | `jq-manual.txt`, `jq.test` | capability | `contains`, `indices` |
| DATA-006 | conversion | `jq-manual.txt`, `jq.test` | capability | `tonumber`, `fromjson` |
| STR-001 | trimming | `jq.test`, `builtin.jq` | capability | `trim` |
| STR-002 | split and codepoints | `jq.test`, `builtin.jq` | capability | `split`, `join`, `implode` |
| STR-003 | formats | `jq-manual.txt`, `jq.test` | capability | `@` |
| REGEX-001 | regex matching | `jq-manual.txt`, `builtin.jq` | capability | manual examples |
| REGEX-002 | regex split and scan | `jq-manual.txt`, `builtin.jq` | capability | manual examples |
| REGEX-003 | substitution | `jq-manual.txt`, `builtin.jq` | capability | manual examples |
| MATH-001 | unary math | `jq-manual.txt` | capability | `floor`, `sqrt`, trigonometry |
| MATH-002 | n-ary math | `jq-manual.txt` | capability | `pow` |
| MATH-003 | special numbers | `jq-manual.txt`, `jq.test` | capability | `nan`, `infinite`, `abs` |
| DATE-001 | time conversion | `jq-manual.txt`, `jq.test` | capability | `gmtime`, `mktime` |
| DATE-002 | time format and parse | `jq-manual.txt`, `jq.test` | capability | `strftime`, `strptime` |
| STREAM-001 | stream form | `jq-manual.txt`, `builtin.jq` | capability | manual examples |
| CONF-001 | terminal verification | `full_test.sh`, `INSTRUCTIONS.md` | acceptance contract and integration | complete suite |

### Test and Acceptance Strategy

Each implementation story runs `sources/run_conformance.py` with `JQ` set and a scoped `--select`, asserts `result.returncode == 0`, and declares `Suite: scoped`.

While planning, check every selector with `--list`. It must match at least one case, and every matched case must depend only on behavior built by that point. Anchor or narrow selectors where a construct name appears inside unrelated programs. Together the slices must cover the corpus. `--list` is never acceptance for a behavior story.

Where no supplied case covers a story, a selector would be empty. This is expected for regex, streaming, halting, and parts of other stories. Assert those behaviors with finite direct `./jq -c` invocations taken from the manual's examples.

Only CONF-001 runs the whole corpus. It depends on every other story, declares `Suite: full`, runs `sh sources/full_test.sh`, prints captured stdout and stderr, asserts only `returncode == 0`, and proves `st-001`. No acceptance check asserts the summary text, a case count, or file presence.

### Sequencing and Dependencies

1. CLI entry point, codecs, and exit contract.
2. Tokenizer, parser, and static checks.
3. Generator core.
4. User-defined functions and variable bindings, which jq-defined builtins need.
5. Paths, then assignment.
6. Control flow, then `?//`.
7. Builtin families, runtime environment, math, dates, and streaming.
8. Terminal verification.

There are no external dependencies beyond `python3` and POSIX `sh`. Confirm the staged paths under `sources/` before use. Path correction is the only edit ever permitted to the harness script, and the imported inventory indicates none is needed.

### Source Conflicts and Gaps

All items are resolved; none is a blocker or questionnaire.

- **Number precision:** `INSTRUCTIONS.md` says native floats satisfy the non-decNumber branch. `jq.test` also expects some unmutated large literals to survive on stdout. Both are met by the number behavior stated under Delivery Shape.
- **`--select` help text:** `INSTRUCTIONS.md` overrides the help text in `run_conformance.py`.
- **Module loading:** The loader cases are declared exclusions. The narrowest behavior is AC-015 and AC-016.
- **Command-line options:** Only `-c` is supported. Usage documentation belongs in `README.md`.

## Analysis Notes
generated: 2026-12-25
blueprint: /home/barlo/projects/drydock/uat/jq/runs/20261226.004443/workspace/targets/jq/blueprint

Quality: Ready
  blockers: 0
  questions: 0
  features: 14
  stories: 50
  stack: Python
  display_name: not proposed
  short_description: not proposed

The unattended UAT policy applies: ambiguities are resolved above from the sources and their stated precedence.
