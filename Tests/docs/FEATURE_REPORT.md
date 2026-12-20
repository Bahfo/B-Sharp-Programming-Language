<!-- Snapshot generated 2026-12-20 by `python Tests/run.py coverage --slow` / `python Tests/run.py bench`. Regenerate; do not edit by hand. Live copies: Tests/reports/. -->

# B# test report

Generated 2026-12-20T14:59:43+00:00 for selection `Tests -m not benchmark --bsharp-codecov` (199.4 s).

## Tests

| total | passed | failed | errors | skipped | xfailed (known defects) | xpassed |
|---:|---:|---:|---:|---:|---:|---:|
| 2500 | 2498 | 0 | 0 | 2 | 0 | 0 |

## Features

90 features inventoried; 90 have tests in this selection, 0 do not.

| classification | features |
|---|---:|
| fully tested | 85 |
| partially tested | 1 |
| not implemented | 3 |
| not applicable | 1 |

Implementation line coverage: **87.7%** (see code_coverage.md).

"fully tested" = implemented, all tagged tests passed, at least 5 tests. It is a statement about the tests in this repository, not a proof of correctness.

## Feature coverage

| id | title | status | classification | pass | fail | xfail | skip |
|---|---|---|---|---:|---:|---:|---:|
| LEX.int | Integer literals (default Integer) | implemented | fully tested | 11 | 0 | 0 | 0 |
| LEX.float | Float literals incl. scientific notation | implemented | fully tested | 12 | 0 | 0 | 0 |
| LEX.string | Float-quoted strings and escapes | implemented | fully tested | 19 | 0 | 0 | 0 |
| LEX.char | Single-quoted character literals | implemented | fully tested | 14 | 0 | 0 | 0 |
| LEX.ident | Identifiers, keywords, type keywords | implemented | fully tested | 75 | 0 | 0 | 0 |
| LEX.operators | Operators and punctuation | implemented | fully tested | 42 | 0 | 0 | 0 |
| LEX.comments | Line and block comments | implemented | fully tested | 11 | 0 | 0 | 0 |
| LEX.layout | Whitespace, newlines, semicolons, CR | implemented | fully tested | 8 | 0 | 0 | 0 |
| LEX.positions | Token source positions | implemented | fully tested | 12 | 0 | 0 | 0 |
| LEX.errors | Lexical errors (illegal char, unterminated) | implemented | fully tested | 56 | 0 | 0 | 0 |
| LEX.macros | Caller macro and preprocessor tokens | implemented | fully tested | 26 | 0 | 0 | 0 |
| LEX.ellipsis | '...' ellipsis token | implemented | fully tested | 8 | 0 | 0 | 0 |
| PAR.precedence | Operator precedence and associativity | implemented | fully tested | 25 | 0 | 0 | 0 |
| PAR.unary | Unary +, -, not | implemented | fully tested | 29 | 0 | 0 | 0 |
| PAR.literals | Literal atoms, lists, tuples, grouping | implemented | fully tested | 36 | 0 | 0 | 0 |
| PAR.decl | var/const declarations, multi-declare, chains | implemented | fully tested | 26 | 0 | 0 | 0 |
| PAR.types | Type annotations incl. arrays and tuple specs | implemented | fully tested | 28 | 0 | 0 | 0 |
| PAR.fn | Function definitions (fn/function, defaults, return type) | implemented | fully tested | 30 | 0 | 0 | 0 |
| PAR.variadic | Variadic parameters (name... / name... : T), name-only params, call spread xs... | implemented | fully tested | 9 | 0 | 0 | 0 |
| PAR.call | Calls, named arguments | implemented | fully tested | 23 | 0 | 0 | 0 |
| PAR.postfix | Index, slice, property, method suffixes | implemented | fully tested | 28 | 0 | 0 | 0 |
| PAR.control | if/elif/else, while, do-while, for, jumps | implemented | fully tested | 49 | 0 | 0 | 0 |
| PAR.try | try/catch syntax | implemented | fully tested | 19 | 0 | 0 | 0 |
| PAR.using | using statement and path resolution | implemented | fully tested | 38 | 0 | 0 | 0 |
| PAR.struct | struct definitions | implemented | fully tested | 11 | 0 | 0 | 0 |
| PAR.container | container definitions and placement rule | implemented | fully tested | 15 | 0 | 0 | 0 |
| PAR.cast | Contextual cast(value, Type) | implemented | fully tested | 8 | 0 | 0 | 0 |
| PAR.separators | Statement separators and edge rules | implemented | fully tested | 12 | 0 | 0 | 0 |
| PAR.errors | Syntax errors, EOF, malformed input | implemented | fully tested | 140 | 0 | 0 | 0 |
| PAR.depth | Nesting depth limit (SYN033) | implemented | fully tested | 11 | 0 | 0 | 0 |
| PAR.ifver | [#ifver] OS-conditional blocks | implemented | fully tested | 16 | 0 | 0 | 0 |
| PAR.ifdef | [#ifdef]/[#ifndef]/[#else]/[#define] and -D NAME | implemented | fully tested | 47 | 0 | 0 | 0 |
| TYP.table | Type table: Integer i64, Float double, i1, ptr | implemented | fully tested | 22 | 0 | 0 | 0 |
| TYP.promotion | Numeric promotion rules | implemented | partially tested | 3 | 0 | 0 | 0 |
| TYP.ranges | 64-bit Integer range, wrap/fit helpers | implemented | fully tested | 14 | 0 | 0 | 0 |
| TYP.annotations | Strict annotations | implemented | fully tested | 49 | 0 | 0 | 0 |
| TYP.removed | Removed type names and suffixes report SYN107/SYN108 | implemented | fully tested | 36 | 0 | 0 | 0 |
| TYP.arrays | Typed arrays (T[], T[][]) | implemented | fully tested | 38 | 0 | 0 | 0 |
| TYP.tuples | Tuple type specs | implemented | fully tested | 20 | 0 | 0 | 0 |
| TYP.special | Empty, NaN, Inf, Bool, Char, String, Function | implemented | fully tested | 13 | 0 | 0 | 0 |
| TYP.cast | Explicit conversions (cast) | implemented | fully tested | 51 | 0 | 0 | 0 |
| SEM.scope | Scope rules (if leaks; loops/functions don't) | implemented | fully tested | 22 | 0 | 0 | 0 |
| SEM.names | Undefined names, redefinition, shadowing | implemented | fully tested | 16 | 0 | 0 | 0 |
| SEM.const | const restrictions | implemented | fully tested | 13 | 0 | 0 | 0 |
| SEM.functions | First-class functions, closures | implemented | fully tested | 15 | 0 | 0 | 0 |
| SEM.enforce | !pragma enforce mandatory annotations | implemented | fully tested | 28 | 0 | 0 | 0 |
| RUN.int_arith | Checked integer arithmetic | implemented | fully tested | 48 | 0 | 0 | 0 |
| RUN.float_arith | Float arithmetic and overflow | implemented | fully tested | 30 | 0 | 0 | 0 |
| RUN.div | / (true), % (int div), ~ (remainder), zero checks | implemented | fully tested | 24 | 0 | 0 | 0 |
| RUN.power | ^ exponentiation | implemented | fully tested | 25 | 0 | 0 | 0 |
| RUN.compare | Comparison domains | implemented | fully tested | 78 | 0 | 0 | 0 |
| RUN.truthiness | Truthiness and not | implemented | fully tested | 39 | 0 | 0 | 0 |
| RUN.logic | and/or short-circuit (Bool operands) | implemented | fully tested | 14 | 0 | 0 | 0 |
| RUN.strings | String/Char operations | implemented | fully tested | 42 | 0 | 0 | 0 |
| RUN.lists | Lists: index, slice, methods, auto-grow | implemented | fully tested | 77 | 0 | 0 | 0 |
| RUN.tuples | Tuples: index, slice, immutability | implemented | fully tested | 21 | 0 | 0 | 0 |
| RUN.props | .length/.size/.type properties | implemented | fully tested | 22 | 0 | 0 | 0 |
| RUN.increment | ++ / -- (prefix and postfix) | implemented | fully tested | 17 | 0 | 0 | 0 |
| RUN.control | Executing if/while/do/for, break/continue | implemented | fully tested | 29 | 0 | 0 | 0 |
| RUN.functions | Calls, defaults, named args, returns, recursion | implemented | fully tested | 47 | 0 | 0 | 0 |
| RUN.variadic | Variadic binding (List / T[]), name-only params, spread expansion | implemented | fully tested | 58 | 0 | 0 | 0 |
| RUN.structs | Struct definition, construction, fields | implemented | fully tested | 40 | 0 | 0 | 0 |
| RUN.containers | Containers, ::, self | implemented | fully tested | 34 | 0 | 0 | 0 |
| RUN.try | try/catch, error classes, error properties | implemented | fully tested | 30 | 0 | 0 | 0 |
| RUN.copy | Copy semantics of collections and structs | implemented | fully tested | 23 | 0 | 0 | 0 |
| RUN.imports | Module loading, selective/circular/idempotent imports | implemented | fully tested | 38 | 0 | 0 | 0 |
| RUN.precision | !pragma precision | implemented | fully tested | 31 | 0 | 0 | 0 |
| RUN.limits | Call-depth and nesting guards (RUN007, RUN151) | implemented | fully tested | 18 | 0 | 0 | 0 |
| RUN.warnings | Unreachable-code warning (WRN001) | implemented | fully tested | 11 | 0 | 0 | 0 |
| BI.write | __write / __writeln | implemented | fully tested | 17 | 0 | 0 | 0 |
| BI.format | __format | implemented | fully tested | 16 | 0 | 0 | 0 |
| BI.read | __read / __readln | implemented | fully tested | 9 | 0 | 0 | 0 |
| BI.is | __is_<Type> predicates | implemented | fully tested | 91 | 0 | 0 | 0 |
| BI.to | __to_Integer / __to_Float / __to_String | implemented | fully tested | 31 | 0 | 0 | 0 |
| BI.time | __time__ | implemented | fully tested | 7 | 0 | 0 | 0 |
| BI.protocol | Builtins as values (==, operators, Function) | implemented | fully tested | 18 | 0 | 0 | 0 |
| ERR.catalog | Error catalog integrity | implemented | fully tested | 433 | 0 | 0 | 0 |
| ERR.render | Diagnostic rendering | implemented | fully tested | 18 | 0 | 0 | 0 |
| STD.stdio | StdIO/stdi.bsharp print | implemented | fully tested | 11 | 0 | 0 | 0 |
| STD.math | StdMath/math.bsharp constants | implemented | fully tested | 9 | 0 | 0 | 0 |
| STD.empty_modules | istream/ostream/stdo, StdNet (empty) | not_implemented | not implemented | 4 | 0 | 0 | 0 |
| CLI.run | bsharp [run] <file> | implemented | fully tested | 41 | 0 | 0 | 0 |
| CLI.options | -m/--measure, -h/--help, argument errors | implemented | fully tested | 21 | 0 | 0 | 0 |
| CLI.errors | File errors, exit codes, stderr diagnostics | implemented | fully tested | 29 | 0 | 0 | 0 |
| CLI.repl | Interactive REPL | implemented | fully tested | 41 | 0 | 0 | 0 |
| CLI.build | bsharp build (compilation command) | not_implemented | not implemented | 3 | 0 | 0 | 0 |
| COMP.backend | Compiler / code-generation backend (LLVM, D, C++) | not_implemented | not implemented | 5 | 0 | 0 | 1 |
| SDK.templates | bsharp init project templates | implemented | fully tested | 7 | 0 | 0 | 0 |
| SDK.build | Building and running the D SDK shell | env_limited | not applicable | 0 | 0 | 0 | 1 |
| PLG.vscode | VSCode TextMate grammar and snippets | implemented | fully tested | 6 | 0 | 0 | 0 |
