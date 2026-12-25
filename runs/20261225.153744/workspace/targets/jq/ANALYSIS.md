# Blueprint Analysis: drydock jq Uat Kit

## Commander Expectations

- assert the product is an executable `./jq` at the application root that runs `./jq -c '<program>'` over JSON on stdin
- assert the interpreter implements the jq language from the supplied manual, grammar, lexer and corpus, written in Python
- assert filters are generators, and backtracking is the evaluation model
- assert `sh sources/full_test.sh` exits zero, with every supplied case passing except the declared exclusions
- assert exit codes distinguish success (`0`), compile rejection (`3`) and runtime error (`5`)
- assert no third-party jq implementation, system `jq` binary, third-party runtime dependency or network access is used
- assert the four scoring assets stay byte-for-byte unmodified
- assert a concise `README.md` documents the interface, the exit codes and the scoring command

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
| CLI-001 | Executable filter with JSON input, compact output and exit codes | `./jq -c .` returns each stdin value as one compact JSON line and exits `0`; the harness starts and applies exclusions |

### Feature: Language Front End

| ID | Story | High-level AC |
|---|---|---|
| LANG-001 | Lexing of tokens, comments, strings, escapes and interpolation | Tokens and string forms follow `lexer.l`; invalid escapes are rejected with exit `3` |
| LANG-002 | Parsing of every syntactic form with correct precedence | The AST follows `parser.y` precedence, associativity, suffixes and `def` forms |
| LANG-003 | Compile-time rejection of invalid programs and module grammar | Every supplied compile-failure case exits `3` without module filesystem access |

### Feature: Generator Evaluation

| ID | Story | High-level AC |
|---|---|---|
| EVAL-001 | Stream core: pipe, comma, empty, indexing, slicing, iteration and recursive descent | Filters yield zero, one or many ordered outputs |
| EVAL-002 | Array and object construction | Multi-output parts produce the correct collections and cartesian products |
| EVAL-003 | Arithmetic, comparison, boolean and alternative operators | Type-specific operator semantics and error messages match the corpus |
| EVAL-004 | Variable binding, destructuring and the `?//` alternative | Patterns bind lexically and alternatives backtrack on failure |
| EVAL-005 | User-defined functions, closures and recursion | Filter and value parameters, redefinition and lexical scoping behave as specified |

### Feature: Control Flow

| ID | Story | High-level AC |
|---|---|---|
| CTL-001 | Conditionals, `error`, `try`/`catch` and `?` | Branches follow jq truthiness and catches preserve prior outputs |
| CTL-002 | `reduce` and `foreach` | Accumulation and extraction work over generator sources and patterns |
| CTL-003 | `label`/`break` and generator control builtins | `limit`, `skip`, `first`, `last`, `nth`, `isempty`, `range`, `while`, `until`, `repeat` and `recurse` stop and backtrack correctly |

### Feature: Paths and Assignment

| ID | Story | High-level AC |
|---|---|---|
| PATH-001 | Path expressions and path builtins | `path`, `paths`, `getpath`, `setpath`, `delpaths`, `del` and `pick` work, including invalid-path errors |
| PATH-002 | Plain, update and arithmetic assignment | All assignment operators follow path semantics, including deletion on `empty` |

### Feature: Builtin Library

| ID | Story | High-level AC |
|---|---|---|
| BLT-001 | Type, object and collection builtins | Type selectors, `length`, `keys`, `has`, `map`, entries, `add`, `any`, `all` and `walk` match the manual |
| BLT-002 | Ordering, grouping and search | `sort`, `group_by`, `unique`, `min`, `max` and `bsearch` use jq's total ordering |
| BLT-003 | Array shaping, containment and index search | `flatten`, `reverse`, `transpose`, `combinations`, `contains`, `inside` and `indices` match the manual |
| BLT-004 | String manipulation | Split, join, trim, affix, case and codepoint builtins work on Unicode text |
| BLT-005 | Format filters and formatted interpolation | Every `@` format in the manual encodes or decodes as specified |
| BLT-006 | JSON and scalar conversion | `tojson`, `fromjson`, `tostring`, `tonumber` and `toboolean` match values and error messages |
| BLT-007 | Math and numeric behavior | Math functions, `nan`, `infinite` and number predicates behave as specified |
| BLT-008 | Date and time | ISO 8601, `strptime`, `strftime`, `mktime`, `gmtime`, `localtime` and `now` work |
| BLT-009 | Regular expressions | `test`, `match`, `capture`, `scan`, `splits`, regex `split`, `sub` and `gsub` reproduce the manual examples |
| BLT-010 | Streaming utilities | `tostream`, `fromstream` and `truncate_stream` reproduce the manual examples |
| BLT-011 | SQL-style operators and builtin discovery | `INDEX`, `JOIN`, `IN` and `builtins` behave as specified |
| BLT-012 | Input, diagnostics, halting and environment | `input`, `inputs`, `debug`, `stderr`, `halt`, `halt_error`, `env`, `$__loc__` and build predicates work |

