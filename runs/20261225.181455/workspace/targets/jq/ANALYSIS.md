# Blueprint Analysis: drydock jq Uat Kit

## Commander Expectations

- assert the product is a Python interpreter for the jq language, run as `./jq -c '<program>'` with JSON on stdin
- assert every corpus case that runs passes, with zero failed and zero errored, and skips match the declared exclusions
- assert `sh sources/full_test.sh` exiting zero is the acceptance verdict
- assert filters are evaluated as generators with backtracking
- assert the interpreter is written from the specification, with no third-party jq implementation, binding, or system binary
- assert the product needs only `python3` and POSIX `sh`, with no installation or network access
- assert the scoring assets are never modified
- assert a concise `README.md` documents the interface, exit codes, and scoring command

## Crew

| Crew | Charge |
|---|---|
| Commander | Defines intent and decides what done means. |
| Team Lead | Confirms epic completeness and stakeholder expectations. |
| Planning Crew | Authors atomic specifications and the ordered Manifest. |
| Shipyard Crew | Builds the tickets without synchronous Commander access. |

## Story List

### Feature: Filter Contract

| ID | Story | High-level AC |
|---|---|---|
| CLI-001 | Run a filter from the command line and document its use | `./jq -c` reads stdin JSON, writes one compact value per line, exits 0, 3, or 5 per the contract, and `README.md` documents it |

### Feature: Language Front End

| ID | Story | High-level AC |
|---|---|---|
| LANG-001 | Tokenize strings, escapes, interpolation, and comments | String programs and comments behave per the lexer; invalid escapes exit 3 |
| LANG-002 | Parse the grammar and reject invalid programs | Precedence follows the grammar; syntax and static errors exit 3 |
| LANG-003 | Parse module directives without loading modules | Module grammar cases are rejected at compile time with no filesystem access |

### Feature: Generator Core

| ID | Story | High-level AC |
|---|---|---|
| CORE-001 | Compose filters with identity, pipe, comma, field access, and recursive descent | Output streams have the specified number and order |
| CORE-002 | Index, slice, and iterate arrays, strings, and objects | Negative, fractional, omitted, and NaN bounds and optional forms behave as specified |
| CORE-003 | Construct arrays and objects | Multi-output keys and values produce cartesian products |
| CORE-004 | Apply arithmetic operators across value types | Type-specific results and error messages match the corpus |
| CORE-005 | Compare, order, combine booleans, and supply alternatives | Equality, ordering, `and`, `or`, `not`, and `//` follow jq truth rules |
| CORE-006 | Generate streams with `empty` and `range` | All `range` arities evaluate every argument output |

### Feature: Bindings and Functions

| ID | Story | High-level AC |
|---|---|---|
| FUNC-001 | Bind variables and destructure arrays and objects | `as` patterns bind lexically scoped variables for each output |
| FUNC-002 | Try destructuring alternatives with `?//` | A failed match or downstream error moves to the next alternative |
| FUNC-003 | Define functions with filter and value parameters | Closures, arity, redefinition, and recursion follow lexical scope |

### Feature: Control Flow

| ID | Story | High-level AC |
|---|---|---|
| CTRL-001 | Branch with `if`, `elif`, and `else` | A branch runs once per condition output |
| CTRL-002 | Raise, catch, suppress, and halt on errors | `try`, `catch`, `?`, `error`, `halt`, `halt_error`, and `$__loc__` behave as specified |
| CTRL-003 | Accumulate with `reduce` and `foreach` | Multi-output initializers, updates, and extracts produce the specified streams |
| CTRL-004 | Stop generators early | `label`, `break`, `limit`, `skip`, `first`, `last`, `nth`, and `isempty` pull no more than needed |
| CTRL-005 | Repeat and recurse over values | `while`, `until`, `repeat`, `recurse`, and `walk` match their definitions |

### Feature: Paths and Assignment

