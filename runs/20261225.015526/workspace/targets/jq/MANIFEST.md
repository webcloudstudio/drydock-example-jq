# MANIFEST: jq
updated: 2026-12-25T02:38:26+00:00
state: approved
blocks:      21

applied_specs: |
  ARCHITECTURE.md sha256=e132a10a1c8c8f1ab188cafa81e5950e4e23c10b70ab0312db42df4c68c34a8d commit=12945f733f01fe22370aec5552837c69371ff629 applied_by=block-2 applied_at=2026-12-25T02:41:10+00:00 build_sha256=7fa0b40381239621d25b9cd4fad75b04f6920ad88d4b58385fb01ae837169a9b
  ARCHITECTURE_compact.md sha256=aa957ada23250b04088c30e682e5092db58e6a63ebd7ac25dcbeaab6716e6f94 commit=39bb80df321bda1ed600b3681109680050f1fa47 applied_by=block-9 applied_at=2026-12-25T03:02:06+00:00 build_sha256=aa957ada23250b04088c30e682e5092db58e6a63ebd7ac25dcbeaab6716e6f94
  FEATURE-Access.md sha256=f1432e40fd008603619cdb012ce90349233b2901ddff70a44616195bd5ca88ee commit=12945f733f01fe22370aec5552837c69371ff629 applied_by=block-7 applied_at=2026-12-25T02:56:30+00:00 build_sha256=93b51090e0c562da960ff8a72a8843916bfcdb5affc92594fbdef65d30300b60
  FEATURE-Arithmetic.md sha256=b2636eebb0b69f7e24edbb854a5283dd15c958e1f4284f5861d960019b8986de commit=12945f733f01fe22370aec5552837c69371ff629 applied_by=block-9 applied_at=2026-12-25T03:02:06+00:00 build_sha256=effba6ec878e105645aaf2244c9aae1f3638d7dd01ea4574c67a2504e9cf09fa
  FEATURE-EntryPoint.md sha256=129d033208ae4090bae1bbb8a5b44b6ee4b820ea98f80c584c937544e33c7083 commit=12945f733f01fe22370aec5552837c69371ff629 applied_by=block-6 applied_at=2026-12-25T02:53:00+00:00 build_sha256=948eab19a1e73c7bed825303076644990ec00ea369a5c8d9b9b2b9e5fd6ff045
  FEATURE-GeneratorCore.md sha256=a1f85b2f50c71e6f574ba379f31aadf526d55814379f1f0446aa0c6dce6adf36 commit=12945f733f01fe22370aec5552837c69371ff629 applied_by=block-5 applied_at=2026-12-25T02:51:13+00:00 build_sha256=cf2e13f6eaeed021c96ddad11545586f249f3d5a3e0e96ba50fcf61798de1a08
  FEATURE-HarnessReadiness.md sha256=aa814c86ad852f557f1b922c18891de933c2623bd06e857337e759b607fcaeac commit=12945f733f01fe22370aec5552837c69371ff629 applied_by=block-2 applied_at=2026-12-25T02:41:10+00:00 build_sha256=a27692132498a982df13fb4b70bc393751ec6610d9c43c2693af9a37d70628cd
  FEATURE-JsonInput.md sha256=9bbd3f464cf6722455e596ec28a23d5f3d6ebc94f6e895f8daaa07aeb5d982a0 commit=12945f733f01fe22370aec5552837c69371ff629 applied_by=block-3 applied_at=2026-12-25T02:45:04+00:00 build_sha256=dd1b547bef6c7303b1f22c520a5d2e8fd6b40121850fc5aa7401ab4a6650f561
  FEATURE-Lexer.md sha256=75549e9bf89bd46c9537e1c17ef0718bf7eb757cef749b33c22ac2c38cef6186 commit=12945f733f01fe22370aec5552837c69371ff629 applied_by=block-3 applied_at=2026-12-25T02:45:04+00:00 build_sha256=01254277cf70bf2adc0b86c3984c303dcfffaeb2b9f6b4f3911f131496375152
  FEATURE-NumbersAndOutput.md sha256=28d08c9b74096edf7625487e2fa80c542faa3327e718d1a4144244fcb235188b commit=12945f733f01fe22370aec5552837c69371ff629 applied_by=block-2 applied_at=2026-12-25T02:41:10+00:00 build_sha256=8d8035597c174ff1a6a169523d2fcffc28b904f1d02577a98fac4e01d11ef016
  FEATURE-ObjectConstruction.md sha256=2a07683c05bc707fcd5efc85c48ff0e2abb453eb6af1774aed454ea73b8de557 commit=12945f733f01fe22370aec5552837c69371ff629 applied_by=block-8 applied_at=2026-12-25T02:58:29+00:00 build_sha256=5f9303c67aadc9144106d62436e7cff98d991004b58bf5683ffcb81453753b14
  FEATURE-Parser.md sha256=7a7d5e3c02c7d0b258b0c850288850c664672430cb4f03ca49bd36cd2b7b5cc4 commit=12945f733f01fe22370aec5552837c69371ff629 applied_by=block-4 applied_at=2026-12-25T02:49:19+00:00 build_sha256=e2c0024ee8aee5b0ac376f46dad7f9a2155c003f2da1b513ca7e9631c3e0a738

