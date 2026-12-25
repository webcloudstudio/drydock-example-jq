# MANIFEST: jq
updated: 2026-12-25T21:57:30+00:00
state: draft
blocks:      22

## story 1: Establish the project tree, package layout, evaluation design and staged conformance harness.
id:           foundation
summary:      Establish the project tree, package layout, evaluation design and staged conformance harness.
type:         foundational
kind:         test harness
phase:        1
block:        1
implements:   ARCHITECTURE.md
instructions: |
  Create the project root: an executable Python script `jq` that delegates to the package `jqi/` beside it, `pyproject.toml` with no third-party runtime dependency, the committed `uv.lock`, a `tests/` directory and `bin/` launchers where the language foundation requires them.

  `./jq` uses `.venv/bin/python` when that environment exists and otherwise runs under the system `python3`. It never installs anything and needs no network. Nothing reads a file under `sources/` at run time.

  Record the module ownership and stage pipeline: program argument, lexer, parser, static checks and name resolution, compiled generator program, evaluator, compact JSON writer. State the evaluation invariants that every later story keeps:
  - A compiled node is a lazy generator over (input, environment). Outputs keep jq order and multiplicity, and values produced before an error are already written.
  - The same node interface has a path mode that yields (value, path) pairs, so that functions and filter arguments work inside path expressions.
  - Errors raised downstream of a `try` are never caught by it. `break` is not catchable by `try`.
  - jq values are immutable.
  - Deep recursion runs in a dedicated thread with an enlarged stack and recursion limit.

  Acceptance is the staging proof in COMPASS.md: import `sources/run_conformance.py` in process, parse the corpus, apply the exclusions and compare the two counts COMPASS.md states. It does not launch the harness and claims nothing about the interpreter.

  Rules for every later criterion: run the harness only as `--select <regex> --json` with `JQ` added to the inherited environment, using the three assertions of the COMPASS.md template. Bind the selector to a module-level literal. Declare no Probe or Probe Count lines, because COMPASS.md forbids the enumeration flag they would need. Every selector must match at least one case. A case that needs a later construct is left out of the slice and tested by a later integration story. Never edit anything under `sources/`.
stack:        common.md, python.md
stack_mode:   builder
size:         13506
provides:     package-layout, conformance-harness
acceptance:   yes
state:        pending

## story 2: Run identity and literal programs over a stream of stdin JSON values.
id: cli-run
summary: Run identity and literal programs over a stream of stdin JSON values.
type: service
kind: capability
phase: 1
block: 2
implements: FEATURE-CliRun.md
covers: CLI-001
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12788
provides: jq -c, value-model, json-io
consumes: package-layout, conformance-harness
instructions: |
  Implement `./jq -c <program>` for `.`, the literals `true`, `false`, `null`, numbers and strings, `[]` and `{}`.
  
  Read every JSON value on stdin in order and run the program once for each. Empty or whitespace-only stdin gives no output and exit 0. Skip a leading byte order mark. Write one compact JSON value per line, flushing so that output written before a failure remains.
  
  Write the JSON reader and writer here; do not rely on `json` alone. The reader accepts `NaN`, `-NaN`, `Infinity` and `-Infinity`, preserves object key order and keeps each number's literal text.
  
  Value model: a number is a double that can carry its original literal. An unmodified literal is written with its original value. A computed number uses shortest round-trip digits, switching to exponent form only when the decimal point position is -4 or lower, or exceeds the digit count plus 15. NaN is written as `null` and infinities as plus or minus `1.7976931348623157e+308`.
  
  Any invocation other than `-c <program>` writes a usage line to stderr, writes nothing to stdout and exits 2.
  
  Corpus slice seed: `^(true|false|null|1|\{\}|\[\]|\.)$`.
acceptance: yes
depends: foundation
state: pending

## story 3: Tokenize programs, comments, strings, interpolation and escapes.
id: lexer
summary: Tokenize programs, comments, strings, interpolation and escapes.
type: service
kind: capability
phase: 1
block: 3
implements: FEATURE-Lexer.md
covers: PARSE-001
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12554
provides: token-stream
consumes: value-model, jq -c
instructions: |
  Follow `sources/lexer.l`: every token including `?//`, `//=`, `..`, `$__loc__`, `@format`, `FIELD`, `BINDING` and namespaced `a::b` identifiers, with longest match.
  
  Keep the state stack for `()`, `[]`, `{}` and string interpolation, so that a mismatched closer is an invalid character. A `#` comment continues onto the next line when the line ends in an odd number of backslashes.
  
  String escapes follow JSON escape rules, including surrogate pairs. An invalid escape is a compile error (exit 3). Route the existing literal and identity behavior through this lexer.
  
  Corpus slice seed: `^"(Aa|u.vw)`.
