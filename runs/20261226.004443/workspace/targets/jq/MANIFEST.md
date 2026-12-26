# MANIFEST: jq
updated: 2026-12-26T01:34:46+00:00
state: approved
blocks:      26

applied_specs: |
  ARCHITECTURE.md sha256=0fb62f29a92b19107aae5978eb29a77a22b3573082e242c13c8d459f8c213d76 commit=28415d413c29d70e9ca151471de692fca728361b applied_by=block-1 applied_at=2026-12-26T01:35:47+00:00 build_sha256=a9af43c6fd927f4318f2700e5bd102e7376cd759291a9af57b1602b76ecd1d78

## story 1: Stand up the project tree, the root jq launcher, shared value and error types, and the project test runner.
id:           foundation
finding: ADVISORY: implemented, not verified — no governed acceptance command covers this story. Declare one in ACCEPTANCE.json to gate it.
evidence: evidence/block-1.md
summary:      Stand up the project tree, the root jq launcher, shared value and error types, and the project test runner.
type:         foundational
kind:         capability
phase:        1
block:        1
implements:   ARCHITECTURE.md
instructions: |
  Create the package jqlib beside an executable root file named jq (the package must not be named jq), pyproject.toml with no runtime dependencies, a committed uv.lock, and a tests tree run by pytest -q.

  The root jq launcher selects .venv/bin/python when present and otherwise python3, resolves its own directory, and delegates to jqlib.cli.main. It calls the startup environment check with an empty import list.

  jqlib.errors defines JqCompileError (exit 3) and JqRuntimeError (carries an arbitrary jq value, exit 5), plus the break and halt control signals.

  jqlib.values defines the value model: None, bool, str, list, insertion-ordered dict, and numbers as doubles. A parsed literal keeps its source text for stdout until an operation produces a new number.

  ARCHITECTURE.md fixes the stages (parse arguments, tokenize, parse, static checks, decode stdin, evaluate as generator, encode) and the module ownership. Nothing under jqlib reads sources/ at run time.

  Acceptance checks the error types and value model in process. It asserts no interpreter behavior.
stack:        python.md, common.md
stack_mode:   builder
size:         12800
provides:     jqlib.errors, jqlib.values
acceptance:   yes
state: closed/implemented

## story 2: Prove the staged conformance assets are present, parseable, and mutually consistent.
id: conformance-staging
finding: Refit governing set incomplete: every required criterion and governed gate must pass: excluded check: PREBUILD_PASSES empty-tree
evidence: evidence/block-2.md
summary: Prove the staged conformance assets are present, parseable, and mutually consistent.
type: foundational
kind: test harness
phase: 1
block: 2
implements: FEATURE-ConformanceStaging.md
context: ARCHITECTURE_compact.md
stack: python.md, common.md
stack_mode: consumer
size: 11872
provides: conformance-harness
instructions: |
  The files under sources/ are staged read-only. Do not edit, copy over, or regenerate them.
  
  The single criterion is the in-process one given in COMPASS.md under "The staging story": insert sources into sys.path, import run_conformance, parse the corpus and exclusions, and assert 550 cases and 13 excluded. Do not launch the harness. Declare no Probe lines.
acceptance: yes
depends: foundation
state: closed/failed

## story 3: Decode JSON text streams into jq values.
id: json-input
summary: Decode JSON text streams into jq values.
type: service
kind: capability
phase: 1
block: 3
implements: FEATURE-JsonInput.md
covers: CLI-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12452
provides: jqlib.jsonin.parse_stream
consumes: jqlib.values, jqlib.errors
instructions: |
  Write an own incremental JSON parser in jqlib.jsonin. parse_stream(text) lazily yields each whitespace-separated top-level value, so input and inputs can share the stream. It tracks line numbers.
  
  Accept a leading byte order mark and the NaN, -NaN, and Infinity forms. Retain number literal text.
  
  Errors raise JqRuntimeError with jq's messages as the corpus shows them, for example "Invalid numeric literal at EOF at line L, column C (while parsing '...')" and "Invalid string literal; expected \", but got ' at line L, column C (while parsing '...')". NaN followed by digits is invalid.
  
  Nesting up to 10000 parses. Deeper input raises "Exceeds depth limit for parsing". The parser must not depend on Python recursion depth.
  
  Test the module API directly.
acceptance: yes
depends: foundation
state: pending

## story 4: Encode jq values as compact JSON.
id: json-output
summary: Encode jq values as compact JSON.
type: service
kind: capability
phase: 1
block: 3
implements: FEATURE-JsonOutput.md
covers: CLI-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11582
provides: jqlib.jsonout.dumps
consumes: jqlib.values
instructions: |
  dumps(value, literal=True) returns one compact line.
  
  With literal=True (stdout), an unchanged number literal is written so that it decodes to the same value as the source literal. With literal=False (tostring, tojson, error dumps), numbers render in IEEE754 double form: integral doubles without a fraction, NaN as null, and infinities clamped to the largest finite double.
  
  Containers nested past depth 10000 (outermost is depth 0) emit the marker <skipped: too deep>. Encoding is iterative.
  
  Test the module API directly.
acceptance: yes
depends: foundation
state: pending

## story 5: Tokenize jq programs including comments, escapes, and string interpolation.
id: lexer
summary: Tokenize jq programs including comments, escapes, and string interpolation.
type: service
kind: capability
phase: 1
block: 3
implements: FEATURE-Lexer.md
covers: LANG-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11956
provides: jqlib.lexer.tokenize
consumes: jqlib.errors
instructions: |
  Follow sources/lexer.l.
  
  Keep a state stack for (), [], {}, strings, and interpolation inside strings, so nested strings in \( ) tokenize correctly. A mismatched closer is an invalid character.
  
  A comment ends at a newline unless preceded by an odd number of backslashes, in which case the next line is also comment.
  
  Tokens include FIELD, BINDING with :: namespaces, FORMAT, LITERAL (keeping the literal text), and all multi-character operators including ?// and //=. String escapes follow JSON rules, and an invalid escape raises JqCompileError.
  
  Test the token stream through the module API.