## story 1: Establish the Python project root, package skeleton, environment manifest and test runner.
id:           foundation
finding: ADVISORY: implemented, not verified — no governed acceptance command covers this story. Declare one in ACCEPTANCE.json to gate it.
evidence: evidence/block-1.md
summary:      Establish the Python project root, package skeleton, environment manifest and test runner.
type:         foundational
kind:         capability
phase:        1
block:        1
implements:   ARCHITECTURE.md
instructions: |
  Create the standard-library-only project root: the package jqi, pyproject.toml with no runtime dependency, the committed uv.lock, and the pytest runner (pytest is a development tool only).
  Record the pipeline and module ownership in ARCHITECTURE.md: program argument, lexer, parser, static resolution, generator evaluation of each stdin value, compact encoder on stdout.
  The evaluation model is fixed here. A compiled filter is a Python generator over an input and a lexical environment. It yields outputs in order, backtracks by resuming, and can run in path mode, where each output carries the path it came from. No filter is a function returning one value.
  Never write any file under sources/. Do not create the root jq executable in this story.
stack:        common.md, python.md
stack_mode:   builder
size:         12313
provides:     jqi-package
acceptance:   yes
state: closed/implemented

## story 2: Prove the staged conformance assets parse, agree and are complete.
id: HARN-001
finding: ADVISORY: implemented, not verified — every criterion this story declared settled UNVERIFIED, so nothing was measured against the built code. Repair the criteria in the Blueprint and rebuild to obtain a verdict.
evidence: evidence/block-2.md
summary: Prove the staged conformance assets parse, agree and are complete.
type: service
kind: test harness
phase: 1
block: 2
implements: FEATURE-HarnessReadiness.md
covers: HARN-001
accepts: st-001
context: ARCHITECTURE_compact.md
stack: common.md, python.md
stack_mode: consumer
size: 11934
provides: conformance-harness
consumes: jqi-package
instructions: |
  The assets under sources/ are staged byte-for-byte and are read-only.
  Follow the COMPASS section on the staging story exactly. In process, put sources on sys.path, import run_conformance, call parse_corpus, parse_exclusions and apply_exclusions, and assert 550 cases and 13 excluded. Do not launch the harness.
  COMPASS overrides the STORY_GUIDANCE gate for this id.
  Rule for every later story: a behavioral criterion is the COMPASS template, which runs the harness with only the select and json options, supplies JQ by extending the inherited environment, and asserts a non-zero case count, zero fail, zero error and exit 0. Do not pass any other harness option, and do not add Probe declarations.
acceptance: yes
depends: foundation
state: closed/implemented

## story 3: Represent jq numbers and encode values as compact JSON.
id: JSON-002
finding: ADVISORY: implemented, not verified — no governed acceptance command covers this story. Declare one in ACCEPTANCE.json to gate it.
evidence: evidence/block-2.md
summary: Represent jq numbers and encode values as compact JSON.
type: service
kind: capability
phase: 1
block: 2
implements: FEATURE-NumbersAndOutput.md
covers: JSON-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11567
provides: jqi.values.JNum, jqi.encoder.dumps
consumes: jqi-package
instructions: |
  A number carries its IEEE754 double and, only when it came from an unmodified literal, its source spelling.
  The stdout encoder writes a preserved spelling when that spelling is valid JSON. Arithmetic, comparison, tojson, tostring and error text use the double. have_decnum behaviour is false.
  Computed NaN encodes as null. Computed infinity encodes as the largest finite double with its sign.
  Format computed doubles as jq does: shortest round-trip digits, no trailing .0, and exponent form (for example 1e+17) only when the decimal exponent is at most -4 or exceeds the digit count plus 15.
  Encode compactly with JSON string escapes, preserving object insertion order. Encode without Python recursion, and write the marker <skipped: too deep> beyond depth 10000.
  Booleans are never numbers. Test this interface in process. The large-number corpus cases belong to CORE-005.
acceptance: yes
depends: foundation
state: closed/implemented

## story 4: Decode the stream of JSON values on standard input.
id: JSON-001
finding: ADVISORY: implemented, not verified — no governed acceptance command covers this story. Declare one in ACCEPTANCE.json to gate it.
evidence: evidence/block-3.md
summary: Decode the stream of JSON values on standard input.
type: service
kind: capability
phase: 1
block: 3
implements: FEATURE-JsonInput.md
covers: JSON-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11775
provides: jqi.decoder.read_values
consumes: jqi.values.JNum
instructions: |
  Decode successive whitespace-separated JSON texts lazily, so that input and inputs can later share the same reader.
  Skip a leading byte order mark. Accept the escapes, NaN, -NaN, Infinity and -Infinity forms the corpus requires, and reject NaN with a payload. Keep each number's spelling.
  The parser is iterative, with a nesting limit of 10000 that raises an error containing the text Exceeds depth limit for parsing.
  Malformed input raises a decoding error whose message follows the corpus forms used by fromjson. Test in process.