acceptance: yes
depends: cli-run
state: pending

## story 4: Parse every expression form into a syntax tree with upstream precedence.
id: parser
summary: Parse every expression form into a syntax tree with upstream precedence.
type: service
kind: capability
phase: 1
block: 4
implements: FEATURE-Parser.md
covers: PARSE-002
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12550
provides: syntax-tree
consumes: token-stream, jq -c
instructions: |
  Follow `sources/parser.y` exactly. Lowest to highest binding: the `def` body; `|` (right); `,` (left); `//` (right); the assignment operators (non-associative); `or`; `and`; comparisons (non-associative); `+ -`; `* / %`; then the postfix forms.
  
  Cover `as` patterns and `?//`, `label`, `reduce`, `foreach` with two or three clauses, `if`/`elif`/`else`, `try`/`catch`, the `?` suffixes, indexing and slicing forms, object construction with its key forms and keywords as keys, `def` with filter and `$value` parameters, string interpolation and format strings.
  
  `try` and `catch` bodies bind as `Expr`, and unary minus applies to a `Term`. A syntax error exits 3 with a diagnostic on stderr. Keep literal and identity evaluation working over the new tree.
  
  Corpus slice seed: `^[{}]$`.
acceptance: yes
depends: lexer
state: pending

## story 5: Resolve names and reject static errors before execution.
id: static-checks
summary: Resolve names and reject static errors before execution.
type: service
kind: capability
phase: 1
block: 5
implements: FEATURE-StaticChecks.md
covers: PARSE-003
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12268
provides: compiled-program, builtin-registry
consumes: syntax-tree, jq -c
instructions: |
  Resolve variables, functions by name and arity, and labels lexically. A function sees itself and earlier definitions, and a redefinition affects only later references. An undefined `$name`, `name/arity` or `break $label` exits 3.
  
  Reject a constant non-string object key, both in object construction and in destructuring patterns. Detect this by constant folding. A constant operation that would fail, such as `1/0`, is not a compile error and stays a catchable runtime error.
  
  Provide the builtin registry, keyed by name and arity, that later stories extend. It holds both native implementations and jq-source definitions.
  
  Corpus slice seed: `^(\{\(0\)|\{1\+2|\{non_const|\. as \$foo \||\. as (\[\]|\{\}) \||\. as \{\(true\))`.
acceptance: yes
depends: parser
state: pending

## story 6: Evaluate pipes, commas, field access, iteration, collection and recursive descent as generators.
id: eval-core
summary: Evaluate pipes, commas, field access, iteration, collection and recursive descent as generators.
type: service
kind: capability
phase: 1
block: 6
implements: FEATURE-GeneratorCore.md
covers: EVAL-001
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11920
provides: generator-eval
consumes: compiled-program, builtin-registry, jq -c
instructions: |
  Compile the tree into lazy generator closures with both value mode and path mode, as ARCHITECTURE.md defines. Path mode is consumed by the later path stories.
  
  Implement `.`, literals, `|`, `,`, `empty`, parentheses, `.foo`, `."foo"`, `.["foo"]`, `.[]`, the `?` forms of these, `..` and array collection `[f]`.
  
  Indexing `null` gives `null`. Indexing or iterating an unsupported type raises a jq error that carries a value. A generator does no work beyond what its consumer demands.
  
  Corpus slice seed: `^(\.foo( \| \.bar|\.bar|_bar)?|\.\[\]|1,1|1,\.|\[\.\]|\[\.\.\])$`.
acceptance: yes
depends: static-checks
state: pending

## story 7: Report compile and runtime failures with the graded exit statuses.
id: cli-errors
summary: Report compile and runtime failures with the graded exit statuses.
type: service
kind: capability
phase: 1
block: 7
implements: FEATURE-CliErrors.md
covers: CLI-002
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12089
provides: jq-error
consumes: generator-eval, jq -c
instructions: |
  Exit 0 on completion, 3 on any compile failure and 5 on an uncaught runtime error. Diagnostics go to stderr only, and values already written stay on stdout.
  
  The first uncaught runtime error stops processing of the remaining inputs. Malformed stdin JSON gives a diagnostic and exit 5. No Python traceback reaches the user: an internal failure, including recursion exhaustion, exits 3 during compilation and 5 during execution.
  
  Define the jq error type, which carries any jq value, and the shared message formatter that later stories use. Caught messages are compared by the corpus, for example `Cannot index number with string ("a")`.
  
  Values quoted in messages are their compact dump, limited to 29 UTF-8 bytes. A longer dump is cut on a character boundary and ends in `...`, followed by the closing quote, bracket or brace for strings, arrays and objects.
  
  Acceptance: corpus seed `^[{}]$` plus direct `./jq -c` checks of exit 5.