acceptance: yes
depends: foundation
state: pending

## story 6: Parse operators, terms, suffixes, and construction syntax into an AST.
id: expression-parser
summary: Parse operators, terms, suffixes, and construction syntax into an AST.
type: service
kind: capability
phase: 1
block: 4
implements: FEATURE-ExpressionParser.md
covers: LANG-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12456
provides: jqlib.parser.parse
consumes: jqlib.lexer.tokenize
instructions: |
  Follow sources/parser.y precedence, from lowest to highest:
  - pipe (right associative)
  - comma
  - // (right associative)
  - assignment operators (non-associative)
  - or
  - and
  - comparisons (non-associative)
  - + and -
  - * / %
  
  Cover every Term form: field, index, slice, iterator, ? suffixes, .. , unary minus, literals, strings with interpolation and format prefixes, arrays, objects (all DictPair forms, keyword keys, $var, $__loc__), and calls with ; separated arguments.
  
  Syntax errors raise JqCompileError. Test the AST or rejection through the module API.
acceptance: yes
depends: lexer
state: pending

## story 7: Parse definitions, bindings, patterns, and control forms.
id: syntax-parser
summary: Parse definitions, bindings, patterns, and control forms.
type: service
kind: capability
phase: 1
block: 5
implements: FEATURE-SyntaxParser.md
covers: LANG-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11758
provides: jqlib.parser.binding_forms
consumes: jqlib.parser.parse
instructions: |
  Extend jqlib.parser.parse with these forms from sources/parser.y: def with filter and $ parameters, Expr as Patterns | Query, array and object patterns, ?// pattern alternatives, label and break, reduce, foreach (two and three parts), if/elif/else/end, and try/catch.
  
  A binding, label, or def body extends as far to the right as possible.
  
  Empty patterns are syntax errors. Test through the module API.
acceptance: yes
depends: expression-parser
state: pending

## story 8: Evaluate identity, literals, pipe, comma, and empty as backtracking generators.
id: generator-core
summary: Evaluate identity, literals, pipe, comma, and empty as backtracking generators.
type: service
kind: capability
phase: 1
block: 6
implements: FEATURE-GeneratorCore.md
covers: CORE-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11584
provides: jqlib.interp.run
consumes: jqlib.parser.parse, jqlib.parser.binding_forms, jqlib.values, jqlib.errors
instructions: |
  Compile the AST into closures that take an input value and lexical environment and return a Python generator. run(program_text, value) lazily yields outputs.
  
  Pipe runs the right side once per left output. Comma concatenates the two streams in order. empty yields nothing. A raised error must leave earlier outputs already delivered. Closing a generator must stop further evaluation.
  
  Run evaluation on a thread with an enlarged stack and a raised recursion limit, so the depths the corpus exercises do not overflow.
  
  Builtins are registered by name and arity in one registry that later stories extend.
  
  Include identity, literals, empty array and object, and numeric negation of a literal. Test in process.
acceptance: yes
depends: syntax-parser
state: pending

## story 9: Run a filter from the command line over stdin JSON.
id: cli-entry
summary: Run a filter from the command line over stdin JSON.
type: service
kind: integration
phase: 1
block: 7
implements: FEATURE-CliEntry.md
covers: CLI-001
context: ARCHITECTURE_compact.md
stack: python.md, common.md
stack_mode: consumer
size: 12932
provides: jq -c
consumes: jqlib.interp.run, jqlib.jsonin.parse_stream, jqlib.jsonout.dumps, conformance-harness
instructions: |
  ./jq -c PROGRAM compiles once, then runs the program for each stdin value from the shared input stream. It writes one compact line per output, flushing as values are produced, and exits 0. A missing program writes usage to stderr and exits 2.
  
  Check the launcher with an unrelated python on PATH when .venv exists.
  
  Slice: ^(true|false|null|1|\.)$|^1,(1|\.)$
  
  Harness criteria use the COMPASS.md behavioral form with --select and --json, a non-zero case count, and Suite: scoped. Declare no Probe or Probe Count lines. This applies to every story.
acceptance: yes
depends: generator-core, json-input, json-output, conformance-staging
state: pending

## story 10: Construct arrays and objects with generator keys and values.
id: construction
summary: Construct arrays and objects with generator keys and values.
type: service
kind: capability
phase: 1
block: 8
implements: FEATURE-Construction.md
covers: CORE-005
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11283
consumes: jq -c, conformance-harness
instructions: |
  [f] collects all outputs of f. Object construction takes the cartesian product over key and value streams, with the earlier pair varying slowest. A non-string key raises a run-time error. Keys keep insertion order, and a later duplicate overwrites.
  
  The shorthand forms that read fields are completed by the indexing story, so assert literal keys and values here.
  
  Slice: ^(\[\]|\{\}|\[\.\]|\[\[2\]\]|\[\{\}\]|\{a: 1\})$
acceptance: yes
depends: cli-entry
state: pending

## story 11: Index, slice, iterate, and recursively descend.
id: indexing
summary: Index, slice, iterate, and recursively descend.
type: service
kind: capability
phase: 1
block: 9
implements: FEATURE-Indexing.md
covers: CORE-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12190
consumes: jq -c, conformance-harness
instructions: |
  Implement field and index access, negative indices, slices of arrays and strings, .[] , ? forms, and .. .
  
  Indexing null yields null. Fractional and NaN indices and slice bounds follow the corpus (start rounds down, end rounds up). Slices count codepoints.
  
  Errors use jq's messages, such as "Cannot index number with string (\"a\")" and "Cannot iterate over number (123)".
  
  Slice: ^\.(foo|foo_bar|foo \| \.bar|foo\.bar|\["foo"\]\.bar|"foo"\."bar"|\[\])$|^\[\.\.\]$|^\[\.\[\]\]$