acceptance: yes
depends: JSON-002
state: closed/implemented

## story 5: Tokenize jq programs.
id: LANG-001
finding: ADVISORY: implemented, not verified — no governed acceptance command covers this story. Declare one in ACCEPTANCE.json to gate it.
evidence: evidence/block-3.md
summary: Tokenize jq programs.
type: service
kind: capability
phase: 1
block: 3
implements: FEATURE-Lexer.md
covers: LANG-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11510
provides: jqi.lexer.tokenize
consumes: jqi.values.JNum
instructions: |
  Follow sources/lexer.l: the longest match wins, and a state stack tracks parentheses, brackets, braces, string interpolation, strings and comments.
  A mismatched closer is an invalid character. A comment continues onto the next line after an odd number of trailing backslashes.
  Handle FIELD, BINDING, FORMAT, LITERAL, namespaced identifiers, keywords and multi-character operators. Decode string escapes with JSON rules and reject invalid escapes.
  Keep source positions for $__loc__. Failures are compile errors. Test in process.
acceptance: yes
depends: JSON-002
state: closed/implemented

## story 6: Parse tokens into an abstract syntax tree.
id: LANG-002
finding: ADVISORY: implemented, not verified — no governed acceptance command covers this story. Declare one in ACCEPTANCE.json to gate it.
evidence: evidence/block-4.md
summary: Parse tokens into an abstract syntax tree.
type: service
kind: capability
phase: 1
block: 4
implements: FEATURE-Parser.md
covers: LANG-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12836
provides: jqi.parser.parse
consumes: jqi.lexer.tokenize
instructions: |
  Implement every production of sources/parser.y with its declared precedence and associativity: def, as with patterns and ?//, label and break, pipe, comma, //, assignments, boolean, comparison and arithmetic operators, all Term suffix forms, object construction, reduce, foreach, if, try, formats, string interpolation and $__loc__.
  Parse the module, import and include grammar, including the constant-object metadata checks. Never read the filesystem.
  Keywords are legal as object keys and variable names where the grammar and corpus allow them. The private $$$$ form need not be supported.
  Syntax errors raise a compile error. Test tree shapes in process.
acceptance: yes
depends: LANG-001
state: closed/implemented

## story 7: Evaluate identity, literals, pipe, comma, empty and array collection as generators.
id: CORE-001
finding: ADVISORY: implemented, not verified — no governed acceptance command covers this story. Declare one in ACCEPTANCE.json to gate it.
evidence: evidence/block-5.md
summary: Evaluate identity, literals, pipe, comma, empty and array collection as generators.
type: service
kind: capability
phase: 1
block: 5
implements: FEATURE-GeneratorCore.md
covers: CORE-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10839
provides: jqi.compiler.compile_program, jqi.builtins.register, jqi.errors.JqError
consumes: jqi.parser.parse, jqi.encoder.dumps
instructions: |
  Compile the tree into generator closures following the evaluation model in ARCHITECTURE.md, including the path-mode contract that PATH-001 later uses.
  Define the error types (runtime error carrying a jq value, break, halt, compile error) and a builtin registry keyed by name and arity. A call to an unregistered function or an unbound variable is a compile error.
  Include unary minus on numbers, because literal -1 and negative indices need it.
  Outputs are lazy: values yielded before a later error remain delivered.
  Test in process through compile_program. The CLI corpus slice for these constructs is run by HARN-002.
acceptance: yes
depends: LANG-002, JSON-002
state: closed/implemented

## story 8: Provide the executable jq with its stdin, stdout and exit-status contract.
id: HARN-002
finding: ADVISORY: implemented, not verified — no governed acceptance command covers this story. Declare one in ACCEPTANCE.json to gate it.
evidence: evidence/block-6.md
summary: Provide the executable jq with its stdin, stdout and exit-status contract.
type: service
kind: integration
phase: 1
block: 6
implements: FEATURE-EntryPoint.md
covers: HARN-002
context: ARCHITECTURE_compact.md
stack: common.md, python.md
stack_mode: consumer
size: 13084
provides: jq -c
consumes: jqi.compiler.compile_program, jqi.decoder.read_values, jqi.encoder.dumps, conformance-harness
instructions: |
  Add the executable file jq at the root as a Python script that delegates to jqi. It uses .venv/bin/python when present and otherwise python3, and it needs no installation.
  Only -c <program> is accepted; any other invocation writes usage to stderr and exits 2.
  Compile once before reading input, and exit 3 on a compile error. Run the program for each input value in order, writing and flushing one compact line per output. Empty stdin exits 0.
  An uncaught runtime error or malformed input stops processing, reports on stderr and exits 5. An internal failure, including recursion exhaustion, gives a one-line diagnostic and exit 5, never a traceback.
  Run evaluation in a thread with an enlarged stack and a raised recursion limit.
  Corpus slice: ^\.$|^(true|false|null|1|-1|\[\]|\[\.\]|\[\[2\]\]|1,1|1,\.|null,1,null)$
acceptance: yes
depends: CORE-001, JSON-001, HARN-001
state: closed/implemented