acceptance: yes
depends: eval-core
state: pending

## story 8: Parse module directives and reject them without filesystem access.
id: module-syntax
summary: Parse module directives and reject them without filesystem access.
type: service
kind: capability
phase: 1
block: 8
implements: FEATURE-ModuleSyntax.md
covers: MOD-001
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11579
provides: module-directives
consumes: compiled-program, jq-error, jq -c
instructions: |
  Parse `module`, `import` and `include` as in `sources/parser.y`. Module metadata must be constant and an object, and an import path must be a constant string.
  
  A valid `module` directive with constant object metadata is accepted. A syntactically valid `import` or `include` exits 3, and `modulemeta` raises a runtime error. None of these touches the filesystem.
  
  Corpus slice seed: `^(module|include) |^%::wat`.
acceptance: yes
depends: cli-errors
state: pending

## story 9: Construct objects and arrays with cartesian products over generators.
id: eval-construct
summary: Construct objects and arrays with cartesian products over generators.
type: service
kind: capability
phase: 1
block: 8
implements: FEATURE-Construction.md
covers: EVAL-002
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11541
provides: constructors
consumes: generator-eval, jq-error, jq -c
instructions: |
  Implement every object construction form from `sources/parser.y`: identifier, keyword, string, parenthesized and shorthand keys. Multiple key or value outputs produce one object per combination, with the leftmost pair as the outermost loop.
  
  A runtime non-string key raises. A duplicate key keeps its first position and takes the last value. Variable and `$__loc__` key forms are exercised by the binding and I/O stories.
  
  Corpus slice seed: `^(\{a: 1\}|\{a,b,\(|\[\[2\]\]|\[\{\}\]|\[\.\[\]\])`.
acceptance: yes
depends: cli-errors
state: pending

## story 10: Apply arithmetic, negation and string interpolation across value types.
id: eval-operators
summary: Apply arithmetic, negation and string interpolation across value types.
type: service
kind: capability
phase: 1
block: 8
implements: FEATURE-Arithmetic.md
covers: EVAL-004
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12536
provides: value-operators
consumes: generator-eval, jq-error, jq -c
instructions: |
  Implement `+ - * / %` and unary minus as the manual and corpus define them: `null` identity for `+`, array concatenation and subtraction, object merge and recursive merge, string repetition and splitting, and type errors with upstream wording.
  
  String repetition by a negative count or NaN gives `null`, and an oversized result raises `Repeat string result too long`. Division or remainder by zero raises. `%` truncates to integers, handling infinities and NaN as the corpus shows.
  
  For binary operators with generator operands, the right operand is the outer loop, as `_plus`-style calls do in jq. Implement string interpolation: non-strings are converted with compact JSON, with the same product ordering.
  
  Corpus slice seed: `^(1\+1|2-1|25 % 7|49732 % 472|1 \+ 2 \* 2|\[16 / 4|\.a\+\.b|"asdf" \+|"inter)`.
acceptance: yes
depends: cli-errors
state: pending

## story 11: Index and slice arrays and strings, including negative and fractional indices.
id: eval-index
summary: Index and slice arrays and strings, including negative and fractional indices.
type: service
kind: capability
phase: 1
block: 9
implements: FEATURE-IndexSlice.md
covers: EVAL-003
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12547
provides: index-slice
consumes: generator-eval, value-operators, jq -c
instructions: |
  Implement `.[n]`, `.[a:b]` and `.[expr]` with multiple outputs. Negative indices count from the end, and out-of-range access gives `null`. A fractional index is truncated; a slice start rounds down and a slice end rounds up. NaN bounds mean an open bound, and a NaN index gives `null`.
  
  String slices count codepoints. Indexing an array with an array yields the positions of that subsequence.
  
  Corpus slice seed: `^\[\.\[(3:2|-4)`. NaN behavior is verified later by the integration story.
acceptance: yes
depends: eval-operators
state: pending

## story 12: Compare values and apply boolean and alternative operators.
id: eval-compare
summary: Compare values and apply boolean and alternative operators.
type: service
kind: capability
phase: 1
block: 9
implements: FEATURE-Comparison.md
covers: EVAL-005
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12685
provides: value-order
consumes: value-operators, jq -c
instructions: |
  Provide one total order and one structural equality used by all later sorting and searching: null, false, true, numbers, strings by codepoint, arrays lexically, then objects by sorted keys and then by values. Numbers compare as doubles, and booleans never equal numbers.
  
  `false` and `null` are the only false values. `and` and `or` short-circuit per left output, and `not` negates its input. `a // b` yields every truthy output of `a`, and yields the outputs of `b` only when there are none.
  
  Corpus slice seed: `^(\[10 >|\[ 10 ==|\["hello" ==|\[\[1,2,3\] ==|\[\.\[\] \| not\]|\[\.\[\] \| \[\.foo\[\] //)`.