| ID | Story | High-level AC |
|---|---|---|
| PATH-001 | Evaluate path expressions | `path` and `paths` return paths and report invalid path expressions |
| PATH-002 | Read, write, and delete by path | `getpath`, `setpath`, `delpaths`, `del`, and `pick` behave as specified |
| PATH-003 | Assign and update | `=` uses every right-hand value; `|=` uses the first and deletes on empty |
| PATH-004 | Apply arithmetic and alternative update assignment | `+=`, `-=`, `*=`, `/=`, `%=`, and `//=` update every selected path |

### Feature: Data Builtins

| ID | Story | High-level AC |
|---|---|---|
| DATA-001 | Inspect, select, and convert values by type | Length, keys, membership, type selectors, and conversions behave as specified |
| DATA-002 | Map and aggregate collections | `map`, `map_values`, entry conversion, `add`, `any`, and `all` behave as specified |
| DATA-003 | Order, group, and search arrays | Sort, group, unique, min, max, reverse, and `bsearch` follow jq ordering |
| DATA-004 | Reshape arrays and test containment | `flatten`, `transpose`, `combinations`, `contains`, and `inside` behave as specified |
| DATA-005 | Join streams with SQL-style operators | `INDEX`, `JOIN`, and `IN` return the specified results |
| DATA-006 | Convert to and from streamed form | The manual's `tostream`, `fromstream`, and `truncate_stream` examples pass |

### Feature: Text Builtins

| ID | Story | High-level AC |
|---|---|---|
| TEXT-001 | Split, join, trim, and search strings | Literal string operations and their errors match the corpus |
| TEXT-002 | Convert code points, case, and byte length | `explode`, `implode`, ASCII case, and `utf8bytelength` behave as specified |
| TEXT-003 | Format and escape output strings | Every `@` format works alone and with interpolation |
| TEXT-004 | Encode and decode JSON text | `tojson` and `fromjson` round-trip values and report invalid text |
| TEXT-005 | Match strings with regular expressions | The manual's `test`, `match`, and `capture` examples pass |
| TEXT-006 | Scan, split, and substitute by regular expression | The manual's `scan`, `split`, `splits`, `sub`, and `gsub` examples pass |

### Feature: Numbers, Dates, and Runtime Services

| ID | Story | High-level AC |
|---|---|---|
| RUN-001 | Preserve number literals and apply double arithmetic | Large literals, NaN, and infinity satisfy the non-decNumber corpus branch |
| RUN-002 | Evaluate math builtins | The math functions listed in the manual compute results or raise an error when unavailable |
| RUN-003 | Parse, convert, and format dates | UTC and local date builtins behave as specified |
| RUN-004 | Read further inputs and expose runtime information | `input`, `inputs`, `debug`, `stderr`, `env`, `$ENV`, `builtins`, and build flags behave as specified |

### Feature: Robustness and Verification

| ID | Story | High-level AC |
|---|---|---|
| GATE-001 | Enforce nesting depth limits | Deep values succeed or raise the corpus's depth errors without crashing |
| GATE-002 | Pass the complete conformance suite | `sh sources/full_test.sh` returns exit code 0 |

## Story Guidance

Named stories planning must produce. Authoritative record: `STORY_GUIDANCE.json`.