## story 9: Access fields, indexes, slices, iteration and recursive descent.
id: CORE-002
finding: ADVISORY: implemented, not verified — no governed acceptance command covers this story. Declare one in ACCEPTANCE.json to gate it.
evidence: evidence/block-7.md
summary: Access fields, indexes, slices, iteration and recursive descent.
type: service
kind: capability
phase: 1
block: 7
implements: FEATURE-Access.md
covers: CORE-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11701
provides: jqi.ops.access
consumes: jq -c
instructions: |
  Implement field and string-key access, array indexes including negative, fractional and NaN, array and string slices with jq's rounding and clamping, array-in-array indexing, .[] and .., and each ? form.
  For .[a], the index expression is evaluated against the outer input and produces one result per value, in order.
  Missing keys and out-of-range indexes yield null. Errors carry jq's messages.
  Every operation is path-aware. Strings index by codepoint.
acceptance: yes
depends: HARN-002
state: closed/implemented

## story 10: Construct objects with cartesian products over keys and values.
id: CORE-003
finding: ADVISORY: implemented, not verified — no governed acceptance command covers this story. Declare one in ACCEPTANCE.json to gate it.
evidence: evidence/block-8.md
summary: Construct objects with cartesian products over keys and values.
type: service
kind: capability
phase: 1
block: 8
implements: FEATURE-ObjectConstruction.md
covers: CORE-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10544
provides: jqi.ops.objects
consumes: jqi.ops.access
instructions: |
  Support literal, keyword, string, parenthesized, variable and shorthand keys. Multi-output keys and values produce the product in order, with the leftmost pair varying slowest. A later duplicate key wins.
  A non-string key raises a runtime error. The constant-key compile rejection belongs to LANG-003.
acceptance: yes
depends: CORE-002
state: closed/implemented

## story 11: Apply arithmetic operators and negation by type.
id: CORE-004
finding: ADVISORY: implemented, not verified — no governed acceptance command covers this story. Declare one in ACCEPTANCE.json to gate it.
evidence: evidence/block-9.md
summary: Apply arithmetic operators and negation by type.
type: service
kind: capability
phase: 1
block: 9
implements: FEATURE-Arithmetic.md
covers: CORE-004
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 13179
provides: jqi.ops.arithmetic, jqi.errors.describe
consumes: jqi.ops.objects
instructions: |
  Implement + - * / % per type as the manual states: null identity, array concatenation and difference, object merge and recursive merge, string repetition (null for a negative or NaN count, with a result-length limit) and string division as splitting.
  Division or remainder by zero raises. Remainder follows jq's integer conversion, including its NaN and infinity cases.
  For binary operators the right operand generator is the outer loop and the left is the inner one, as jq does: [10 * 20, 20 / .] and the cartesian cases must keep that order.
  Error messages embed a truncated dump of each operand, truncated on a UTF-8 byte budget as the corpus shows. Publish that helper for later stories.
acceptance: yes
depends: CORE-003
state: closed/implemented

## story 12: Compare values and apply boolean and alternative operators.
id: CORE-005
finding: provider error: provider error: Failed to authenticate: OAuth session expired and could not be refreshed
evidence: evidence/block-10.md
summary: Compare values and apply boolean and alternative operators.
type: service
kind: capability
phase: 1
block: 10
implements: FEATURE-ComparisonLogic.md
covers: CORE-005
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11204
provides: jqi.ops.compare
consumes: jqi.ops.arithmetic
instructions: |
  Use jq's total order: null, false, true, numbers, strings, arrays, objects (sorted key arrays first, then values by key). Comparison uses doubles.
  Implement ==, !=, <, >, <=, >=, and, or, not and //. // yields every truthy left output, and the right side only when there is none.
  This story also runs the large-number corpus cases that JSON-002 defines (the STORY_GUIDANCE JSON-002 regex), since they need arithmetic and comparison.
acceptance: yes
depends: CORE-004
state: closed/failed

## story 13: Interpolate expressions inside strings.
id: CORE-006
summary: Interpolate expressions inside strings.
type: service
kind: capability
phase: 1
block: 11
implements: FEATURE-Interpolation.md
covers: CORE-006
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10381
provides: jqi.ops.interpolate
consumes: jqi.ops.compare, jqi.encoder.dumps
instructions: |
  Each interpolation passes its outputs through the active format (text by default; strings unchanged, other values as JSON). Literal segments are never formatted.
  Multi-output interpolations produce the product in jq's concatenation order, where the later interpolation is the outer loop.
acceptance: yes
depends: CORE-005
state: pending

## story 14: Evaluate if, elif and else.
id: FLOW-001
summary: Evaluate if, elif and else.
type: service
kind: capability
phase: 1
block: 11
implements: FEATURE-Conditionals.md
covers: FLOW-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10425
provides: jq-conditionals
consumes: jqi.ops.compare
instructions: |
  Branch once for each condition output. A missing else is identity. Conditionals work in path mode.
  Slice only cases using constructs already built. Cases that also need error or try belong to the cross-construct story.
acceptance: yes
depends: CORE-005
state: pending