acceptance: yes
depends: eval-operators
state: pending

## story 13: Branch with conditionals over generator conditions.
id: ctrl-if
summary: Branch with conditionals over generator conditions.
type: service
kind: capability
phase: 1
block: 10
implements: FEATURE-Conditionals.md
covers: CTRL-001
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11421
provides: conditionals
consumes: value-order, constructors, jq -c
instructions: |
  Implement `if`/`then`/`elif`/`else`/`end`. Each output of the condition selects its own branch, in order. A missing `else` is identity. An empty condition produces nothing.
  
  Corpus slice seed: `^\[(\.\[\] \| )?if \.|^\[if (1|empty|null|true|false)`.
acceptance: yes
depends: eval-compare, eval-construct
state: pending

## story 14: Bind variables and destructure arrays and objects.
id: bind-variables
summary: Bind variables and destructure arrays and objects.
type: service
kind: capability
phase: 1
block: 10
implements: FEATURE-Variables.md
covers: BIND-001
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11846
provides: variable-bindings
consumes: constructors, index-slice, value-operators, jq -c
instructions: |
  Implement `source as pattern | body`. The body runs once per source output with the original input, under lexical scope.
  
  Patterns cover `$name`, arrays and objects with identifier, keyword, string, `$name`, `$name: pattern` and `(expr):` keys. A missing element binds `null`, a type mismatch raises, and `-$x` and `$x` object keys work.
  
  Corpus slice seed: `^(1 as \$x|\. as \{(as|\$a)|\.\[\] as \[\$a, \$b\])`.
acceptance: yes
depends: eval-construct, eval-index
state: pending

## story 15: Raise, catch and suppress errors without losing earlier outputs.
id: ctrl-error
summary: Raise, catch and suppress errors without losing earlier outputs.
type: service
kind: capability
phase: 1
block: 11
implements: FEATURE-TryCatch.md
covers: CTRL-002
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11988
provides: try-catch
consumes: jq-error, conditionals, jq -c
instructions: |
  Implement `error`, `error(msg)`, `try`, `try ... catch` and `?`. The handler receives the error value.
  
  Guard only the production of the next output of the try body; yield outside the guard, so that downstream errors are not caught. After an error the body produces nothing further. `error` with a `null` value behaves as upstream does, and label breaks pass through `try`.
  
  Corpus slice seed: `^(try error\(0\)|1, try error|1 \+ try|\.\[\] \| try error catch|\[\.\[\]\|try if)`.
acceptance: yes
depends: ctrl-if
state: pending

## story 16: Accumulate with reduce and foreach.
id: ctrl-reduce
summary: Accumulate with reduce and foreach.
type: service
kind: capability
phase: 1
block: 11
implements: FEATURE-ReduceForeach.md
covers: CTRL-003
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11573
provides: reduce-foreach
consumes: variable-bindings, conditionals, jq -c
instructions: |
  For each output of init, iterate the source. In `reduce` the state becomes the last output of update, or `null` when update is empty. In `foreach` every update output becomes the state and passes through extract, which defaults to identity.
  
  Both accept destructuring patterns and run iteratively, without recursion per item.
  
  Corpus slice seed: `^(reduce (\.|\[\[)|\[-?reduce |\[foreach \.\[\]|foreach \.\[\])`.
acceptance: yes
depends: bind-variables, ctrl-if
state: pending

## story 17: Define and call functions with closures, recursion and filter parameters.
id: bind-functions
summary: Define and call functions with closures, recursion and filter parameters.
type: service
kind: capability
phase: 1
block: 11
implements: FEATURE-Functions.md
covers: BIND-003
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11783
provides: jq-prelude
consumes: variable-bindings, conditionals, builtin-registry, jq -c
instructions: |
  Parameters are closures evaluated in the caller's scope, on each use. A `$p` parameter binds each output of its argument, leftmost outermost, while `p` stays callable. Recursion, shadowing by arity and nested definitions work, in both value and path mode.
  
  Provide the package-embedded jq-source prelude mechanism, with `map` and `select` as its first definitions, taken from `sources/builtin.jq`. Load only referenced definitions, to keep process startup fast.
  
  Corpus slice seed: `^def (f|fac|a|id)\b|^def x\(`.
acceptance: yes
depends: bind-variables, ctrl-if
state: pending

## story 18: Try alternative destructuring patterns with the ?// operator.
id: bind-alternatives
summary: Try alternative destructuring patterns with the ?// operator.
type: service
kind: capability
phase: 1
block: 12
implements: FEATURE-PatternAlternatives.md
covers: BIND-002
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11192
provides: alternative-destructuring
consumes: variable-bindings, try-catch, jq -c
instructions: |
  All variables named in any alternative are in scope, and unmatched names are `null`. A match failure, or an error raised by the body, moves to the next alternative. Outputs already produced remain. An error in the last alternative propagates.
  
  Corpus slice seed: `\?//`.