| Story ID | Provenance | Gate | Note |
|---|---|---|---|
| CLI-001 | plan | — | Interface contract |
| LANG-002 | plan | — | Suggested implementation order, step 1: lexer and parser |
| LANG-003 | plan | — | Declared exclusions: module grammar cases |
| CORE-001 | plan | — | Step 2: generator core |
| CORE-002 | plan | — | Step 2: generator core |
| CORE-003 | plan | — | Step 2: generator core |
| CORE-004 | plan | — | Step 2: generator core |
| LANG-001 | plan | — | Step 1: string interpolation and escapes; needs string addition |
| CORE-005 | plan | — | Step 2: generator core |
| CORE-006 | plan | — | Step 2: generator core |
| CTRL-001 | plan | — | Step 4: control flow |
| CTRL-002 | plan | — | Step 4: control flow |
| FUNC-001 | plan | — | Step 5: variables and destructuring |
| FUNC-003 | plan | — | Step 5: functions |
| PATH-001 | plan | — | Step 3: paths and assignment |
| PATH-002 | plan | — | Step 3: paths and assignment |
| PATH-003 | plan | — | Step 3: paths and assignment |
| PATH-004 | plan | — | Step 3: paths and assignment |
| CTRL-003 | plan | — | Step 4: control flow |
| CTRL-004 | plan | — | Step 4: control flow |
| CTRL-005 | plan | — | Step 4: control flow |
| FUNC-002 | plan | — | Step 5: alternative operator |
| DATA-001 | plan | — | Step 6: builtins |
| DATA-002 | plan | — | Step 6: builtins |
| DATA-003 | plan | — | Step 6: builtins |
| DATA-004 | plan | — | Step 6: builtins |
| DATA-005 | plan | — | Step 6: builtins |
| DATA-006 | plan | — | Step 6: builtins |
| TEXT-001 | plan | — | Step 6: builtins |
| TEXT-002 | plan | — | Step 6: builtins |
| TEXT-003 | plan | — | Step 6: builtins |
| TEXT-004 | plan | — | Step 6: builtins |
| TEXT-005 | plan | — | Manual section: Regular expressions |
| TEXT-006 | plan | — | Manual section: Regular expressions |
| RUN-003 | plan | — | Step 6: date functions |
| RUN-004 | plan | — | Step 6: input, debug, and runtime builtins |
| RUN-001 | plan | — | Step 7: numbers and edge cases |
| RUN-002 | plan | — | Manual section: Math |
| GATE-001 | plan | — | Step 7: edge cases |
| GATE-002 | plan | — | Test and verification process: the single full-corpus check |

## Surfaced Acceptance Criteria

| ID | Story ID | Criterion |
|---|---|---|
| AC-001 | CLI-001 | When no program argument is given, `./jq` writes a usage line to stderr, writes nothing to stdout, and exits nonzero. |
| AC-002 | CLI-001 | When stdin holds malformed JSON, `./jq` writes a diagnostic to stderr and exits 5, keeping any output already produced from earlier valid values. |
| AC-003 | CLI-001 | The program runs once for each JSON value on stdin in order, stops at the first uncaught runtime error, and exits 0 with no output on empty stdin. |
| AC-004 | CLI-001 | Compile and runtime failures write a diagnostic to stderr and never a Python traceback. |
| AC-005 | LANG-003 | A syntactically valid `import` or `include` exits 3 without reading the filesystem, and `modulemeta` raises a runtime error. |
| AC-006 | RUN-001 | An unmodified number literal is written to stdout preserving its literal value, while `tostring` and `tojson` render its double-precision value. |
| AC-007 | RUN-004 | `have_literal_numbers` returns `false` and `$JQ_BUILD_CONFIGURATION` is a string. |
| AC-008 | TEXT-005 | A regular-expression construct or flag that the Python standard library cannot express raises a runtime error. |
| AC-009 | RUN-003 | When `strptime` input does not match its format, the filter raises a runtime error. |
| AC-010 | GATE-001 | Each corpus case in this story's slice completes within the harness's default per-case timeout. |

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
| `sources/INSTRUCTIONS.md` | dependency | all other sources | Declares roles, precedence, and the acceptance rule | Governs planning |
| `sources/jq.test` | test-kit-to-implementation | `./jq` | `sources/run_conformance.py` runs each case as a subprocess | Stories are accepted by corpus slices |
| `sources/full_test.sh` | instruction-to-test | `sources/run_conformance.py` | Ends with `exec python3 sources/run_conformance.py` | One terminal story runs it |
| `sources/exclusions.txt` | dependency | `sources/run_conformance.py` | A stale exclusion exits 2 | Stage together with the corpus |
| `sources/parser.y`, `sources/lexer.l` | dependency | front end | Grammar, precedence, and tokens | Front end precedes evaluation |
| `sources/builtin.jq` | reference-to-replacement | builtin library | jq-defined builtin semantics | Informs builtin stories; underscore primitives need Python implementations |
| `sources/jq-manual.txt` | instruction-to-test | builtin stories | Worked examples | Supplies acceptance where the corpus has no slice |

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