## story 15: Raise and catch errors with error, try, catch and ?.
id: FLOW-002
summary: Raise and catch errors with error, try, catch and ?.
type: service
kind: capability
phase: 1
block: 12
implements: FEATURE-ErrorHandling.md
covers: FLOW-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11446
provides: jq-try-catch
consumes: jq-conditionals, jqi.ops.interpolate
instructions: |
  Implement error/0 and error/1 natively. An error carries any jq value, and error(null) produces no output and no failure, as jq 1.8 does.
  try catches only errors raised by its body. An error raised downstream of a value the body yielded must pass through, so keep the body's generator boundary separate from the consumer. break and halt are never caught.
  try without catch and the ? operator yield empty. Values yielded before the error stay delivered.
acceptance: yes
depends: CORE-006, FLOW-001
state: pending

## story 16: Bind variables and destructure arrays and objects.
id: FUNC-002
summary: Bind variables and destructure arrays and objects.
type: service
kind: capability
phase: 1
block: 12
implements: FEATURE-Bindings.md
covers: FUNC-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11452
provides: jq-bindings
consumes: jqi.ops.interpolate
instructions: |
  Implement exp as pattern | body with lexical scope. The body receives the original input once per value of exp.
  Array and object patterns nest, support computed and string keys and the {$a: pattern} form, and bind null for missing elements. $ENV is supplied by BLTN-014.
  This story precedes reduce and foreach, which use these patterns.
acceptance: yes
depends: CORE-006
state: pending

## story 17: Define and call jq functions and load a jq-source prelude.
id: FUNC-001
summary: Define and call jq functions and load a jq-source prelude.
type: service
kind: capability
phase: 1
block: 13
implements: FEATURE-Functions.md
covers: FUNC-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11926
provides: jqi.prelude
consumes: jq-bindings, jq-try-catch, jq-conditionals, jqi.builtins.register
instructions: |
  Filter parameters are closures evaluated at each use against the current input. $name parameters bind each value, with the first parameter as the outer loop.
  Resolution is lexical by name and arity. A redefinition affects only later references, and a function can recurse.
  Provide a package-owned prelude file written in jq, derived from the semantics in sources/builtin.jq, that later stories extend. The package never reads sources/ at run time. Define map and select here.
  Compile the prelude only as needed, to keep process startup short.
acceptance: yes
depends: FUNC-002, FLOW-001, FLOW-002
state: pending

## story 18: Try destructuring alternatives with ?//.
id: FUNC-003
summary: Try destructuring alternatives with ?//.
type: service
kind: capability
phase: 1
block: 13
implements: FEATURE-DestructuringAlternatives.md
covers: FUNC-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10614
provides: jq-pattern-alternatives
consumes: jq-bindings, jq-try-catch
instructions: |
  All variables from every alternative are visible, and unmatched ones are null.
  An error while matching or while running the body moves to the next alternative. Outputs already yielded stay. An error in the last alternative propagates.
acceptance: yes
depends: FUNC-002, FLOW-002, FLOW-001
state: pending

## story 19: Reject invalid programs at compile time with exit status 3.
id: LANG-003
summary: Reject invalid programs at compile time with exit status 3.
type: service
kind: capability
phase: 1
block: 14
implements: FEATURE-StaticChecks.md
covers: LANG-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11551
provides: compile-rejection
consumes: jqi.prelude, jq -c
instructions: |
  Reject undefined functions, variables and break labels, constant non-string object keys (including constant folds), missing parentheses around a key expression, and invalid module metadata or paths. Resolve all references before any input is read, including in unreached branches.
  A syntactically valid import or include also exits 3 without touching the filesystem.
  Corpus slice: the STORY_GUIDANCE regex for this id, which selects the %%FAIL programs.
acceptance: yes
depends: FUNC-001
state: pending

## story 20: Fold streams with reduce and foreach.
id: FLOW-003
summary: Fold streams with reduce and foreach.
type: service
kind: capability
phase: 1
block: 14
implements: FEATURE-Folds.md
covers: FLOW-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11173
provides: jq-folds
consumes: jqi.prelude, jq-bindings
instructions: |
  Each init output starts an independent fold. In reduce, the state becomes the last update output, or null when update yields nothing.
  In foreach, every update output is extracted and becomes the state in turn.
  Iterate without recursion per element. Both forms support destructuring patterns and path mode.
acceptance: yes
depends: FUNC-001
state: pending

## story 21: Generate sequences with range, while, until, repeat and recurse.
id: FLOW-005
summary: Generate sequences with range, while, until, repeat and recurse.
type: service
kind: capability
phase: 1
block: 14
implements: FEATURE-Sequences.md
covers: FLOW-005
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11392
provides: jq-sequences
consumes: jqi.prelude
instructions: |
  Implement the builtin.jq semantics, including cartesian products over range arguments.
  Single-output tail recursion in range, while, until, repeat and recurse must run in constant Python stack depth.
acceptance: yes
depends: FUNC-001
state: pending