### Feature: Resource Limits

| ID | Story | High-level AC |
|---|---|---|
| LIM-001 | Bounded handling of deeply nested values and paths | Supplied depth-limit cases succeed or raise the specified catchable errors without crashing |

### Feature: Conformance Acceptance

| ID | Story | High-level AC |
|---|---|---|
| CONF-001 | Full-corpus verification and delivery README | `sh sources/full_test.sh` exits zero and `README.md` documents the contract |

## Story Guidance

Named stories planning must produce. Authoritative record: `STORY_GUIDANCE.json`.

| Story ID | Provenance | Gate | Note |
|---|---|---|---|
| CLI-001 | plan | — | INSTRUCTIONS.md, Interface contract |
| LANG-001 | plan | — | INSTRUCTIONS.md, implementation order step 1: lexer |
| LANG-002 | plan | — | INSTRUCTIONS.md, implementation order step 1: parser |
| LANG-003 | plan | — | INSTRUCTIONS.md, implementation order step 1: compile rejection |
| EVAL-001 | plan | — | INSTRUCTIONS.md, implementation order step 2: generator core |
| EVAL-002 | plan | — | INSTRUCTIONS.md, implementation order step 2: collection and cartesian products |
| EVAL-003 | plan | — | INSTRUCTIONS.md, implementation order step 2: arithmetic and comparison |
| PATH-001 | plan | — | INSTRUCTIONS.md, implementation order step 3: paths |
| PATH-002 | plan | — | INSTRUCTIONS.md, implementation order step 3: assignment |
| CTL-001 | plan | — | INSTRUCTIONS.md, implementation order step 4: conditionals and errors |
| CTL-002 | plan | — | INSTRUCTIONS.md, implementation order step 4: reductions |
| CTL-003 | plan | — | INSTRUCTIONS.md, implementation order step 4: generator control |
| EVAL-005 | plan | — | INSTRUCTIONS.md, implementation order step 5: functions |
| EVAL-004 | plan | — | INSTRUCTIONS.md, implementation order step 5: variables and destructuring |
| BLT-001 | plan | — | INSTRUCTIONS.md, implementation order step 6: objects and collections |
| BLT-002 | plan | — | INSTRUCTIONS.md, implementation order step 6: ordering |
| BLT-003 | plan | — | INSTRUCTIONS.md, implementation order step 6: arrays |
| BLT-004 | plan | — | INSTRUCTIONS.md, implementation order step 6: strings |
| BLT-005 | plan | — | INSTRUCTIONS.md, implementation order step 6: formats |
| BLT-006 | plan | — | jq-manual.txt, Convert to/from JSON |
| BLT-008 | plan | — | INSTRUCTIONS.md, implementation order step 6: dates |
| BLT-009 | plan | — | jq-manual.txt, Regular expressions |
| BLT-010 | plan | — | INSTRUCTIONS.md, implementation order step 6: streaming |
| BLT-011 | plan | — | jq-manual.txt, SQL-Style Operators and builtins |
| BLT-012 | plan | — | INSTRUCTIONS.md, implementation order step 6: input and debug |
| BLT-007 | plan | — | INSTRUCTIONS.md, implementation order step 7: numbers |
| LIM-001 | plan | — | INSTRUCTIONS.md, implementation order step 7: edge cases; jq.test depth cases |
| CONF-001 | plan | — | INSTRUCTIONS.md, Definition of Done |

## Surfaced Acceptance Criteria

