# B# Language — Test Coverage Report

**Audit commit:** `22089c3` (branch `main`)
**Date:** 2026-11-13
**Scope:** coverage added by this audit, plus a feature-by-feature map of what is
and is not covered.

---

## 1. Summary

| Metric | Value |
|---|---|
| Audit test modules | 6 |
| Audit test cases | **156 passed** + 3 expected failures |
| Audit subtests | **455 passed** |
| Audit support modules | 3 (`_harness`, `_leak_worker`, `_batch`) |
| Large realistic fixtures | 6 (305–467 meaningful lines each) |
| Invalid-program fixtures | 22 (one per distinct parse diagnostic) |
| Defect reproduction fixtures | 3 |
| Golden stdout snapshots | 6 (+ empty `.stderr` counterparts) |
| Curated out-of-process leak probes | 57 |
| Seeded fuzz programs | 900 (3 × 300) |
| Pre-existing project tests retained unchanged | 971 |

The audit suite is **additive**: the combined run is exactly
`971 + 156 = 1127` passing tests, with 3 expected failures.

---

## 2. Test module inventory

### `Tests/audit/test_invalid_programs.py` — 24 tests / 121 subtests

Drives a table of invalid programs through the real front end and asserts
`error.error_code` **and** the error class. Also covers import diagnostics.

- ~120 invalid programs across lexer, parser, validator, runtime, structs,
  containers and modules.
- Import-specific cases: missing file, unknown symbol, circular import,
  shadowing.
- Includes a few "looks invalid but is valid" controls so the table cannot
  drift into over-rejection.

### `Tests/audit/test_valid_programs.py` — 30 tests / 110 subtests

Table-driven valid programs with exact `repr()` expectations. Groups include
numeric types, strings, operators, control flow, functions, structs, containers,
collections, builtins, pragmas, modules and error handling. Also hosts
`TestCopySemantics` (list/array/tuple copy vs struct reference).

### `Tests/audit/test_python_exception_leakage.py` — 13 tests (3 xfail) / 18 subtests

Two layers:

1. **Leak gate** — 57 curated probes executed out-of-process via
   `_leak_worker.py`/`_batch.py` with a timeout. Any escaping Python exception
   fails the gate. Known-leak inputs are excluded from the generic gate and
   pinned individually, so the gate stays green while *new* leaks fail loudly.
2. **Known-leak characterization** — LEAK-1 (`[#ifdef]`), LEAK-2 (`...`),
   LEAK-3 (builtin operators). Each defect has a passing characterization test
   and a correctness contract marked `@expectedFailure`.

`TestBuiltinFunctionLeakage` individually verifies all 17 operator forms and the
operand-order asymmetry, plus an end-to-end CLI traceback check.

### `Tests/audit/test_semantics_characterization.py` — 47 tests / 28 subtests

Freezes surprising-but-current behaviour so fixes are visible changes:

| Class | Findings pinned |
|---|---|
| `TestComparisonSemantics` | SEM-1 (silent `false`), struct/error self-inequality, `is` alias |
| `TestTruthinessAndNegation` | SEM-2 (collections falsy), SEM-3 (`not` requires Bool) |
| `TestNumericSemantics` | suffixes, LEX002 on `5.0.type` (SEM-9), truncation, precision, wraparound, NaN/Inf, annotation invariance |
| `TestStructTypeAnnotations` | SEM-6 (struct annotation rejection) |
| `TestListArithmeticAsymmetry` | SEM-7 |
| `TestListTypeHoles` | SEM-8 (`none`/sparse writes, typed rejection, growth limit) |
| `TestBuiltinSurface` | SEM-10 (`__is_*` gaps, `Function` assignment) |
| `TestCallerMacroSemantics` | SEM-12 (macro name not validated) |
| `TestScopeSemantics` | SEM-4 (`if` blocks do not scope while loops do), closures |
| `TestUnsupportedSyntax` | UNSUP-1..5, `function` alias, `pass` |
| `TestPreprocessorSurface` | `ifver`, SEM-13 (missing `endif`), UNSUP-6 |

### `Tests/audit/test_stress_and_fuzz.py` — 22 tests

Bounded, deterministic, out-of-process. See `STRESS_TEST_REPORT.md`.
Classes: depth limits, width limits, numeric extremes, deterministic fuzz
(expression/statement/mutation), runtime guards, execution limits.

### `Tests/audit/test_large_programs.py` — 20 tests / 178 subtests

Fixture-driven:

- shape checks (≥300 meaningful lines, all six categories present);
- golden stdout comparison, exit 0, empty stderr, no traceback, final `done`
  marker, minimum output volume;