## story 22: Inspect value types, lengths, keys and containment.
id: BLTN-001
summary: Inspect value types, lengths, keys and containment.
type: service
kind: capability
phase: 1
block: 14
implements: FEATURE-Inspection.md
covers: BLTN-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11494
provides: jq-inspection-builtins
consumes: jqi.prelude, jqi.errors.describe
instructions: |
  Implement type, length, utf8bytelength, keys, keys_unsorted, has, in, contains, inside and the type selector builtins.
  length is the absolute value for numbers, codepoints for strings, 0 for null and an error for booleans.
  contains is recursive per the manual, handles embedded NUL, and raises Containment check too deep beyond depth 10000.
acceptance: yes
depends: FUNC-001
state: pending

## story 23: Sort, group, deduplicate, take extremes and binary-search arrays.
id: BLTN-003
summary: Sort, group, deduplicate, take extremes and binary-search arrays.
type: service
kind: capability
phase: 1
block: 15
implements: FEATURE-Ordering.md
covers: BLTN-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11083
provides: jq-ordering-builtins
consumes: jq-inspection-builtins, jqi.ops.compare
instructions: |
  Implement sort, sort_by, group_by, unique, unique_by, min, max, min_by, max_by and bsearch over jq's total order.
  _by keys are the array of all outputs of f, and sorting is stable. min_by returns the first of equals and max_by the last.
  bsearch returns -1 minus the insertion point when the value is absent.
acceptance: yes
depends: BLTN-001
state: pending

## story 24: Locate subsequences with indices, index and rindex.
id: BLTN-005
summary: Locate subsequences with indices, index and rindex.
type: service
kind: capability
phase: 1
block: 15
implements: FEATURE-Search.md
covers: BLTN-005
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10463
provides: jq-search-builtins
consumes: jq-inspection-builtins, jqi.ops.access
instructions: Offsets are codepoint offsets and overlapping matches count. An empty needle yields no matches. Implement _strindices with its error messages.
acceptance: yes
depends: BLTN-001
state: pending

## story 25: Exit generators early with label and break, limit, first, nth, any and all.
id: FLOW-004
summary: Exit generators early with label and break, limit, first, nth, any and all.
type: service
kind: capability
phase: 1
block: 15
implements: FEATURE-EarlyExit.md
covers: FLOW-004
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10949
provides: jq-early-exit
consumes: jq-folds, jq-sequences, jq-inspection-builtins
instructions: |
  Each label entry gets a unique identity, and break unwinds only to it.
  Implement limit, skip, first, last, nth, isempty, any and all per sources/builtin.jq. A generator is never advanced beyond the value needed, so a later error is not reached.
  Negative counts raise the stated errors.
acceptance: yes
depends: FLOW-003, FLOW-005, BLTN-001
state: pending

## story 26: Convert between strings, numbers, booleans and JSON text.
id: BLTN-006
summary: Convert between strings, numbers, booleans and JSON text.
type: service
kind: capability
phase: 1
block: 15
implements: FEATURE-Conversions.md
covers: BLTN-006
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11351
provides: jq-conversion-builtins
consumes: jq-inspection-builtins, jqi.decoder.read_values, jqi.encoder.dumps
instructions: |
  Implement tostring, tonumber, toboolean, tojson and fromjson, with the corpus error messages.
  tonumber rejects surrounding whitespace and embedded NUL, and follows the corpus for forms such as .89 and +5.43. fromjson reuses the input decoder and its depth limit.
acceptance: yes
depends: BLTN-001
state: pending

## story 27: Evaluate path expressions and the path builtins.
id: PATH-001
summary: Evaluate path expressions and the path builtins.
type: service
kind: capability
phase: 1
block: 15
implements: FEATURE-Paths.md
covers: PATH-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12380
provides: jq-paths
consumes: jqi.ops.access, jq-inspection-builtins, jq-folds
instructions: |
  Implement path, paths, getpath, setpath, delpaths, del and pick in the evaluator's path mode, through pipes, comma, conditionals, bindings, functions and try.
  A path expression that accesses or returns a computed value raises jq's Invalid path expression messages.
  delpaths removes all paths against the original value, sorted and grouped, so that earlier deletions do not shift later indexes. Slice path components are objects with start and end.
  Paths longer than 10000 raise Path too deep.
acceptance: yes
depends: BLTN-001, FLOW-003
state: pending

## story 28: Apply plain and update assignment operators.
id: PATH-002
summary: Apply plain and update assignment operators.
type: service
kind: capability
phase: 1
block: 16
implements: FEATURE-Assignment.md
covers: PATH-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12130
provides: jq-assignment
consumes: jq-paths
instructions: |
  a = b evaluates b against the original input and, for each value, sets every path of a.
  a |= f follows _modify in builtin.jq: visit paths in order, take only the first output of f at each, and delete the paths that yield nothing together after all updates. It does not use label internals from a later story.
  op= and //= evaluate the right side against the original input, then update.
  Include slice assignment, null autovivification and the index errors in the corpus.
acceptance: yes
depends: PATH-001
state: pending