acceptance: yes
depends: bind-variables, ctrl-error
state: pending

## story 19: Control generators with labels, limits, ranges, loops and recursion.
id: ctrl-generators
summary: Control generators with labels, limits, ranges, loops and recursion.
type: service
kind: capability
phase: 1
block: 12
implements: FEATURE-GeneratorControl.md
covers: CTRL-004
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12387
provides: generator-builtins
consumes: reduce-foreach, try-catch, jq-prelude, jq -c
instructions: |
  Implement `label`/`break`, `range/1,2,3`, `limit`, `skip`, `first/0,1`, `last/0,1`, `nth/1,2`, `isempty`, `while`, `until`, `repeat` and `recurse/0,1,2` with the semantics of `sources/builtin.jq`.
  
  `first` and `limit` pull no more values than needed. Arguments form cartesian products as the corpus shows. `range`, `while`, `until` and `repeat` must run tens of thousands of steps within the harness per-case timeout without exhausting the stack, so loop natively where recursion would grow.
  
  Corpus slice seed: `label \$|^\[(limit|skip|range|while|first|nth)\(|^(isempty|nth|first)\(`.
acceptance: yes
depends: ctrl-reduce, ctrl-error, bind-functions
state: pending

## story 20: Provide math functions and special number predicates.
id: lib-math
summary: Provide math functions and special number predicates.
type: service
kind: capability
phase: 2
block: 13
implements: FEATURE-Math.md
covers: LIB-007
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12201
provides: math-builtins
consumes: generator-builtins, jq-prelude, jq -c
instructions: |
  Define every one-, two- and three-argument function the manual lists, with `nan`, `infinite`, `isnan`, `isinfinite`, `isfinite` and `isnormal`. Domain and overflow cases yield NaN or infinity as C does, not Python exceptions. A listed function with no standard-library support is defined and raises when called.
  
  Corpus slice seed: `^(\[\.\[\]\|(floor|sqrt)\]|atan|\[\(3\.141592|map\(fabs\))`.
acceptance: yes
depends: ctrl-generators
state: pending

## story 21: Inspect types, lengths, keys, membership and containment.
id: lib-inspect
summary: Inspect types, lengths, keys, membership and containment.
type: service
kind: capability
phase: 2
block: 14
implements: FEATURE-Inspection.md
covers: LIB-001
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12242
provides: inspection-builtins
consumes: generator-builtins, math-builtins, value-order, jq -c
instructions: |
  Implement `type`, `length`, `utf8bytelength`, `keys`, `keys_unsorted`, `has`, `in`, `contains`, `inside`, the type selectors, `any/0,1,2` and `all/0,1,2`, following the manual and `sources/builtin.jq`. `any` and `all` short-circuit.
  
  Corpus slice seed: `^(map\(keys\)|map\(has|\[\.\[\] \| length\]|\[\.\[\]\|(arrays|objects|iterables|scalars|values|booleans|nulls)\]|\[contains|\[any,all\]|any\(|all\()`. Leave out cases using `tostring` or `builtins`; later stories run them.
acceptance: yes
depends: lib-math
state: pending

## story 22: Query and edit values by path.
id: path-query
summary: Query and edit values by path.
type: service
kind: capability
phase: 2
block: 15
implements: FEATURE-Paths.md
covers: PATH-001
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12208
provides: path-builtins
consumes: generator-eval, index-slice, inspection-builtins, generator-builtins, jq -c
instructions: |
  Implement `path`, `paths/0,1`, `getpath`, `setpath`, `delpaths`, `del` and `pick` on the evaluator's path mode. Slice path components are objects with `start` and `end`.
  
  In path mode, indexing or iterating a value that is not the value at the current path raises `Invalid path expression near attempt to ...`, and a final result that is not on a path raises `Invalid path expression with result ...`. `getpath` is itself a valid path expression.
  
  `delpaths` sorts the paths and deletes them so that earlier deletions do not shift later ones. `setpath` creates intermediate containers and raises the upstream messages for negative, NaN or oversized indices and wrong types.
  
  Corpus slice seed: `^(try )?path\(|^(\[paths\]|del\(|pick\(|delpaths|map\(getpath|map\(delpaths)`.
acceptance: yes
depends: lib-inspect
state: pending