- the 55 recoverable cases inside fixture 06, including ordering, expected
  diagnostic type and no-leak assertion;
- the 22 invalid fixtures, by code, class and CLI exit-code phase;
- the 3 defect fixtures.

---

## 3. Fixture inventory

### 3.1 Large realistic programs (≥300 meaningful lines)

"Meaningful lines" excludes blanks and lines whose first non-space characters
are `//`. Each fixture is executed by the real CLI and its **complete stdout**
is compared byte-for-byte with `fixtures/expected/<name>.stdout`.

| Fixture | Total / meaningful | Output lines | Coverage focus |
|---|---:|---:|---|
| `01_data_processing.bsharp` | 345 / **305** | 53 | Structs, container constants, lists, string building, filtering, sorting, aggregation, try/catch over a record set |
| `02_algorithms.bsharp` | 515 / **467** | 79 | Recursion, iteration, searching, five sorting strategies, string algorithms, matrix arithmetic, integer/word manipulation |
| `03_state_and_control_flow.bsharp` | 421 / **373** | 114 | Nested loops, `break`/`continue`, `do-while`, `while-then`, `for-then`, state machines, struct mutation, try/catch inside loops |
| `04_application_simulation.bsharp` | 485 / **428** | 73 | Bank + inventory + dispatcher sharing an event log; lists of structs, status codes, guarded mutation, nested conditionals |
| `05_numerical_workload.bsharp` | 414 / **369** | 68 | Statistics, root finding, numerical integration, series, linear regression, deterministic Monte Carlo, matrix algebra, fixed-width int / float32 |
| `06_invalid_workloads.bsharp` | 409 / **328** | 67 | 55 recoverable runtime failures spanning arithmetic, variables, collections, functions, builtins, structs, containers, then proves recovery |

All six exit 0, write nothing to `stderr`, and end with the marker `done`.

### 3.2 Invalid-program fixtures (22)

Each must produce the declared diagnostic. `manifest.json` is the machine-
readable expectation table; the test cross-checks the manifest against the files
on disk so a fixture cannot be silently added or dropped.

| Fixture | Code | Class | Stage |
|---|---|---|---|
| `01_bad_character` | LEX001 | IllegalCharacterError | parse |
| `02_double_decimal` | LEX002 | DoubleFloatingAssignedError | parse |
| `03_unterminated_string` | SYN003 | B_SharpSyntaxError | parse |
| `04_missing_expression` | SYN007 | B_SharpSyntaxError | parse |
| `05_unclosed_paren` | SYN006 | B_SharpSyntaxError | parse |
| `06_unclosed_list` | SYN023 | B_SharpSyntaxError | parse |
| `07_unclosed_block` | SYN036 | B_SharpSyntaxError | parse |
| `08_bad_function_header` | SYN058 | B_SharpSyntaxError | parse |
| `09_bad_for_header` | SYN049 | B_SharpSyntaxError | parse |
| `10_bad_do_while` | SYN044 | B_SharpSyntaxError | parse |
| `11_missing_catch` | SYN032 | B_SharpSyntaxError | parse |
| `12_unknown_error_type` | SYN029 | B_SharpSyntaxError | parse |
| `13_bad_pragma_value` | SYN078 | B_SharpSyntaxError | parse |
| `14_unknown_pragma` | SYN080 | B_SharpSyntaxError | parse |
| `15_late_macro` | SYN069 | B_SharpSyntaxError | parse |
| `16_container_in_function` | SYN088 | B_SharpSyntaxError | parse |
| `17_duplicate_parameter` | SYN062 | B_SharpSyntaxError | parse |
| `18_shadowing_parameter` | SHD001 | ShadowingError | parse |
| `19_trailing_comma_parameter` | SYN063 | B_SharpSyntaxError | parse |
| `20_missing_return` | RUN028 | B_SharpSyntaxError | runtime |
| `21_self_path` | SYN091 | B_SharpSyntaxError | parse |
| `22_assign_self` | SYN092 | B_SharpSyntaxError | parse |

CLI exit-code contract: parse-stage → **2**, runtime-stage → **1**, and no
fixture may print a Python traceback.

### 3.3 Defect reproduction fixtures (3)

| Fixture | Pins |
|---|---|
| `defects/01_ifdef_crashes_parser.bsharp` | LEAK-1 (`AttributeError`, stdout `Hi`) |
| `defects/02_ellipsis_never_lexes.bsharp` | LEAK-2 (`DOTDOT` + `DOT`) |
| `defects/03_while_then_single_statement.bsharp` | SEM-11 (`counter=110`) |

---

## 4. Feature coverage matrix