## story 29: Apply the SQL-style operators INDEX, JOIN and IN.
id: BLTN-013
summary: Apply the SQL-style operators INDEX, JOIN and IN.
type: service
kind: capability
phase: 1
block: 16
implements: FEATURE-SqlOperators.md
covers: BLTN-013
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10485
provides: jq-sql-operators
consumes: jq-early-exit, jq-conversion-builtins
instructions: Add every arity of INDEX, JOIN and IN to the prelude as builtin.jq defines them.
acceptance: yes
depends: FLOW-004, BLTN-006
state: pending

## story 30: Convert values to and from their streamed form.
id: BLTN-012
summary: Convert values to and from their streamed form.
type: service
kind: capability
phase: 1
block: 16
implements: FEATURE-Streaming.md
covers: BLTN-012
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10684
provides: jq-streaming
consumes: jq-paths, jq-folds
instructions: Implement tostream, fromstream and truncate_stream with the builtin.jq definitions. Verify with the manual's examples through ./jq -c.
acceptance: yes
depends: PATH-001, FLOW-003
state: pending

## story 31: Split, join, trim, affix, case and codepoint string builtins.
id: BLTN-004
summary: Split, join, trim, affix, case and codepoint string builtins.
type: service
kind: capability
phase: 1
block: 16
implements: FEATURE-Strings.md
covers: BLTN-004
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10929
provides: jq-string-builtins
consumes: jq-conversion-builtins, jq-folds
instructions: |
  Implement split/1, join, trim, ltrim, rtrim, startswith, endswith, ltrimstr, rtrimstr, trimstr, ascii_downcase, ascii_upcase, explode and implode.
  Trim uses the Unicode whitespace set in the corpus. implode replaces invalid codepoints with U+FFFD. Non-string inputs raise the corpus messages.
acceptance: yes
depends: BLTN-006, FLOW-003
state: pending

## story 32: Compute math functions and special-number predicates.
id: BLTN-007
summary: Compute math functions and special-number predicates.
type: service
kind: capability
phase: 1
block: 16
implements: FEATURE-Math.md
covers: BLTN-007
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11413
provides: jq-math-builtins
consumes: jq-conversion-builtins, jq-sequences
instructions: |
  Implement the manual's one-, two- and three-argument math functions with the math module, plus abs, nan, infinite, isnan, isinfinite, isfinite, isnormal, numbers, normals and finites.
  A function the standard library cannot supply raises a runtime error. Domain errors yield NaN or infinity as C does, never a Python exception.
acceptance: yes
depends: BLTN-006, FLOW-005
state: pending

## story 33: Apply format strings and escaping.
id: BLTN-008
summary: Apply format strings and escaping.
type: service
kind: capability
phase: 1
block: 16
implements: FEATURE-Formats.md
covers: BLTN-008
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11573
provides: jq-formats
consumes: jq-conversion-builtins, jqi.ops.interpolate
instructions: Implement @text, @json, @html, @uri, @urid, @csv, @tsv, @sh, @base64 and @base64d, both as filters and as interpolation prefixes, with errors for unsupported input types.
acceptance: yes
depends: BLTN-006
state: pending

## story 34: Match regular expressions with test, match, capture and scan.
id: BLTN-009
summary: Match regular expressions with test, match, capture and scan.
type: service
kind: capability
phase: 1
block: 16
implements: FEATURE-RegexMatch.md
covers: BLTN-009
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11920
provides: jq-regex-match
consumes: jq-conversion-builtins, jqi.prelude, jq-try-catch
instructions: |
  Translate the Oniguruma Perl-NG syntax the manual uses to the re module, including (?<name>...) groups.
  Implement flags g, i, m, n, p, s and x as the manual defines them. The l flag, unsupported flags and invalid patterns raise catchable runtime errors.
  Match objects use codepoint offsets, with offset -1 and null string for unmatched groups. Verify with the manual's examples through ./jq -c.
acceptance: yes
depends: BLTN-006
state: pending

## story 35: Expose input, diagnostics, halting, environment and introspection builtins.
id: BLTN-014
summary: Expose input, diagnostics, halting, environment and introspection builtins.
type: service
kind: capability
phase: 1
block: 16
implements: FEATURE-Introspection.md
covers: BLTN-014
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12246
provides: jq-introspection
consumes: jq-early-exit, jq-conversion-builtins, jq -c
instructions: |
  input and inputs share the entry point's reader, and input past the end raises break.
  debug and stderr write only to stderr. halt and halt_error stop all output with exit 0 or the given code (default 5).
  Implement env, $ENV, $__loc__, builtins (name/arity, excluding names starting with _), have_decnum and have_literal_numbers (both false), input_line_number, input_filename (null for stdin) and modulemeta (runtime error).
acceptance: yes
depends: FLOW-004, BLTN-006
state: pending

## story 36: Transform arrays and objects.
id: BLTN-002
summary: Transform arrays and objects.
type: service
kind: capability
phase: 1
block: 17
implements: FEATURE-Collections.md
covers: BLTN-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10921
provides: jq-collection-builtins
consumes: jq-assignment, jq-sequences, jq-folds
instructions: Implement add, map_values, to_entries, from_entries, with_entries, walk, flatten, transpose, reverse and combinations with the builtin.jq semantics.
acceptance: yes
depends: PATH-002, FLOW-005, FLOW-003
state: pending