| ID | Story ID | Criterion |
|---|---|---|
| AC-001 | CLI-001 | Empty or whitespace-only stdin produces no output and exits `0`. |
| AC-002 | CLI-001 | Multiple JSON values on stdin are each processed in order by the program. |
| AC-003 | CLI-001 | Malformed stdin JSON writes a diagnostic to stderr and exits `5`. |
| AC-004 | CLI-001 | The first uncaught runtime error stops execution, keeps the outputs already written and exits `5`. |
| AC-005 | CLI-001 | An invocation other than `-c <program>` writes a one-line usage message to stderr and exits `2`; no other option or help command is provided. |
| AC-006 | CLI-001 | A leading byte order mark on input is ignored. |
| AC-007 | LANG-003 | A syntactically valid `import` or `include` exits `3` with a diagnostic and reads no module or data file. |
| AC-008 | LANG-003 | An undefined function, variable or label is rejected with exit `3` before any output. |
| AC-009 | BLT-007 | A computed NaN is written as `null`, and a computed infinity as the signed maximum double. |
| AC-010 | BLT-007 | An unmodified literal beyond double range is written to stdout as its literal value, as the corpus expects, while `tojson` and `tostring` give the signed maximum-double text. |
| AC-011 | BLT-007 | Integer-valued doubles within exact range format without a trailing `.0` in output, `tostring` and error messages. |
| AC-012 | BLT-007 | A math function unavailable in the Python standard library is defined and raises a catchable error when called. |
| AC-013 | BLT-008 | Date names are formatted in English independently of the host locale, and UTC functions are independent of the host timezone. |
| AC-014 | BLT-009 | An invalid regular expression or unsupported flag raises a catchable runtime error. |
| AC-015 | BLT-012 | `modulemeta` raises a catchable runtime error without reading the filesystem. |
| AC-016 | EVAL-005 | Recursion that the corpus requires completes without exposing a Python traceback or `RecursionError`. |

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
| `sources/INSTRUCTIONS.md` | instruction-to-test | `sources/full_test.sh` | Names it the single scoring entry point | One terminal story runs it |
| `sources/full_test.sh` | dependency | `sources/run_conformance.py` | `exec python3 sources/run_conformance.py` | Stage both |
| `sources/run_conformance.py` | dependency | `sources/jq.test`, `sources/exclusions.txt` | `CORPUS` and `EXCLUSIONS` paths | Stage both; story slices use `--select` |
| `sources/jq.test` | test-kit-to-implementation | interpreter | Program, input and expected-output cases | Verifies all implementation stories |
| `sources/lexer.l` | parser-to-normalizer | `sources/parser.y` | Lexer tokens feed the grammar | LANG-001 precedes LANG-002 |
| `sources/builtin.jq` | reference-to-replacement | builtin library | Builtins defined in jq | Semantic reference for CTL, PATH and BLT stories |
| `sources/jq-manual.txt` | dependency | interpreter | Stated as the normative specification | Governs behavior the corpus does not reach |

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

This is a `cli` product. The flow is program text, then lexer, parser, static checks and generator evaluator. JSON values from stdin feed the evaluator, and compact JSON lines go to stdout. Diagnostics go to stderr. The deliverable is an executable `jq` at the application root that delegates to a Python package.

Decide the evaluation model before writing any builtin. It must support backtracking, early termination, path tracking and the recursion depth the corpus exercises. Large sources are read from disk under `sources/`.

### Story Realization Map

Every story realizes a capability unless the kind column says otherwise.