A command-line filter. An executable `./jq` at the application root delegates to a Python package. The flow is: program argument, lexer, parser and static checks, then generator evaluation over each stdin JSON value, then compact JSON on stdout. Decide the generator evaluation model before writing builtins.

### Story Realization Map

Each story's Blueprint scope is its own specification. All cite `sources/INSTRUCTIONS.md` for the contract. Selectors below are candidates for `--select`. Inspect each with `--list`, and narrow it so it includes only behavior available when that story completes.

| Story ID | Evidence and related files | Type |
|---|---|---|
| CLI-001 | `sources/INSTRUCTIONS.md`, `sources/run_conformance.py` | capability, test harness |
| LANG-001 | `sources/lexer.l`, `sources/jq.test` | capability |
| LANG-002 | `sources/parser.y`, `sources/jq.test` | capability |
| LANG-003 | `sources/parser.y`, `sources/exclusions.txt` | capability |
| CORE-001 to CORE-006 | `sources/jq-manual.txt`, `sources/jq.test`, `sources/parser.y` | capability |
| FUNC-001 to FUNC-003 | `sources/jq-manual.txt`, `sources/parser.y`, `sources/jq.test` | capability |
| CTRL-001 to CTRL-005 | `sources/jq-manual.txt`, `sources/builtin.jq`, `sources/jq.test` | capability |
| PATH-001 to PATH-004 | `sources/jq-manual.txt`, `sources/builtin.jq`, `sources/jq.test` | capability |
| DATA-001 to DATA-006 | `sources/jq-manual.txt`, `sources/builtin.jq`, `sources/jq.test` | capability |
| TEXT-001 to TEXT-006 | `sources/jq-manual.txt`, `sources/builtin.jq`, `sources/jq.test` | capability |
| RUN-001 to RUN-004 | `sources/jq-manual.txt`, `sources/jq.test` | capability |
| GATE-001 | `sources/jq.test` | capability |
| GATE-002 | `sources/full_test.sh`, `sources/run_conformance.py`, `sources/exclusions.txt` | acceptance contract |

Candidate selectors:

- CLI-001: `^(true|false|null|1|\.)$`
- LANG-001: `^"(Aa|inter|u)`
- LANG-002: `^[{}]$|^\. as (\[\]|\{\}) |^\{(\(0\)|1\+2|non_const)`
- LANG-003: `^module |^include |^%::wat`
- CORE-001: `^\.foo|^\.\["foo"\]|^\."foo"|^\[\.\.\]$`
- CORE-002: `^\[range\(10\)\] \| \.\[1\.|^\[\.\[3:2\]|^\[\.\[-4`
- CORE-003: `^\{(a|"a"|x:)|^\[\[|^\[\{\}\]`
- CORE-004: `^(1\+1|2-1|25 % 7|49732|\.\+|null\+|10 \* 20|\[16)`
- CORE-005: `^\[ ?10 [<>=!]|\[\.\[\] \| not\]| // `
- CORE-006: `^\[range\(|^\[1,2,empty`
- FUNC-001: ` as [\$\[\{]`
- FUNC-002: `\?//`
- FUNC-003: `^def |; def `
- CTRL-001: `\bif `
- CTRL-002: `^try error|__loc__|catch`
- CTRL-003: `reduce|foreach`
- CTRL-004: `label |limit\(|skip\(|nth\(|first\(|isempty`
- CTRL-005: `while\(|until\(|walk\(`
- PATH-001: `(^|[^tg])path\(|\[paths\]`
- PATH-002: `getpath|setpath|delpaths|del\(|pick\(`
- PATH-003: `\|= |^\.(message|foo) = `
- PATH-004: `\+= |-= |\*= |/= |%=|//= `
- DATA-001: `toboolean|tonumber|map\(keys\)|map\(has|\|(arrays|objects|iterables|scalars|values|booleans|nulls)\]`
- DATA-002: `map\(add\)|^\[add\(|_entries|map_values|^any\(|^all\(|\[any,all\]`
- DATA-003: `sort|unique|min|max|bsearch`
- DATA-004: `flatten|transpose|contains`
- DATA-005: `INDEX\(|JOIN\(|IN\(`
- TEXT-001: `split\(|join\(|startswith|trim|index|indices`
- TEXT-002: `explode|implode|ascii_|utf8bytelength`
- TEXT-003: `@(text|base64|base64d|uri|urid|html)`
- TEXT-004: `fromjson`
- RUN-001: `have_decnum|^9E999999999|^map\(abs\)|^\. - 10`
- RUN-002: `atan|cos|sin|pow|floor|sqrt|fabs`
- RUN-003: `strftime|strptime|mktime|gmtime|strflocaltime`
- RUN-004: `try input|^debug$|builtins`
- GATE-001: `range\((9999|1000[01])\)`