## story 37: Split and substitute by regular expression.
id: BLTN-010
summary: Split and substitute by regular expression.
type: service
kind: capability
phase: 1
block: 17
implements: FEATURE-RegexRewrite.md
covers: BLTN-010
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10725
provides: jq-regex-rewrite
consumes: jq-regex-match, jq-folds, jq-string-builtins
instructions: Implement split/2, splits, sub and gsub following the reduction algorithms in builtin.jq, including replacement streams that receive the named captures as input. Verify with the manual's examples through ./jq -c.
acceptance: yes
depends: BLTN-009, FLOW-003, BLTN-004
state: pending

## story 38: Parse, format and convert dates and times.
id: BLTN-011
summary: Parse, format and convert dates and times.
type: service
kind: capability
phase: 1
block: 17
implements: FEATURE-Dates.md
covers: BLTN-011
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11376
provides: jq-date-builtins
consumes: jq-early-exit, jq-sequences, jq-formats
instructions: |
  Implement now, gmtime, localtime, mktime, strptime, strftime, strflocaltime and the fromdate and todate family.
  Broken-down time is [year, month from 0, day, hour, minute, second, weekday, yearday]. gmtime keeps fractional seconds. UTC applies except for the local-time builtins.
  Invalid inputs raise the corpus messages. The long corpus loop must finish well within the harness timeout.
acceptance: yes
depends: FLOW-004, FLOW-005, BLTN-008
state: pending

## story 39: Enforce nesting-depth limits without crashing.
id: ROBUST-001
summary: Enforce nesting-depth limits without crashing.
type: service
kind: capability
phase: 1
block: 18
implements: FEATURE-DepthLimits.md
covers: ROBUST-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10863
provides: jq-depth-limits
consumes: jq-assignment, jq-collection-builtins, jq-ordering-builtins, jq-conversion-builtins
instructions: |
  At depth 10000, parsing, printing, flatten, paths, containment, merge, equality and ordering succeed. Beyond the corpus boundaries they raise the specified catchable errors: Path too deep, Containment check too deep, Object merge too deep, Equality check too deep and Comparison too deep.
  Use explicit stacks or bounded depth counters. RecursionError never surfaces.
  Corpus slice: the STORY_GUIDANCE regex for this id.
acceptance: yes
depends: PATH-002, BLTN-002, BLTN-003, BLTN-006
state: pending

## story 40: Run the corpus cases that combine constructs from several stories.
id: cross-construct-conformance
summary: Run the corpus cases that combine constructs from several stories.
type: feature
kind: integration
phase: 1
block: 19
implements: FEATURE-CrossConstructConformance.md
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 13782
provides: cross-construct-conformance
consumes: jq-introspection, jq-sql-operators, jq-math-builtins, jq-depth-limits
instructions: |
  Assemble the constructs and fix seams for cases no single story can select: have_decnum number cases, try with $__loc__ and conditionals, keyword keys and variables, NaN indexes, walk with IN, abs with unique, and any corpus case no earlier slice selects.
  Compare the corpus programs with the earlier selectors and list each uncovered program in a scoped selector. Use several small selectors, never an unfiltered run.
acceptance: yes
depends: BLTN-014, BLTN-013, BLTN-007, BLTN-002, BLTN-003, BLTN-004, BLTN-005, BLTN-008, BLTN-011, PATH-002, FUNC-003, ROBUST-001
state: pending

## story 41: Document the command-line interface.
id: DLVR-001
summary: Document the command-line interface.
type: service
kind: capability
phase: 1
block: 20
implements: FEATURE-Documentation.md
covers: DLVR-001
context: ARCHITECTURE_compact.md
stack: common.md
stack_mode: consumer
size: 13002
provides: README.md
consumes: cross-construct-conformance, compile-rejection, jq-regex-rewrite, jq-streaming
instructions: |
  Write a concise README.md covering ./jq -c '<program>' with JSON on stdin, one compact value per output line, exit codes 0, 3, 5 and 2 for usage, that -c is the only option, that module loading is unsupported, the regex differences and sh sources/full_test.sh.
  Acceptance reads README.md back and checks these contract tokens, and runs the documented invocation.
acceptance: yes
depends: cross-construct-conformance, LANG-003, BLTN-010, BLTN-012
state: pending

## story 42: Verify complete conformance with the supplied scoring script.
id:           DLVR-002
summary:      Verify complete conformance with the supplied scoring script.
type:         feature
kind:         test harness
phase:        1
block:        21
implements:   VERIFICATION.md
covers:       DLVR-002
accepts:      st-001
instructions: |
  This is the terminal story and the only one that runs the whole corpus.
  Its single criterion declares Suite: full, runs sh sources/full_test.sh, prints the captured stdout and stderr, and asserts only returncode == 0.
  Repair failures in the product, never in any file under sources/.
stack:        common.md, python.md
stack_mode:   consumer
size:         9277
consumes:     README.md, conformance-harness, jq -c
depends:      DLVR-001
acceptance:   yes
state:        pending