## story 23: Sort, group, deduplicate, select extremes and binary search.
id: lib-order
summary: Sort, group, deduplicate, select extremes and binary search.
type: service
kind: capability
phase: 2
block: 15
implements: FEATURE-Ordering.md
covers: LIB-002
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11399
provides: ordering-builtins
consumes: value-order, inspection-builtins, jq -c
instructions: |
  Implement `sort`, `sort_by`, `group_by`, `unique`, `unique_by`, `min`, `max`, `min_by`, `max_by` and `bsearch` using the shared total order. Sorting is stable over the key array `[f]`. Among equal keys `min` takes the first and `max` the last. `bsearch` returns `-1 - insertion point` when the value is absent.
  
  Corpus slice seed: `sort_by|^(sort$|unique$|\[min|bsearch)`.
acceptance: yes
depends: lib-inspect
state: pending

## story 24: Convert values between JSON, numbers, booleans, strings and formats.
id: lib-convert
summary: Convert values between JSON, numbers, booleans, strings and formats.
type: service
kind: capability
phase: 2
block: 15
implements: FEATURE-Conversion.md
covers: LIB-005
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12272
provides: conversion-builtins
consumes: json-io, inspection-builtins, try-catch, jq -c
instructions: |
  Implement `tostring`, `tojson`, `fromjson`, `tonumber`, `toboolean` and `@text @json @html @uri @urid @csv @tsv @sh @base64 @base64d`, including `@fmt "..."`, which escapes only the interpolated values.
  
  `fromjson` uses the program's own JSON reader and raises jq-style messages with line, column and the offending text, as the corpus quotes them. `tonumber` rejects surrounding whitespace and embedded NUL. `tostring` and `tojson` use the double form of numbers.
  
  Corpus slice seed: `^(@|\[\.\[\]\|tojson|\.\[\] \| try toboolean|map\(toboolean|1 \+ tonumber|fromjson)`.
acceptance: yes
depends: lib-inspect
state: pending

## story 25: Assign and update through path expressions.
id: path-assign
summary: Assign and update through path expressions.
type: service
kind: capability
phase: 2
block: 16
implements: FEATURE-Assignment.md
covers: PATH-002
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11575
provides: assignment-operators
consumes: path-builtins, value-operators, jq -c
instructions: |
  `lhs = rhs` evaluates rhs against the original input and yields one result per rhs output, setting every lhs path.
  
  `lhs |= f` follows `_modify` in `sources/builtin.jq`: apply `f` to the current value at each path in turn, keep only the first output, and collect the paths where `f` is empty and delete them together at the end.
  
  `op=` and `//=` evaluate rhs against the original input and update each path with it.
  
  Corpus slice seed: `^(\.message = |\.foo (=|\|=|\+=) |\.\[\] (\+=|=) |def inc|\.\[2\]\[3\] = )`.
acceptance: yes
depends: path-query
state: pending

## story 26: Convert between values and streamed forms.
id: lib-stream
summary: Convert between values and streamed forms.
type: service
kind: capability
phase: 2
block: 16
implements: FEATURE-Streaming.md
covers: LIB-009
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 10963
provides: stream-builtins
consumes: path-builtins, generator-builtins, jq -c
instructions: Implement `tostream`, `fromstream` and `truncate_stream` with the definitions in `sources/builtin.jq`. The corpus has no streaming slice, so acceptance runs the manual's worked examples through `./jq -c`.
acceptance: yes
depends: path-query
state: pending

## story 27: Parse, format and convert dates.
id: lib-dates
summary: Parse, format and convert dates.
type: service
kind: capability
phase: 2
block: 16
implements: FEATURE-Dates.md
covers: LIB-008
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11817
provides: date-builtins
consumes: conversion-builtins, jq -c
instructions: |
  Implement `now`, `gmtime`, `localtime`, `mktime`, `strptime`, `strftime`, `strflocaltime`, `fromdate`, `todate` and the ISO 8601 pair.
  
  Broken-down time is `[year, month 0-11, day, hour, minute, second, weekday with Sunday 0, yearday 0-based]`. `gmtime` keeps fractional seconds, short arrays are completed with zeros and derived fields, and UTC conversion does not depend on the local timezone. Invalid inputs raise the corpus messages. One case performs about 24,000 conversions and must finish within the per-case timeout.
  
  Corpus slice seed: `strftime|strptime|mktime|gmtime|strflocaltime`.
acceptance: yes
depends: lib-convert
state: pending