Legend: **Direct** = dedicated assertion; **Fixture** = exercised inside a
large program with golden output; **Probed** = manually verified during the
audit but not pinned by a suite test; **Gap** = not covered.

| Area | Coverage | Evidence |
|---|---|---|
| Illegal characters, unterminated string, bad escapes | Direct | `test_invalid_programs`, `TestUnsupportedSyntax` |
| Numeric literals, suffixes (`b/s/i/l/f/d`) | Direct | `TestNumericSemantics::test_suffix_to_type_mapping` |
| Scientific notation (`1e5`, `2.5E-3`) | Probed | Manual: returns `100000.0` / `0.0025` |
| String escapes (`\n`, `\t`, `\r`, `\"`, `\\`, `\uXXXX`) | Probed | Manual: all accepted; `\0`/`\z` → SYN002 |
| Char literals and length validation | Direct | `test_invalid_programs` (SYN082) |
| Comments (line) | Fixture | Every fixture header |
| Block comments | Probed | Manual success/unterminated (SYN004) |
| Ellipsis lexing | Direct | LEAK-2 tests |
| Operator precedence / associativity | Direct | `test_valid_programs`, `TestNumericSemantics` |
| Short-circuit `and`/`or` | Direct | `test_valid_programs` |
| Comparison silence for mismatched types | Direct | `TestComparisonSemantics` |
| `is` operator | Direct | `TestComparisonSemantics` |
| Truthiness + `not` | Direct | `TestTruthinessAndNegation` |
| Integer truncating `%` / `~` | Direct | `TestNumericSemantics` |
| Fixed-width overflow | Direct | `TestNumericSemantics` |
| NaN / Infinity | Direct | `TestNumericSemantics` |
| Precision pragma | Direct | `TestNumericSemantics` |
| Narrowing rejection / no implicit widening | Direct | `TestNumericSemantics`, `test_valid_programs` |
| `var` / `const` semantics | Direct | `test_valid_programs`, `test_invalid_programs` |
| Tuple unpacking and arity | Direct | `test_valid_programs`, `test_invalid_programs` |
| `if` / `elif` / `else` | Direct + Fixture | `TestScopeSemantics`, fixtures 01–05 |
| `while` (braced) | Fixture | Fixture 03 |
| `while … then` | Direct | SEM-11 test |
| `do { } while (…)` | Fixture | Fixture 03 |
| `for` (C-style) + scoping | Direct | `TestScopeSemantics` |
| `break` / `continue` | Direct + Fixture | `test_invalid_programs`, fixture 03 |
| `pass` | Direct | `TestUnsupportedSyntax` |
| `for-in`, `switch`, ternary, lambda, `in` | Direct (rejected) | `TestUnsupportedSyntax` |
| Functions, params, defaults | Direct | `test_valid_programs` |
| Named arguments / arity errors | Direct | `test_valid_programs`, `test_invalid_programs` |
| Recursion depth guard | Direct | `TestRuntimeGuards`, `test_invalid_programs` |
| Closures (capture by reference, survival) | Direct | `TestScopeSemantics` |
| `return` rules | Direct | `test_invalid_programs` |
| `function` alias | Direct | `TestUnsupportedSyntax` |
| Struct defaults / positional / named | Direct + Fixture | `test_valid_programs`, fixtures 01–05 |
| Struct field mutation / temporary / definition | Direct | `test_invalid_programs` |
| Struct copy/reference asymmetry | Direct | `TestCopySemantics` |
| Struct equality (never equal) | Direct | `TestComparisonSemantics` |
| Struct annotations rejected | Direct | `TestStructTypeAnnotations` |
| Container constants / `::` | Direct + Fixture | `test_valid_programs`, fixtures 01–05 |
| Container placement / arithmetic / call / self | Direct | `test_invalid_programs`, `test_valid_programs` |
| List/Array/Tuple literals and indexing | Direct | `test_valid_programs` |
| Slices | Direct | `test_valid_programs` |
| `push` / `delete` / `drop` / `swap` / `append` | Direct | `test_valid_programs`, `test_invalid_programs` |
| Growth limit | Direct | `TestListTypeHoles` |
| List arithmetic asymmetry | Direct | `TestListArithmeticAsymmetry` |
| List copy-on-assign / parameter | Direct | `TestCopySemantics` |
| Untyped `none` / sparse holes | Direct | `TestListTypeHoles` |
| Typed array rejection / defaults | Direct | `TestListTypeHoles` |
| `try`/`catch`, error types, nesting | Direct + Fixture | `test_valid_programs`, fixture 06 |
| Error instance surface (`code` RUN009, details) | Direct | `test_large_programs` |
| `__writeln` / `__write` | Fixture | All fixtures |
| Conversions (`__to_*`, `cast`) | Direct | `test_invalid_programs`, `TestBuiltinSurface` |
| `__format` (lenient) | Direct | `TestBuiltinSurface` |
| `__time__` arity | Direct | `test_invalid_programs` |
| `__is_*` family | Direct | `TestBuiltinSurface` |
| Pragma `precision` / `enforce` / `default` | Direct | `TestCallerMacroSemantics`, `TestNumericSemantics` |
| Macro-name non-validation | Direct | `TestCallerMacroSemantics` |
| `[#ifver]` / `[#endif]` | Direct | `TestPreprocessorSurface` |
| `[#ifdef]` (defect) | Direct | LEAK-1 tests |
| `[#define]` (unsupported) | Direct | `TestPreprocessorSurface` |
| Module import errors | Direct | `test_invalid_programs` |
| CLI exit codes / stream choice | Direct | `test_large_programs` |
| CLI ANSI colour / `--measure` / `run` / REPL | Probed | Manual; see `COMPREHENSIVE_AUDIT_REPORT.md` §7 |
| Byte-for-byte golden output | Direct | `test_large_programs` |
| Depth / width / fuzz / guards | Direct | `test_stress_and_fuzz` |