| Story ID | Blueprint scope | Evidence | Kind and slice focus |
|---|---|---|---|
| CLI-001 | Entry point and value I/O | `sources/INSTRUCTIONS.md`, `sources/run_conformance.py` | capability, test harness; identity cases |
| LANG-001 | Lexer | `sources/lexer.l` | capability; literal and escape cases |
| LANG-002 | Parser and AST | `sources/parser.y` | capability; simple value and syntax cases |
| LANG-003 | Static checks | `sources/parser.y`, `sources/jq.test` | capability; `%%FAIL` cases |
| EVAL-001 | Evaluator core | `sources/jq-manual.txt`, `sources/jq.test` | capability; access and iteration cases |
| EVAL-002 | Construction | `sources/jq-manual.txt`, `sources/parser.y` | capability; construction cases |
| EVAL-003 | Operators | `sources/jq-manual.txt`, `sources/jq.test` | capability; operator cases |
| EVAL-004 | Bindings and patterns | `sources/jq-manual.txt`, `sources/jq.test` | capability; `as` and `?//` cases |
| EVAL-005 | Functions | `sources/jq-manual.txt`, `sources/jq.test` | capability; `def` cases |
| CTL-001 | Conditionals and errors | `sources/jq-manual.txt`, `sources/jq.test` | capability; `if` and `try` cases |
| CTL-002 | Reductions | `sources/jq-manual.txt`, `sources/jq.test` | capability; `reduce` and `foreach` cases |
| CTL-003 | Generator control | `sources/builtin.jq`, `sources/jq.test` | capability; `label` and generator cases |
| PATH-001 | Paths | `sources/jq-manual.txt`, `sources/builtin.jq` | capability; path cases |
| PATH-002 | Assignment | `sources/jq-manual.txt`, `sources/builtin.jq` | capability; assignment cases |
| BLT-001 | Collection builtins | `sources/builtin.jq`, `sources/jq-manual.txt` | capability; type and collection cases |
| BLT-002 | Ordering | `sources/jq-manual.txt`, `sources/jq.test` | capability; sort and search cases |
| BLT-003 | Array shaping | `sources/builtin.jq`, `sources/jq.test` | capability; flatten, contains and indices cases |
| BLT-004 | Strings | `sources/builtin.jq`, `sources/jq.test` | capability; string cases |
| BLT-005 | Formats | `sources/jq-manual.txt`, `sources/jq.test` | capability; `@` format cases |
| BLT-006 | Conversion | `sources/jq-manual.txt`, `sources/jq.test` | capability; conversion cases |
| BLT-007 | Numbers and math | `sources/jq-manual.txt`, `sources/jq.test` | capability; numeric cases |
| BLT-008 | Dates | `sources/jq-manual.txt`, `sources/jq.test` | capability; date cases |
| BLT-009 | Regex | `sources/jq-manual.txt`, `sources/builtin.jq` | capability; manual examples |
| BLT-010 | Streaming | `sources/jq-manual.txt`, `sources/builtin.jq` | capability; manual examples |
| BLT-011 | SQL-style and discovery | `sources/builtin.jq`, `sources/jq.test` | capability; `INDEX`, `JOIN`, `IN` and `builtins` cases |
| BLT-012 | I/O and environment | `sources/jq-manual.txt`, `sources/jq.test` | capability, integration; `input`, `debug` and `$__loc__` cases |
| LIM-001 | Depth limits | `sources/jq.test` | capability; "too deep" cases |
| CONF-001 | Acceptance and README | `sources/full_test.sh`, `sources/INSTRUCTIONS.md` | acceptance contract |

### Test and Acceptance Strategy

- Each implementation story runs `sources/run_conformance.py` with a narrow `--select` expression, sets `JQ`, and asserts `returncode == 0`.
- Check every selector with `--list` while planning. It must match at least one case. `--list` is not acceptance.
- A selected case that needs a later story's behavior belongs to that later story's slice. The slices together must cover the corpus.
- Where the corpus has no case for a story's behavior (expected for regex and streaming), run `./jq` against finite manual examples instead. Do not invent a selector.
- CONF-001 alone runs `sh sources/full_test.sh`, declares `Suite: full`, asserts only `returncode == 0`, prints stdout and stderr, and carries st-001.
- No check asserts case totals, summary text or mere file presence.

### Sequencing and Dependencies

- Build in this order: CLI-001, LANG, EVAL, PATH, CTL, the remaining BLT stories, LIM-001, then CONF-001.
- PATH-001 precedes PATH-002. PATH work depends on the generator core.
- CTL-001 precedes stories whose checks use `try`/`catch`.
- LIM-001 depends on the conversion, path, ordering, containment and merge behavior it bounds.
- CONF-001 depends on every other story.
- There are no external dependencies or installation steps.

### Source Conflicts and Gaps

No blockers or open questions. These points are settled:

- The harness `--help` calls `--select` only a development aid. `INSTRUCTIONS.md` takes precedence: stories use scoped selection.
- `INSTRUCTIONS.md` permits path correction in `full_test.sh` but also declares it hash-verified. The staged paths already match, so it is not edited.
- `have_decnum` and `have_literal_numbers` return `false`. The one literal-preservation behavior retained is in AC-010.
- The regex specification names Oniguruma, while only the Python standard library is allowed. Translate the documented syntax and flags to `re`.
- The harness's default per-case timeout applies to every case, so startup and evaluation must stay within it.

## Analysis Notes
generated: 2026-12-25
blueprint: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/workspace/targets/jq/blueprint

Quality: Ready
  blockers: 0
  questions: 0
  features: 8
  stories: 28
  stack: Python
  display_name: not proposed
  short_description: not proposed

The project short description states an excluded-case figure that does not match the entries listed in `sources/exclusions.txt`. The file governs, and no acceptance check asserts either figure.