## story 28: Split, join, trim, search and convert Unicode strings.
id: lib-strings
summary: Split, join, trim, search and convert Unicode strings.
type: service
kind: capability
phase: 2
block: 16
implements: FEATURE-Strings.md
covers: LIB-004
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11988
provides: string-builtins
consumes: conversion-builtins, inspection-builtins, jq -c
instructions: |
  Implement `split/1`, `join`, `trim`, `ltrim`, `rtrim`, `ltrimstr`, `rtrimstr`, `trimstr`, `startswith`, `endswith`, `indices`, `index`, `rindex`, `_strindices`, `explode`, `implode`, `ascii_downcase` and `ascii_upcase`.
  
  All offsets count codepoints, and matches found by search may overlap. Trim uses the Unicode White_Space set. `implode` replaces out-of-range and surrogate codepoints with U+FFFD. Type errors use the upstream wording in the corpus.
  
  Corpus slice seed: `^(\[\.\[\] ?\| ?split|split\(""\)|\[\.\[\]\|(ltrimstr|rtrimstr|trimstr|startswith|endswith)|indices|index\(|trim, |ascii_upcase|join|implode)`.
acceptance: yes
depends: lib-convert
state: pending

## story 29: Provide input, diagnostic, halt, environment and location builtins.
id: lib-io
summary: Provide input, diagnostic, halt, environment and location builtins.
type: service
kind: integration
phase: 2
block: 16
implements: FEATURE-IO.md
covers: LIB-011
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 12781
provides: io-builtins
consumes: json-io, conversion-builtins, generator-builtins, jq -c
instructions: |
  `input` and `inputs` read from the same stdin stream as the main loop, and `input` raises `"break"` at the end. `input_filename` returns `null`, and `input_line_number` reports the current input line.
  
  `debug/0,1` and `stderr` write to stderr and pass their input through. `halt` stops with exit 0. `halt_error/0,1` writes its input raw to stderr and exits with the given status, default 5. Neither is catchable by `try`. Also implement `env`, `$ENV`, `$__loc__`, `have_literal_numbers` (true), `have_decnum` (false) and `$JQ_BUILD_CONFIGURATION`.
  
  Corpus slice seed: `^(try input|debug$)|\$__loc__`.
acceptance: yes
depends: lib-convert
state: pending

## story 30: Transform arrays and objects.
id: lib-transform
summary: Transform arrays and objects.
type: service
kind: capability
phase: 2
block: 17
implements: FEATURE-Collections.md
covers: LIB-003
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11659
provides: collection-builtins
consumes: assignment-operators, inspection-builtins, generator-builtins, jq -c
instructions: |
  Implement `add/0,1`, `map_values`, `flatten/0,1`, `reverse`, `transpose`, `combinations/0,1`, `to_entries`, `from_entries`, `with_entries` and `walk` with the definitions in `sources/builtin.jq`. `map` and `recurse` already exist; prove them here together with `walk`.
  
  Corpus slice seed: `^(map\(add\)|map_values|flatten|transpose$|to_entries|from_entries|with_entries|walk\((\.|1)\))`.
acceptance: yes
depends: path-assign
state: pending

## story 31: Match, split and substitute with regular expressions.
id: lib-regex
summary: Match, split and substitute with regular expressions.
type: service
kind: capability
phase: 2
block: 18
implements: FEATURE-Regex.md
covers: LIB-006
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 13140
provides: regex-builtins
consumes: string-builtins, collection-builtins, jq -c
instructions: |
  Implement `test`, `match`, `capture`, `scan`, `split/2`, `splits`, `sub` and `gsub` on a native matcher over `re`, with the jq-level definitions of `sources/builtin.jq`.
  
  Translate `(?<name>...)` and support flags `g i x n s m p`, giving each the meaning the manual states. Offsets are codepoints, and an unmatched group has offset -1 and string `null`. An invalid pattern, or an unsupported feature including flag `l`, raises a runtime error.
  
  The corpus has no regex slice. Acceptance runs the manual's worked examples through `./jq -c`.
acceptance: yes
depends: lib-strings, lib-transform
state: pending

## story 32: Preserve number literals while computing in double precision.
id: num-fidelity
summary: Preserve number literals while computing in double precision.
type: service
kind: capability
phase: 2
block: 18
implements: FEATURE-NumericFidelity.md
covers: NUM-001
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11702
provides: numeric-fidelity
consumes: value-model, conversion-builtins, collection-builtins, ordering-builtins, math-builtins, io-builtins, jq -c
instructions: |
  An unmodified literal survives output through pipes, collection, indexing and input handling. `tojson`, `tostring`, arithmetic, comparison and error messages use the double form, with overflow clamped to the largest finite double. `length`, `abs` and negation follow the corpus. `have_decnum` is false and `have_literal_numbers` is true.
  
  Corpus slice seed: `have_decnum|^9E999|^\. - 10|^map\(abs\)`.
acceptance: yes
depends: lib-order, lib-transform, lib-math, lib-io
state: pending