---

## 5. Assertion strategy

The audit deliberately avoids "green by construction":

1. **Verified expectations only.** Every expected error code and every
   `repr()` value in the tables was observed by executing the program first.
   A guess that turned out wrong was corrected, not forced (e.g. the `swap`
   signature, `e.code` raising `RUN009`, `[0]` being falsy, `struct` field
   defaults).
2. **Correctness vs. characterization is explicit.** A defect gets:
   - a passing characterization test (current behaviour, exact), and
   - an `@expectedFailure` correctness test (desired behaviour).
   This keeps the suite green while making any fix a deliberate test update.
3. **No weakening of existing tests.** No pre-existing test was modified,
   skipped, deleted or had an expectation relaxed.
4. **No dependency on Python internals for user-visible contracts.** Tests
   assert on B# diagnostics/values; host exceptions are only asserted in the
   leak tests, where the traceback *is* the defect.
5. **Out-of-process isolation** for anything that could hang or crash.

---

## 6. Remaining coverage gaps

These are known and intentional; listing them prevents the green suite from
being mistaken for complete coverage.

| Gap | Why it remains |
|---|---|
| Successful `using` imports / selective imports | Module *loading* success paths are only exercised indirectly; the audit focused on diagnostics |
| Threading and async | Documented, but no executable runtime was found to test |
| Non-Python backends | None exist in this tree |
| Raw strings, hex/binary literals, bitwise `&`/`\|`/`<<`/`>>` | Confirmed unsupported (`SYN034`/`LEX001`); not pinned in the suite |
| `\0` and other escape completions | `\0`/`\z` rejected with SYN002 (probed); no suite test |
| `!remember` / `!allow` distinct semantics | Only pass-through of *directives* verified; no distinct behaviour exists to test |
| Interactive REPL commands | Only EOF/banner/exit verified |
| `--measure` output format and ANSI colour | Verified manually; not pinned because exact text is presentation-sensitive |
| Windows-specific `__NT_KERNEL` behaviour | Only the "wrong platform → else branch" path is tested |
| Memory exhaustion / GC pressure | Not tested; a 1M-element growth limit exists but OOM behaviour is undefined |
| Very large programs (>500 lines) | Largest fixture is 467 meaningful lines |
| Concurrency / parallel interpreter instances | Out of scope for a tree-walking single-threaded audit |
| Fuzz coverage of the preprocessor | Fuzz alphabet excludes `[#…]` and `!…` directives |

Gaps are candidates for future work, not evidence of defects.

---

## 7. How to run and extend

```bash
# Added audit suite
python -m pytest Tests/audit/ -q

# Only the leak gate
python -m pytest Tests/audit/test_python_exception_leakage.py -q

# Only fixtures
python -m pytest Tests/audit/test_large_programs.py -q

# Everything
python -m pytest Tests/ --ignore=Tests/fuzz -q
```

To add a fixture:

1. Drop the `.bsharp` file in `Tests/audit/fixtures/`.
2. For a large valid program, regenerate its golden snapshot:
   `python3 bsharp.py <fixture> > Tests/audit/fixtures/expected/<name>.stdout`
   and add the name to `LARGE_FIXTURES`.
3. For an invalid program, add it under `invalid/` and append an entry to
   `manifest.json` with the verified `code`, `class` and `stage`.
4. Re-run `python -m pytest Tests/audit/test_large_programs.py -q`.

Never add an expectation before observing it.