acceptance: yes
depends: construction
state: pending

## story 12: Distinguish success, compile failure, and run-time failure.
id: exit-codes
summary: Distinguish success, compile failure, and run-time failure.
type: service
kind: capability
phase: 1
block: 10
implements: FEATURE-ExitCodes.md
covers: CLI-004
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11140
consumes: jq -c, jqlib.errors, conformance-harness
instructions: |
  Exit 3 on any compile failure and 5 on an uncaught run-time error or invalid stdin JSON. Write diagnostics to stderr.
  
  Outputs produced before a raise are already on stdout. No path ends in a Python traceback: recursion, memory, and internal failures at run time exit 5.
  
  A direct criterion can raise after a value with program 1, .a and input 1.
  
  Slice: ^(\{|\}|%::wat|\. as \[\] \| null|\. as \{\} \| null)$|^"u\\vw"$
acceptance: yes
depends: indexing
state: pending

## story 13: Reject undefined names, unseen labels, and invalid constant keys at compile time.
id: static-checks
summary: Reject undefined names, unseen labels, and invalid constant keys at compile time.
type: service
kind: capability
phase: 1
block: 11
implements: FEATURE-StaticChecks.md
covers: LANG-004
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11226
consumes: jq -c, conformance-harness
instructions: |
  Before reading input, resolve every variable, label, and function name/arity against lexical scope and the builtin registry. $ENV, $__loc__, and other predefined bindings are allowed.
  
  Reject a constant non-string object key in construction and patterns, including constant-folded expressions. All failures raise JqCompileError.
  
  Slice: ^\. as \$foo \| |^\{\(0\):1\}$|^\{1\+2:3\}$|^\{non_const|^\. as \{\(true\)
acceptance: yes
depends: exit-codes
state: pending

## story 14: Parse module directives far enough to accept or reject them without filesystem access.
id: module-syntax
summary: Parse module directives far enough to accept or reject them without filesystem access.
type: service
kind: capability
phase: 1
block: 12
implements: FEATURE-ModuleSyntax.md
covers: LANG-005
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10954
consumes: jq -c, conformance-harness
instructions: |
  Parse module, import, and include as in sources/parser.y. Metadata must be a constant object, and an import path must be a constant string.
  
  A valid module directive is accepted. A valid import or include raises JqCompileError without opening any file. modulemeta is registered and raises a run-time error.
  
  Slice: ^(module|include) |^%::wat$
acceptance: yes
depends: static-checks
state: pending

## story 15: Raise and catch errors with error, try/catch, and ?.
id: error-handling
summary: Raise and catch errors with error, try/catch, and ?.
type: service
kind: capability
phase: 2
block: 13
implements: FEATURE-ErrorHandling.md
covers: CTRL-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11587
consumes: jq -c, conformance-harness
instructions: |
  Implement error/0, error/1, try/catch, try without catch, and EXP? . The catch handler receives the error value, which may be any jq value.
  
  try delivers outputs produced before the raise, then runs the handler, and stops the body. It must not catch errors raised downstream of the try. Break and halt signals pass through. error(null) behaves as jq does (the output is empty).
  
  Slice: ^1, try error\(2\), 3$|^\.\[\] \| try error catch \.$|^"foo" \| try
acceptance: yes
depends: exit-codes
state: pending

## story 16: Implement + - * / % across jq types.
id: arithmetic
summary: Implement + - * / % across jq types.
type: service
kind: capability
phase: 2
block: 14
implements: FEATURE-Arithmetic.md
covers: CORE-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12589
consumes: jq -c, conformance-harness
instructions: |
  Follow the per-type rules in the manual. For two generator operands the right operand is the outer loop, as sources/parser.y binary operators evaluate. Unary negation is included.
  
  Handle string repeat (with "Repeat string result too long"), string split by /, array difference, and object merge (shallow + and recursive *).
  
  Modulo truncates to integers and follows the corpus for NaN and infinity. Division and modulo by zero raise jq's messages.
  
  Error messages dump values truncated as the corpus shows, on UTF-8 byte boundaries.
  
  Recursive merge deeper than 10000 raises "Object merge too deep".
  
  Slice: ^(1\+1|2-1|2-\(-1\)|1 \+ 2 \* 2 \+ 10 / 2|25 % 7|49732 % 472)$|^try \(1[/%](\.|0)\) catch \.$|^try \(0/0\)
acceptance: yes
depends: error-handling
state: pending

## story 17: Implement equality, total ordering, boolean operators, not, and alternative.
id: comparisons
summary: Implement equality, total ordering, boolean operators, not, and alternative.
type: service
kind: capability
phase: 2
block: 15
implements: FEATURE-Comparisons.md
covers: CORE-004
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11669
consumes: jq -c, conformance-harness
instructions: |
  Order values as null, false, true, numbers, strings, arrays, objects. Objects compare by sorted key array, then by values in key order. Booleans never equal numbers.
  
  Expose one shared compare function for later sorting.
  
  and and or short-circuit for each left output. a // b yields the truthy outputs of a, otherwise all outputs of b.
  
  Nesting past the limit raises "Equality check too deep" or "Comparison too deep".
  
  Slice: ^\[ ?10 (>|>=|==) |^\["hello" == |^\[\.\[\] \| not\]$|^\.\[\] \| \[\.\[0\] and
acceptance: yes
depends: arithmetic
state: pending

## story 18: Expand string interpolation once per produced value.
id: interpolation
summary: Expand string interpolation once per produced value.
type: service
kind: capability
phase: 2
block: 15
implements: FEATURE-Interpolation.md
covers: CORE-006
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10678
consumes: jq -c, conformance-harness
instructions: |
  Strings pass through unchanged and other values are JSON encoded in double form. Multiple interpolations form a cartesian product with the order of jq's left-folded + .
  
  A format prefix applies its escaping to interpolated parts only. Only @text is needed here.
  
  Slice: ^"inter
acceptance: yes
depends: arithmetic
state: pending

## story 19: Evaluate if, elif, and else.
id: conditionals
summary: Evaluate if, elif, and else.
type: service
kind: capability
phase: 2
block: 16
implements: FEATURE-Conditionals.md
covers: CTRL-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10926
consumes: jq -c, conformance-harness
instructions: |
  Evaluate the chosen branch once per condition output. false and null are the only false values. A missing else is identity.
  
  Slice: ^\[if |^\[-if |^if true|^\{x: if |^\[\.\[\] \| if
acceptance: yes
depends: comparisons
state: pending

## story 20: Bind variables and destructure arrays and objects.
id: variables
summary: Bind variables and destructure arrays and objects.
type: service
kind: capability
phase: 2
block: 16
implements: FEATURE-Variables.md
covers: FUNC-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11507
consumes: jq -c, conformance-harness
instructions: |
  E as P | body runs body once per output of E against the original input. Array, object, $name, $name:pattern, string-key, and computed-key patterns are supported. Missing elements bind null. Indexing errors match jq.
  
  Slice: ^(1 as \$x|42 as \$x|1 \+ 2 as \$x|"x" as \$x|123 as \$label)
acceptance: yes
depends: comparisons
state: pending

## story 21: Define and call user functions with closures, and load jq-defined builtins.
id: functions
summary: Define and call user functions with closures, and load jq-defined builtins.
type: service
kind: capability
phase: 2
block: 17
implements: FEATURE-Functions.md
covers: FUNC-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11948
provides: jqlib.prelude
consumes: jq -c, conformance-harness
instructions: |
  Filter parameters are closures evaluated in the caller's scope. A $ parameter binds each output of its argument. Name and arity select the function. Scoping is lexical, recursion is allowed, and a redefinition affects only later references.
  
  Establish jqlib.prelude: jq source held inside the package, following sources/builtin.jq, compiled lazily when referenced. Seed it with map and select. Later stories add to it or register native builtins.
  
  Slice: ^def (f: \(1000,2000\)|a: 0|f\(a;b;c;d;e;f)
acceptance: yes
depends: conditionals
state: pending

## story 22: Try destructuring alternatives with ?//.
id: pattern-alternation
summary: Try destructuring alternatives with ?//.
type: service
kind: capability
phase: 2
block: 17
implements: FEATURE-PatternAlternation.md
covers: FUNC-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10963
consumes: jq -c, conformance-harness
instructions: |
  Try patterns left to right. If matching or the body evaluated downstream raises, move to the next pattern, keeping outputs already produced. Errors from the last pattern propagate.
  
  All variables named in any alternative exist in the body, null when unmatched.
  
  Slice: \?//
acceptance: yes
depends: variables, error-handling
state: pending

## story 23: Provide env, $ENV, $__loc__, builtins, and build-configuration builtins.
id: introspection
summary: Provide env, $ENV, $__loc__, builtins, and build-configuration builtins.
type: service
kind: capability
phase: 2
block: 18
implements: FEATURE-Introspection.md
covers: IO-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11483
consumes: jq -c, conformance-harness
instructions: |
  have_decnum returns false. Also provide have_literal_numbers (true) and $JQ_BUILD_CONFIGURATION.
  
  $__loc__ yields file <top-level> and the source line. builtins lists name/arity from the registry and prelude, omitting names starting with underscore, so it stays correct as later stories add builtins.
  
  Slice: __loc__
acceptance: yes
depends: functions, interpolation, variables
state: pending

## story 24: Provide type, length, utf8bytelength, and type selector filters.
id: type-builtins
summary: Provide type, length, utf8bytelength, and type selector filters.
type: service
kind: capability
phase: 2
block: 18
implements: FEATURE-TypeBuiltins.md
covers: DATA-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10811
consumes: jq -c, jqlib.prelude, conformance-harness
instructions: |
  length counts codepoints, elements, or keys, returns the absolute value of numbers and 0 for null, and raises for booleans.
  
  Add the selectors from sources/builtin.jq. finites and normals are completed by the special numbers story.
  
  Slice: ^\[\.\[\] \| length\]$|utf8bytelength|^\[\.\[\]\|(arrays|objects|iterables|scalars|values|booleans|nulls)\]$
acceptance: yes
depends: functions
state: pending

## story 25: Provide prefix, suffix, and whitespace trimming.
id: trimming
summary: Provide prefix, suffix, and whitespace trimming.
type: service
kind: capability
phase: 2
block: 18
implements: FEATURE-Trimming.md
covers: STR-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11041
consumes: jq -c, conformance-harness
instructions: |
  Provide startswith, endswith, ltrimstr, rtrimstr, trimstr, trim, ltrim, and rtrim.
  
  Non-string arguments raise the corpus messages. trim uses the Unicode White_Space set and not Python's default strip set.
  
  Slice: trimstr|^map\(trim\)|^trim, |^try trim
acceptance: yes
depends: functions, variables, error-handling
state: pending

## story 26: Provide now, gmtime, localtime, and mktime.
id: date-conversion
summary: Provide now, gmtime, localtime, and mktime.
type: service
kind: capability
phase: 2
block: 18
implements: FEATURE-DateConversion.md
covers: DATE-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11340
provides: jqlib.dates.broken_down
consumes: jq -c, conformance-harness
instructions: |
  Broken-down time is [year, month0, day, hour, minute, second, weekday, yearday]. Fractional seconds survive gmtime. mktime treats input as UTC, accepts short arrays, and raises "mktime requires parsed datetime inputs" for bad input.
  
  Slice: gmtime|^mktime$|^try mktime
acceptance: yes
depends: functions
state: pending

## story 27: Implement reduce and foreach.
id: reduction
summary: Implement reduce and foreach.
type: service
kind: capability
phase: 2
block: 18
implements: FEATURE-Reduction.md
covers: CTRL-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11639
consumes: jq -c, conformance-harness
instructions: |
  For each init output, reduce folds every source output through update. The state becomes the last output of update, or null if update produced none.
  
  foreach emits extract for every update output and carries the last one forward.
  
  Both iterate with a loop, not recursion. Patterns are allowed in the binding.
  
  Slice: ^reduce (\.\[\]|\[\[|\. as)|^\[foreach \.\[\]|^foreach \.\[\]|^\[-?reduce|^\[-foreach
acceptance: yes
depends: functions, variables
state: pending

## story 28: Produce paths with path(f) and reject invalid path expressions.
id: path-expressions
summary: Produce paths with path(f) and reject invalid path expressions.
type: service
kind: capability
phase: 2
block: 18
implements: FEATURE-PathExpressions.md
covers: PATH-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11662
provides: jqlib.paths
consumes: jq -c, jqlib.prelude, conformance-harness
instructions: |
  Evaluate f in path mode, carrying (value, path) pairs through pipe, comma, indexing, slicing (path element {start,end}), iteration, .. , select, if, try, function calls, closures, and getpath.
  
  Indexing or iterating a value that is no longer on the tracked path raises "Invalid path expression near attempt to access element ... of ..." or "... to iterate through ...". A computed final result raises "Invalid path expression with result ...".
  
  Slice: ^(try )?path\(
acceptance: yes
depends: functions, variables
state: pending

## story 29: Convert with tostring, tonumber, toboolean, tojson, and fromjson.
id: conversion
summary: Convert with tostring, tonumber, toboolean, tojson, and fromjson.
type: service
kind: capability
phase: 2
block: 19
implements: FEATURE-Conversion.md
covers: DATA-006
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12634
consumes: jq -c, jqlib.jsonin.parse_stream, jqlib.jsonout.dumps, conformance-harness
instructions: |
  Use the shared codecs, with double-form numbers for output.
  
  tonumber accepts jq number syntax (including .89 and +5.43) and rejects surrounding whitespace and embedded NUL. toboolean accepts only the exact strings true and false. Error messages match the corpus.
  
  Slice: toboolean|^1 \+ tonumber|tonumber catch|^\[\.\[\]\|tojson\|fromjson\]$
acceptance: yes
depends: type-builtins
state: pending

## story 30: Provide getpath, setpath, delpaths, del, pick, and paths.
id: path-builtins
summary: Provide getpath, setpath, delpaths, del, pick, and paths.
type: service
kind: capability
phase: 2
block: 19
implements: FEATURE-PathBuiltins.md
covers: PATH-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12634
provides: jqlib.paths.update_ops
consumes: jq -c, jqlib.paths, conformance-harness
instructions: |
  setpath creates missing containers and pads arrays with null. It raises jq's messages for out of bounds negative index, "Array index too large", NaN index, string slice update, and type mismatch.
  
  delpaths applies all deletions against the original positions (sort paths and group by prefix), supports slices, and ignores NaN indices.
  
  Paths longer than 10000 raise "Path too deep". Values stay immutable: copy on write.
  
  Slice: ^\["foo",1\] as|^\[paths\]$|^try delpaths\(0\)|^delpaths\(\[\[-200|^setpath\(\[-1\]|^pick\(\.a
acceptance: yes
depends: path-expressions, reduction
state: pending

## story 31: Provide test, match, and capture.
id: regex-match
summary: Provide test, match, and capture.
type: service
kind: capability
phase: 2
block: 19
implements: FEATURE-RegexMatch.md
covers: REGEX-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12687
provides: jqlib.regex.match
consumes: jq -c, jqlib.prelude
instructions: |
  Implement _match_impl on the standard re module. Translate (?<name>...) and the flags g i m n p s l x. Offsets and lengths count codepoints, and unmatched groups report offset -1 with null string.
  
  An invalid expression or flag raises a catchable run-time error.
  
  No corpus case covers this. Assert the manual examples through ./jq -c.
acceptance: yes
depends: reduction, interpolation, type-builtins
state: pending

## story 32: Implement |= and arithmetic update operators.
id: update-assignment
summary: Implement |= and arithmetic update operators.
type: service
kind: capability
phase: 2
block: 20
implements: FEATURE-UpdateAssignment.md
covers: PATH-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11670
consumes: jq -c, jqlib.paths.update_ops, conformance-harness
instructions: |
  Follow _modify in sources/builtin.jq. For each path of the left side, taken in order, apply the update to the current value at that path and use only its first output. Paths that produce no output are collected and deleted together at the end.
  
  For a op= b (+ - * / % //), evaluate b against the original input, once per output, then modify.
  
  Slice: ^\.foo \|= \.\+1$|^\.\[\] \+= 2|^\.foo \+= \.foo$|^def inc|^\.\[0\]\.a \|=
acceptance: yes
depends: path-builtins, conditionals, conversion
state: pending

## story 33: Provide scan, splits, and two-argument split.
id: regex-split
summary: Provide scan, splits, and two-argument split.
type: service
kind: capability
phase: 2
block: 20
implements: FEATURE-RegexSplit.md
covers: REGEX-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10732
consumes: jq -c, jqlib.regex.match
instructions: Follow sources/builtin.jq, including global matching and empty match handling. Assert the manual examples through ./jq -c.
acceptance: yes
depends: regex-match
state: pending

## story 34: Provide tostream, fromstream, and truncate_stream.
id: streaming
summary: Provide tostream, fromstream, and truncate_stream.
type: service
kind: capability
phase: 2
block: 20
implements: FEATURE-Streaming.md
covers: STREAM-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10811
consumes: jq -c, jqlib.prelude
instructions: Follow sources/builtin.jq. Assert the manual examples through ./jq -c, including a fromstream(tostream) round trip.
acceptance: yes
depends: path-builtins, reduction
state: pending

## story 35: Provide sub and gsub with named captures and replacement streams.
id: regex-substitution
summary: Provide sub and gsub with named captures and replacement streams.
type: service
kind: capability
phase: 2
block: 20
implements: FEATURE-RegexSubstitution.md
covers: REGEX-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10916
consumes: jq -c, jqlib.regex.match
instructions: |
  Follow the sub algorithm in sources/builtin.jq. The k-th output of the replacement builds the k-th result string, and input with no match is returned unchanged.
  
  Assert the manual examples through ./jq -c.
acceptance: yes
depends: regex-match
state: pending

## story 36: Provide split, join, explode, implode, and ASCII case conversion.
id: split-codepoints
summary: Provide split, join, explode, implode, and ASCII case conversion.
type: service
kind: capability
phase: 2
block: 20
implements: FEATURE-SplitJoin.md
covers: STR-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11135
consumes: jq -c, conformance-harness
instructions: |
  join follows sources/builtin.jq, including its error values. split with an empty separator yields single characters.
  
  implode replaces out of range and surrogate codepoints with U+FFFD, truncates fractions, and raises jq's messages for non-numbers. Case conversion affects ASCII only.
  
  Slice: split\(|join\(|implode|ascii_upcase
acceptance: yes
depends: reduction, conversion
state: pending

## story 37: Provide every @ format as a filter and with interpolation.
id: format-strings
summary: Provide every @ format as a filter and with interpolation.
type: service
kind: capability
phase: 2
block: 20
implements: FEATURE-Formats.md
covers: STR-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11462
consumes: jq -c, conformance-harness
instructions: |
  Provide @text, @json, @html, @uri, @urid, @csv, @tsv, @sh, @base64, and @base64d, plus format/1, as the manual states.
  
  Slice: ^@
acceptance: yes
depends: interpolation, conversion
state: pending

## story 38: Provide debug, stderr, halt, and halt_error.
id: diagnostics-halt
summary: Provide debug, stderr, halt, and halt_error.
type: service
kind: capability
phase: 2
block: 20
implements: FEATURE-DiagnosticsHalt.md
covers: IO-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11512
consumes: jq -c, conformance-harness
instructions: |
  debug writes ["DEBUG:",value] to stderr and passes the input through. debug/1 follows sources/builtin.jq. stderr writes raw with no newline.
  
  halt exits 0. halt_error writes its input raw to stderr and exits with its argument, default 5. Neither is catchable by try, and earlier outputs remain on stdout.
  
  Slice: ^debug$
acceptance: yes
depends: conversion
state: pending

## story 39: Implement = including slice assignment.
id: plain-assignment
summary: Implement = including slice assignment.
type: service
kind: capability
phase: 2
block: 21
implements: FEATURE-PlainAssignment.md
covers: PATH-004
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11426
consumes: jq -c, jqlib.paths.update_ops, conformance-harness
instructions: |
  Follow _assign: for each output of the right side, evaluated against the original input, set every left path and emit one result. Array slices splice. String slices raise "Cannot update string slices".
  
  Slice: ^\.message = |^\.foo = \.bar$|^\.\[2\]\[3\] = 1$
acceptance: yes
depends: update-assignment
state: pending

## story 40: Provide keys, has, in, entry conversions, and map_values.
id: object-builtins
summary: Provide keys, has, in, entry conversions, and map_values.
type: service
kind: capability
phase: 2
block: 21
implements: FEATURE-ObjectBuiltins.md
covers: DATA-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10900
consumes: jq -c, jqlib.prelude, conformance-harness
instructions: |
  keys sorts by codepoint and keys_unsorted keeps insertion order. has and in handle arrays and NaN. from_entries accepts the key and value spellings in sources/builtin.jq. map_values is .[] |= f.
  
  Slice: ^map\((keys|has)|^(to|from|with)_entries|^keys$|^map_values
acceptance: yes
depends: update-assignment
state: pending

## story 41: Provide range, while, until, repeat, recurse, and walk.
id: iteration-builtins
summary: Provide range, while, until, repeat, recurse, and walk.
type: service
kind: capability
phase: 2
block: 21
implements: FEATURE-IterationBuiltins.md
covers: CTRL-005
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11714
consumes: jq -c, jqlib.prelude, conformance-harness
instructions: |
  Semantics follow sources/builtin.jq. range arguments form cartesian products.
  
  Implement range, while, until, and repeat so that long single-output loops use constant Python stack depth.
  
  walk applies f bottom up and takes only the first result for object values, as map_values does.
  
  Slice: ^\[range\(|^\[while|^\[?walk\((\.|1|\.,1)\)|until\(
acceptance: yes
depends: update-assignment, reduction
state: pending

## story 42: Provide label/break, limit, skip, first, last, nth, and isempty.
id: early-termination
summary: Provide label/break, limit, skip, first, last, nth, and isempty.
type: service
kind: capability
phase: 2
block: 22
implements: FEATURE-EarlyTermination.md
covers: CTRL-004
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11553
consumes: jq -c, jqlib.prelude, conformance-harness
instructions: |
  break unwinds only to its own lexical label instance and is never caught by try.
  
  Follow sources/builtin.jq. The source generator is not pulled past the last needed value, so first(1, error("x")) never raises. Negative counts raise jq's messages. Include first/0, last/0, and nth/1.
  
  Slice: label \$|^\[limit\(|^\[skip\(|^try (limit|skip)\(|^nth\(1|^first\(1|^\[first\(range|^\[nth\(|isempty
acceptance: yes
depends: iteration-builtins
state: pending

## story 43: Provide input, inputs, and input_line_number.
id: input-builtins
summary: Provide input, inputs, and input_line_number.
type: service
kind: capability
phase: 2
block: 22
implements: FEATURE-InputBuiltins.md
covers: IO-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10836
consumes: jq -c, jqlib.jsonin.parse_stream, conformance-harness
instructions: |
  input consumes from the same stream that drives the program, so consumed values are not run again. At end of input it raises "break". inputs follows sources/builtin.jq. Provide input_filename as null for stdin.
  
  Slice: ^try input
acceptance: yes
depends: iteration-builtins
state: pending

## story 44: Provide add, flatten, transpose, combinations, and reverse.
id: array-builtins
summary: Provide add, flatten, transpose, combinations, and reverse.
type: service
kind: capability
phase: 2
block: 22
implements: FEATURE-ArrayBuiltins.md
covers: DATA-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10903
consumes: jq -c, jqlib.prelude, conformance-harness
instructions: |
  Follow sources/builtin.jq. A negative flatten depth raises "flatten depth must not be negative". flatten must handle 10000-deep arrays.
  
  Slice: ^transpose|^(try )?flatten\(|^flatten$|^map\(add\)$|^\[add\(|^add\(|^\.sum = add
acceptance: yes
depends: object-builtins, iteration-builtins, plain-assignment
state: pending

## story 45: Provide sort, group, unique, min, max, and bsearch.
id: ordering-builtins
summary: Provide sort, group, unique, min, max, and bsearch.
type: service
kind: capability
phase: 2
block: 22
implements: FEATURE-OrderingBuiltins.md
covers: DATA-004
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11250
consumes: jq -c, conformance-harness
instructions: |
  Use the shared comparison. The _by forms compare the array of all outputs of f, and sorting is stable. max_by returns the last of equal maxima and min_by the first of equal minima.
  
  bsearch returns -1-insertion point when absent and raises for non-arrays.
  
  Slice: ^sort$|^\(sort_by|^unique|^\[min|bsearch
acceptance: yes
depends: object-builtins
state: pending

## story 46: Provide contains, inside, indices, index, and rindex.
id: containment-search
summary: Provide contains, inside, indices, index, and rindex.
type: service
kind: capability
phase: 2
block: 22
implements: FEATURE-ContainmentSearch.md
covers: DATA-005
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11869
consumes: jq -c, conformance-harness
instructions: |
  Follow the manual and sources/builtin.jq. _strindices reports overlapping matches with codepoint offsets. Strings with embedded NUL work.
  
  Containment deeper than 10000 raises "Containment check too deep".
  
  Slice: ^\[\(?"foo" \| contains|^\[contains\(|^\[\(\{foo: 12|^\{foo: \{baz|^map\(\.\[1\] as \$needle|^\[ ?\(?index\(|^indices\(|^index\(|_strindices|^\.\[:rindex
acceptance: yes
depends: object-builtins, variables
state: pending

## story 47: Provide any, all, IN, INDEX, and JOIN.
id: stream-predicates
summary: Provide any, all, IN, INDEX, and JOIN.
type: service
kind: capability
phase: 2
block: 23
implements: FEATURE-StreamPredicates.md
covers: CTRL-006
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10845
consumes: jq -c, jqlib.prelude, conformance-harness
instructions: |
  Use the definitions in sources/builtin.jq. any and all short-circuit.
  
  Slice: ^\. as \$dot\|(any|all)\(|^(any|all)\(|^\[any,all\]|INDEX\(|JOIN\(|IN\(range|^walk\(select\(IN
acceptance: yes
depends: early-termination, object-builtins, conversion
state: pending

## story 48: Provide strptime, strftime, strflocaltime, and ISO 8601 builtins.
id: date-formatting
summary: Provide strptime, strftime, strflocaltime, and ISO 8601 builtins.
type: service
kind: capability
phase: 2
block: 23
implements: FEATURE-DateFormatting.md
covers: DATE-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11289
consumes: jq -c, jqlib.dates.broken_down, conformance-harness
instructions: |
  Accept numbers or broken-down arrays. Raise the corpus messages for non-datetime input and non-string format. English names do not depend on locale.
  
  Provide todate, fromdate, and the iso8601 forms from sources/builtin.jq.
  
  strptime must be fast enough for the corpus loop of about 24000 iterations within the harness timeout.
  
  Slice: strftime|strptime|strflocaltime
acceptance: yes
depends: date-conversion, early-termination, format-strings
state: pending

## story 49: Provide the one-input math functions.
id: math-unary
summary: Provide the one-input math functions.
type: service
kind: capability
phase: 2
block: 23
implements: FEATURE-MathUnary.md
covers: MATH-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11355
consumes: jq -c, conformance-harness
instructions: |
  Define every one-input function the manual lists, with C library semantics for domain errors and infinities (no Python exceptions). One that the standard library cannot provide is defined and raises a run-time error.
  
  Slice: floor|sqrt|^atan |\|(cos|sin)
acceptance: yes
depends: iteration-builtins, array-builtins
state: pending

## story 50: Provide the two and three input math functions.
id: math-nary
summary: Provide the two and three input math functions.
type: service
kind: capability
phase: 2
block: 24
implements: FEATURE-MathNary.md
covers: MATH-002
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11429
consumes: jq -c, conformance-harness
instructions: |
  Define every two and three input function the manual lists. They ignore the input, and their arguments form cartesian products. Unavailable ones raise.
  
  Slice: pow\(
acceptance: yes
depends: math-unary, object-builtins
state: pending

## story 51: Provide nan, infinite, number classification, and abs.
id: special-numbers
summary: Provide nan, infinite, number classification, and abs.
type: service
kind: capability
phase: 2
block: 24
implements: FEATURE-SpecialNumbers.md
covers: MATH-003
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11132
consumes: jq -c, conformance-harness
instructions: |
  Provide nan, infinite, isnan, isinfinite, isfinite, isnormal, finites, normals, and abs as defined in sources/builtin.jq. abs keeps strings unchanged, as that definition does.
  
  NaN orders below other numbers and prints as null.
  
  Slice: \b(nan|infinite)\b|abs\b|^map\(fabs\)
acceptance: yes
depends: math-unary, ordering-builtins, introspection, path-builtins, plain-assignment
state: pending

## story 52: Verify depth limits across parsing, printing, paths, containment, merge, and comparison.
id: depth-limit-integration
summary: Verify depth limits across parsing, printing, paths, containment, merge, and comparison.
type: feature
kind: integration
phase: 3
block: 25
implements: FEATURE-DepthLimits.md
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11119
consumes: jq -c, conformance-harness
instructions: |
  Assemble the deep-nesting behavior owned by earlier stories and make the cross-feature corpus cases pass. Fix any Python recursion or timeout seam in the owning module.
  
  Slice: range\((9999|1000[01])\)
acceptance: yes
depends: stream-predicates, array-builtins, ordering-builtins, containment-search, split-codepoints, special-numbers
state: pending

## story 53: Verify number literal preservation and double arithmetic across features.
id: number-integration
summary: Verify number literal preservation and double arithmetic across features.
type: feature
kind: integration
phase: 3
block: 25
implements: FEATURE-NumberIntegration.md
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10733
consumes: jq -c, conformance-harness
instructions: |
  Make the number cases that combine codecs, arithmetic, conversion, and ordering pass under the single selected number behavior.
  
  Slice: have_decnum|[0-9]{12,}|[Ee][-+]?[0-9]{3,}|^(\.|\.\[0\]|\.x) - 10$
acceptance: yes
depends: stream-predicates, array-builtins, ordering-builtins, containment-search, special-numbers
state: pending

## story 54: Verify functions, bindings, reduction, and labels in combination with builtins.
id: language-integration
summary: Verify functions, bindings, reduction, and labels in combination with builtins.
type: feature
kind: integration
phase: 3
block: 25
implements: FEATURE-LanguageIntegration.md
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10990
consumes: jq -c, conformance-harness
instructions: |
  Make the mixed-feature language cases pass. Excluded module cases report as skipped.
  
  Slice: def |\?//|reduce |foreach |label | as \$
acceptance: yes
depends: static-checks, module-syntax, pattern-alternation, stream-predicates, array-builtins, ordering-builtins, containment-search, trimming, split-codepoints, format-strings, regex-split, regex-substitution, math-nary, special-numbers, date-formatting, input-builtins, diagnostics-halt, streaming
state: pending

## story 55: Verify error catching, optional access, alternative, and assignment in combination.
id: error-path-integration
summary: Verify error catching, optional access, alternative, and assignment in combination.
type: feature
kind: integration
phase: 3
block: 25
implements: FEATURE-ErrorPathIntegration.md
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11120
consumes: jq -c, conformance-harness
instructions: |
  Make the mixed cases for try, ?, //, and the assignment operators pass, preserving partial output and generator order.
  
  Slice: try |\?|//|\|=| =
acceptance: yes
depends: static-checks, module-syntax, pattern-alternation, stream-predicates, array-builtins, ordering-builtins, containment-search, trimming, split-codepoints, format-strings, regex-split, regex-substitution, math-nary, special-numbers, date-formatting, input-builtins, diagnostics-halt, streaming
state: pending

## story 56: Verify builtin families composed together.
id: builtin-integration
summary: Verify builtin families composed together.
type: feature
kind: integration
phase: 3
block: 25
implements: FEATURE-BuiltinIntegration.md
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11591
consumes: jq -c, conformance-harness
instructions: |
  Make the cases that compose several builtin families pass, including builtins introspection over the complete registry.
  
  Slice: builtins|^map|add|walk|limit|sort|contains|index|keys|range
acceptance: yes
depends: static-checks, module-syntax, pattern-alternation, stream-predicates, array-builtins, ordering-builtins, containment-search, trimming, split-codepoints, format-strings, regex-split, regex-substitution, math-nary, special-numbers, date-formatting, input-builtins, diagnostics-halt, streaming
state: pending

## story 57: Run the whole conformance corpus and document the interface.
id:           release-verification
summary:      Run the whole conformance corpus and document the interface.
type:         feature
kind:         test harness
phase:        3
block:        26
implements:   VERIFICATION.md
covers:       CONF-001
accepts:      st-001
instructions: |
  Write a concise README.md covering the stdin/stdout interface, exit codes 0, 3, and 5, and sh sources/full_test.sh.

  Fix any remaining failing case in the owning module under jqlib, never under sources/.

  The single criterion declares Suite: full, runs sh sources/full_test.sh, prints captured stdout and stderr, and asserts only returncode == 0. Do not assert on summary text or counts.
stack:        python.md, common.md
stack_mode:   consumer
size:         9590
consumes:     jq -c, conformance-harness
depends:      depth-limit-integration, number-integration, language-integration, error-path-integration, builtin-integration
acceptance:   yes
state:        pending