## story 33: Enforce structural depth limits with catchable errors.
id: num-limits
summary: Enforce structural depth limits with catchable errors.
type: service
kind: capability
phase: 2
block: 18
implements: FEATURE-DepthLimits.md
covers: NUM-002
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11735
provides: depth-limits
consumes: path-builtins, inspection-builtins, ordering-builtins, conversion-builtins, collection-builtins, value-operators, value-order, jq -c
instructions: |
  Operations succeed at a depth of 10000 and fail beyond it, with the corpus behavior for each: parsing (`Exceeds depth limit for parsing`), printing (the `<skipped: too deep>` marker), paths (`Path too deep`), containment, object merge, equality and ordering comparison.
  
  No case may crash the interpreter or time out.
  
  Corpus slice seed: `range\((9999|1000[01])\)`.
acceptance: yes
depends: lib-order, lib-transform, lib-convert
state: pending

## story 34: Provide SQL-style operators and builtin discovery.
id: lib-sql
summary: Provide SQL-style operators and builtin discovery.
type: service
kind: capability
phase: 2
block: 19
implements: FEATURE-SqlBuiltins.md
covers: LIB-010
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 11632
provides: sql-builtins
consumes: builtin-registry, math-builtins, ordering-builtins, collection-builtins, string-builtins, regex-builtins, date-builtins, stream-builtins, io-builtins, jq -c
instructions: |
  Implement `INDEX/1,2`, `JOIN/2,3,4` and `IN/1,2` from `sources/builtin.jq`. `builtins` returns every public `name/arity` in the registry, omitting names that start with `_`.
  
  Corpus slice seed: `^(INDEX|JOIN|IN\(|builtins)|\|IN\(range|builtins\[\]`.
acceptance: yes
depends: lib-math, lib-order, lib-transform, lib-strings, lib-regex, lib-dates, lib-stream, lib-io
state: pending

## story 35: Verify combined core-language behavior that single-construct slices could not run.
id: integration-language
summary: Verify combined core-language behavior that single-construct slices could not run.
type: feature
kind: integration
phase: 3
block: 20
implements: FEATURE-LanguageIntegration.md
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 13773
provides: language-integration
consumes: alternative-destructuring, assignment-operators, collection-builtins, ordering-builtins, string-builtins, sql-builtins, numeric-fidelity, depth-limits, module-directives, jq -c
instructions: Assemble and repair the seams between core constructs. Run bounded corpus slices by syntax, one criterion each, for example `reduce`, `foreach`, `def `, ` as \$`, `label \$`, `try `, `//`, `path\(`, `\|=` and `nan`. These include the cases earlier slices left out. Never run the corpus unfiltered.
acceptance: yes
depends: bind-alternatives, module-syntax, lib-sql, num-fidelity, num-limits
state: pending

## story 36: Verify combined builtin behavior that single-family slices could not run.
id: integration-library
summary: Verify combined builtin behavior that single-family slices could not run.
type: feature
kind: integration
phase: 3
block: 21
implements: FEATURE-LibraryIntegration.md
accepts: st-001
context: ARCHITECTURE_compact.md
stack: python.md
stack_mode: consumer
size: 14867
provides: library-integration
consumes: sql-builtins, numeric-fidelity, depth-limits, language-integration, jq -c
instructions: Assemble and repair interactions among builtin families. Run bounded corpus slices by builtin syntax, one criterion each, for example `map`, `select`, `length`, `contains`, `tostring|tojson`, `keys`, `add`, `range`, `\.\[`, `\{` and `builtins`. Never run the corpus unfiltered.
acceptance: yes
depends: integration-language
state: pending

## story 37: Prove the whole interpreter passes the supplied suite and document its use.
id:           conformance-suite
summary:      Prove the whole interpreter passes the supplied suite and document its use.
type:         feature
kind:         integration
phase:        3
block:        22
implements:   VERIFICATION.md
covers:       CONF-001
accepts:      st-001
instructions: |
  Deliver a concise `README.md` covering the stdin/stdout interface, the exit codes and `sh sources/full_test.sh`. Fix any remaining failure in the interpreter, never in `sources/`.

  One criterion declares `Suite: full`, runs `sh sources/full_test.sh`, prints the captured stdout and stderr, and asserts only that the exit status is 0.
stack:        common.md, python.md
stack_mode:   consumer
size:         9790
consumes:     conformance-harness, language-integration, library-integration, jq -c
depends:      foundation, cli-run, lexer, parser, static-checks, eval-core, cli-errors, module-syntax, eval-operators, eval-construct, eval-index, eval-compare, ctrl-if, bind-variables, ctrl-error, bind-alternatives, bind-functions, ctrl-reduce, ctrl-generators, lib-math, lib-inspect, path-query, path-assign, lib-convert, lib-order, lib-transform, lib-strings, lib-regex, lib-dates, lib-stream, lib-io, lib-sql, num-fidelity, num-limits, integration-language, integration-library
acceptance:   yes
state:        pending