DATA-006, TEXT-005, and TEXT-006 have no identified corpus cases. Their acceptance runs the manual's worked examples through `./jq`. Do not give them a zero-match selector.

### Test and Acceptance Strategy

- Each implementation story runs `sources/run_conformance.py` with its own `--select`, supplies `JQ`, asserts `result.returncode == 0`, and declares `Suite: scoped`.
- DATA-006, TEXT-005, and TEXT-006 use focused manual-example checks, as described above.
- Behavior a story owns that the corpus does not exercise (for example `halt`, `env`, `combinations`, `repeat`) gets focused checks from the manual alongside the slice.
- GATE-002 alone runs `sh sources/full_test.sh`, depends on every implementation story, declares `Suite: full`, prints captured stdout and stderr, and asserts only the return code. It proves st-001.
- No acceptance check uses `--list`, asserts file presence, asserts the summary text, or asserts a case count.

### Sequencing and Dependencies

- Build in this order: contract and front end, generator core, then paths, control flow, bindings and functions, builtins, numbers, and limits.
- Error catching (CTRL-002) precedes path error cases. Variable binding (FUNC-001) precedes `reduce` and `foreach`.
- Interpolation slices need string addition from CORE-004.
- GATE-002 is last. There are no external dependencies.

### Source Conflicts and Gaps

All items are settled under the unattended policy and are not open.

- `--select` help text versus `sources/INSTRUCTIONS.md`: the instructions govern.
- Manual module loading versus the flat source import: parse the module syntax and do not load modules (AC-005).
- Manual literal preservation versus `have_decnum` returning `false`: keep literals for unmodified stdout output, and use doubles for arithmetic, comparison, `tostring`, and `tojson` (AC-006). The corpus needs both.
- Rule that every story runs a slice versus builtins without corpus cases: use manual examples for those stories.
- Oniguruma versus the standard-library-only rule: translate to `re`; unsupported constructs raise (AC-008).
- Usage errors and malformed input are unspecified: use the narrowest behavior in AC-001 to AC-003.
- `halt_error` may set an exit status outside 0, 3, and 5: follow the manual.

## Analysis Notes
generated: 2026-12-25
blueprint: /home/barlo/projects/drydock/uat/jq/runs/20261225.181455/workspace/targets/jq/blueprint

Quality: Ready
  blockers: 0
  questions: 0
  features: 10
  stories: 40
  stack: Python (standard library), POSIX sh
  display_name: not proposed
  short_description: not proposed

The imported sources are coherent. Complete conformance is kept in universal form, with no case totals asserted. The corpus includes deep-nesting regressions and long-running generators, so recursion depth and per-case run time are design concerns from the first evaluator story.
