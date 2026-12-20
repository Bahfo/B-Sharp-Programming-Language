# Feature Specification: Comparison domains, truthiness, checked integer arithmetic, preprocessor balance, and CLI diagnostics

Status: Approved
Owner approval: 2026-11-13, owner decisions collected during the audit-remediation
session (SEM-5 = "keep asymmetry, document only"; SEM-14 = "raise MTH001 on
overflow"; SEM-1 = "ordering raises; structural struct equality"). The remaining
items (LEAK-3, SEM-2, SEM-3, SEM-13, CLI-1) are defect fixes whose target
behaviour is stated explicitly in the original request.

## Problem and objective

The audit (`audit/COMPREHENSIVE_AUDIT_REPORT.md`) confirmed eight defects that
must be remediated in one change set:

| ID | Defect | Target |
|---|---|---|
| LEAK-3 | Every operator on a builtin function raises a host `AttributeError` | B# diagnostic / defined result |
| SEM-1 | Cross-domain comparisons silently answer `false`/`true` | `ComparisonError` |
| SEM-2 | Lists, tuples and structs are always falsy | truthiness follows contents |
| SEM-3 | `not` requires a `Bool` while `if` accepts any truthiness | `not` accepts any truthiness |
| SEM-5 | Copy semantics are asymmetric between collections and structs | documented, unchanged |
| SEM-13 | `[#ifver]` without `[#endif]` is silently accepted | `SYN093` |
| SEM-14 | Integer arithmetic wraps silently | `MTH001` |
| CLI-1 | Diagnostics are printed to stdout | stderr |

The objective is a predictable, self-consistent comparison and arithmetic
contract, no host exception leakage, and Unix-conventional diagnostic streams.

## Scope

### Included

- Comparison-domain enforcement for `==`, `!=`, `<`, `>`, `<=`, `>=`, `is`.
- Structural, cycle-safe equality for structs; identity equality for functions,
  builtin functions and caught errors.
- Truthiness for lists, tuples and structs; `not` unified with `if` truthiness.
- The operator protocol for `BuiltinFunction` (LEAK-3).
- Checked integer arithmetic and integer literals (MTH001).
- `SYN093` for an unterminated `[#ifver]` block.
- Diagnostics (and CLI usage errors) written to stderr.
- Documentation of the accepted collection/struct copy asymmetry (SEM-5).

### Explicitly excluded

- SEM-7, SEM-8, SEM-10, SEM-11, SEM-12 (explain only; no behaviour change).
- LEAK-1 (`[#ifdef]`) and LEAK-2 (`...` lexing) — not in this request.
- Any grammar change, dependency change, CI change, or baseline rewrite that is
  not a direct consequence of the rules below.
- Explicit conversions (`cast`) keep their documented truncating/wrapping
  semantics: an explicit narrowing request is not an overflow.
- Float semantics (IEEE rounding, infinity, NaN) are unchanged.

## Existing behavior

Verified on commit `22089c3` (probe script output reproduced in the change
record):

| Expression | Current result | Current source |
|---|---|---|
| `[1] == 1` | `false` | `Value.is_equal` default (`instances.py:79`) |
| `1 < "a"` | `false` | `Value.less_than` default |
| `none == 1` | `false` | `Empty.is_equal` |
| `f == 1` (f a function) | `false` | `Function.is_equal` |
| `a == a` (a a struct) | `false` | `StructInstance` inherits the defaults |
| `e == e` (e a caught error) | `false` | `ErrorInstance` inherits the defaults |
| `if ([1]) then 1 else 2` | `2` | `Value.true_` default (`instances.py:109`) |
| `if ((1, 2)) then 1 else 2` | `2` | `Value.true_` default |
| `not 0` | `RUN099` | `Value.not_` default (`instances.py:103`) |
| `__writeln == __writeln` | host `AttributeError` | `BuiltinFunction` has no operator methods (`builtins.py:8`) |
| `9223372036854775807 + 1` | `-9223372036854775808` | `NumericValue._finish` wraps (`instances.py:247`) |
| `2 ^ 63` | `-9223372036854775808` | `NumericValue.power` modular power |
| `10 ^ 400` | `0` | modular power |
| `var i = 127b` / `i++` | `-128` | `visit_IncrementNode` + `NumericValue.__init__` |
| `var x = 9223372036854775808` | `-9223372036854775808` | `NumericValue.__init__` wraps |
| `[#ifver] __GNU_LINUX` (no `[#endif]`) | accepted, `None` | `Parser._check_version` (`parser.py:277`) |
| `bsharp.py bad.bsharp` | diagnostic on stdout | `bsharp.py:78` (`print(error)`) |

## Proposed behavior

### R1 — Comparison domains (SEM-1)

Every value belongs to exactly one comparison domain:

| Domain | Members | `==` / `!=` / `is` | `<` `>` `<=` `>=` |
|---|---|---|---|
| numeric | `Integer` `Float` `Bool` `NaN` `Inf` (0.2.0; was also `Short` `Single` `Long` `Double`) | defined | defined |
| text | `String` | defined | defined (lexicographic) |
| char | `Char` | defined | defined (code point) |
| empty | `Empty` (`none`) | defined (identity of the null value) | rejected |
| list | `List`, `Array` | defined (element-wise, structural) | rejected |
| tuple | `Tuple` | defined (element-wise, structural) | rejected |
| struct | `StructInstance` | defined (field-wise, structural, cycle-safe) | rejected |
| callable | `Function`, `BuiltinFunction` | defined (identity) | rejected |
| error | `ErrorInstance` | defined (identity) | rejected |

Rules:

- R1.1 Comparing two values from **different** domains raises
  `ComparisonError` (`CMP004`).
- R1.2 Ordering (`<`, `>`, `<=`, `>=`) is **rejected** for every domain except
  numeric, text and char. Ordering inside one domain still raises `CMP004`.
- R1.3 `Bool` stays in the numeric domain: `1 == true`, `2 > true`,
  `false < 1` keep working (pinned by `Tests/test_comparisons.py`).
- R1.4 `NaN` stays in the numeric domain and keeps IEEE poison semantics:
  `nan == nan` is `false`, `nan != nan` is `true`, `nan < 5` is `false`.
- R1.5 `Inf` stays in the numeric domain: `inf == -inf` is `false`,
  `inf <= inf` is `true`.
- R1.6 `List` and `Array` share the list domain, so `Long[] == List` keeps
  being `true` (corpus `L39`).
- R1.7 Struct equality is structural: two structs of the same type with
  equal field values are equal; structs of different types are not equal.
  The comparison is cycle-safe (a struct holding itself terminates).
- R1.8 Functions, builtin functions and caught errors compare by identity:
  `f == f` is `true`, `f == g` is `false`, `__writeln == __writeln` is `true`,
  `e == e` is `true`.
- R1.9 `is` keeps its current meaning as an alias of `==`, including the
  domain rules above.
- R1.10 `Char` and `String` are different domains: `'a' == "a"` raises
  `CMP004`.

### R2 — Truthiness (SEM-2) and `not` (SEM-3)

- R2.1 A list is truthy iff it has at least one element.
- R2.2 A tuple is truthy iff it has at least one element.
- R2.3 A struct is truthy iff it declares at least one field.
- R2.4 `not x` returns the negation of `x`'s truthiness for every value:
  `not 0` is `true`, `not 1` is `false`, `not none` is `true`,
  `not "a"` is `false`, `not [1]` is `false`, `not []` is `true`.
  `not` therefore accepts exactly the values `if` accepts.

### R3 — Builtin operator protocol (LEAK-3)

- R3.1 `BuiltinFunction` implements the operator protocol by duck typing; it
  does **not** become a `Value` subclass.
- R3.2 `builtin == builtin` is identity equality (`true` for the same
  handler, `false` for different ones); a builtin compared with a
  user function is `false` (both are in the callable domain).
- R3.3 Ordering a builtin raises `ComparisonError` (`CMP004`).
- R3.4 Arithmetic on a builtin raises `RunTimeError` (`RUN099`), matching the
  existing behaviour for other non-numeric values.
- R3.5 `not builtin` is `false` (a builtin is truthy).
- R3.6 No operator on a builtin raises a host exception.

### R4 — Checked integer arithmetic (SEM-14)

- R4.1 Integer `+`, `-`, `*` whose mathematical result is outside the signed
  range of the promoted result type raise `BSharpMathError` (`MTH001`,
  "Result too large to represent") instead of wrapping.
- R4.2 Integer `^` with a non-negative exponent raises `MTH001` when the exact
  result does not fit the promoted result type.
- R4.3 Integer `%` raises `MTH001` only for the `MIN / -1` case.
- R4.4 `++` / `--` raise `MTH001` when the result leaves the variable's type
  range.
- R4.5 An integer literal that does not fit its literal type (`Integer`,
  64-bit, since 0.2.0; was `Long` or the suffix type) raises `MTH001`.
- R4.6 `~` (modulo), `/` (true division), float arithmetic and explicit
  `cast` conversions are unchanged.
- R4.7 `MTH001` is the existing catalogue entry, so no new error code is
  introduced for overflow.

### R5 — Unterminated preprocessor block (SEM-13)

- R5.1 An `[#ifver]` block that is never closed by `[#endif]` is a syntax
  error with the new code `SYN093` ("Unterminated '[#ifver]' block").

### R6 — Diagnostics on stderr (CLI-1)

- R6.1 Every diagnostic produced by `bsharp.py` (parse errors, runtime
  errors, invalid file extension, missing file) is written to **stderr**.
- R6.2 Program output keeps going to stdout unchanged.
- R6.3 Exit codes are unchanged.

### R7 — Copy semantics (SEM-5, documentation only)

- R7.1 Lists, arrays and tuples are deep-copied on assignment and on
  parameter binding.
- R7.2 Structs are passed by reference; a list nested inside a struct is
  shared with the caller.
- R7.3 This asymmetry is accepted, documented, and **not** changed. No
  baseline changes follow from it.

## Semantics

- **Syntax and parsing:** no grammar change. `[#ifver]` balance is checked in
  `Parser._check_version`; the new diagnostic is `SYN093`.
- **Scope and name resolution:** unchanged.
- **Types and conversions:** `cast` keeps truncating/wrapping semantics; the
  numeric literal range check is a runtime check, not a type-system change.
- **Evaluation and initialization order:** unchanged. Struct equality walks
  fields in declaration order.
- **Mutation and references:** unchanged (R7).
- **Errors and edge cases:**
  - `CMP004` — comparison type error (new catalogue entry).
  - `SYN093` — unterminated `[#ifver]` block (new catalogue entry).
  - `MTH001` — reused for integer overflow.
  - `RUN099` — reused for arithmetic on a builtin function.
  - NaN comparisons stay unordered (`nan == nan` is `false`).
  - Struct equality is cycle-safe: the pair of struct instances currently
    being compared is remembered, so `a == a` on a self-referencing struct
    terminates.
- **Interactions with existing features:**
  - `if`/`while`/`for`/`do` conditions keep using truthiness (R2).
  - `and`/`or` still require `Bool` operands (`CMP002`/`CMP003` unchanged).
  - Array/`List` equality keeps working across the `Array`/`List` split.
  - Corpus case `L39` (`Long[] == List`) stays `true`.

## Compatibility impact

### Preserved

- Numeric/boolean comparisons and ordering (`Tests/test_comparisons.py`).
- `nan`/`inf` semantics and corpus `CF09`, `CF10a`, `CF10b`.
- `Long[] == List` (corpus `L39`).
- `and`/`or` operand checks (`CMP002`/`CMP003`).
- `cast` truncation semantics.
- Float arithmetic, division and modulo rules.
- All golden programs except the two arithmetic expressions listed below.

### Intentionally changed

- Cross-domain comparisons now raise `CMP004` instead of answering `false`.
- Ordering on collections, structs, functions and errors now raises `CMP004`.
- Struct equality is structural; structs and caught errors are equal to
  themselves.
- Non-empty lists/tuples/structs are truthy.
- `not` accepts any value.
- Builtin functions no longer leak `AttributeError`.
- Integer overflow raises `MTH001` instead of wrapping.
- Oversized integer literals raise `MTH001`.
- Unterminated `[#ifver]` raises `SYN093`.
- Diagnostics move from stdout to stderr.

### Baseline impact (each with recorded justification)

| Baseline | Old expectation | New expectation | Why the old one was wrong |
|---|---|---|---|
| `.agents/corpus/results_controlflow.json` `CF08a` | `if ([1, 2])` → `2` | → `1` | A non-empty list is truthy (R2.1). |
| `.agents/corpus/results_controlflow.json` `CF08c` | `if ((1, 2))` → `2` | → `1` | A non-empty tuple is truthy (R2.2). |
| `.agents/corpus/results_system.json` `M04c` | `[#ifver]` without `[#endif]` → `None` | parse error `SYN093` | An unterminated block is a syntax error (R5.1). |
| `.agents/corpus/results_types.json` `T29` | `10 ^ 400` → `0` | runtime error `MTH001` | Overflow must be reported (R4.2). |
| `Tests/data_types/corpus/corpus_07_wrapping.bsharp` + `test_dt_corpus.py` | wraps at every width | raises `MTH001` at every width | The corpus documented the old, now-rejected wrap rule. |
| `Tests/data_types/corpus/corpus_08_nan_inf.bsharp` + `test_dt_corpus.py` | `2 ^ 1000 < inf` → `true` | `2 ^ 1000` raises `MTH001` | Same overflow rule (R4.2). |
| `Tests/golden/corpus/02_arithmetic.bsharp` + `02_arithmetic.out` | `2 ^ 100` → `0`, `2 ^ 1000 < inf` → `true` | in-range powers only | Same overflow rule; the golden program is kept meaningful by using representable powers. |
| `Tests/golden/expected/13_runtime_error.out` → `.err` | diagnostic in stdout | diagnostic in stderr | CLI-1 (R6.1). |
| `Tests/golden/expected/14_syntax_error.out` → `.err` | diagnostic in stdout | diagnostic in stderr | CLI-1 (R6.1). |
| `Tests/audit/test_semantics_characterization.py` | old SEM-1/2/3/13/14 behaviour | new behaviour | The suite characterizes defects; after the fix it characterizes the fix. |
| `Tests/audit/test_python_exception_leakage.py` | LEAK-3 `expectedFailure` | passing correctness test | The defect no longer exists. |
| `Tests/audit/test_stress_and_fuzz.py` | long literal wraps | long literal raises `MTH001` | Same overflow rule (R4.5). |
| `Tests/test_llvm_types.py`, `Tests/test_atlas.py`, `Tests/test_audit_fixes.py`, `Tests/data_types/test_dt_primitives.py`, `Tests/data_types/test_dt_complex.py` | wraparound expectations | `MTH001` expectations | Same overflow rule. |

## Acceptance tests

- **Positive cases**
  - `1 == 1`, `1 == 1.0`, `1 == true`, `"a" == "a"`, `'a' == 'a'`,
    `none == none`, `[1, 2] == [1, 2]`, `(1, 2) == (1, 2)`,
    `Long[] == List`, `f == f`, `__writeln == __writeln`, `e == e`.
  - `struct S { var x }` → `S(x = 1) == S(x = 1)` is `true`.
  - `if ([1]) then 1 else 2` → `1`; `if ((1, 2)) then 1 else 2` → `1`;
    `if ([]) then 1 else 2` → `2`.
  - `not 0` → `true`; `not [1]` → `false`; `not []` → `true`.
  - `127b + 1b` → `MTH001`; `2 ^ 100` → `MTH001`; `10 ^ 400` → `MTH001`.
  - `[#ifver] __GNU_LINUX` (no `[#endif]`) → `SYN093`.
  - `bsharp.py bad.bsharp` → diagnostic on stderr, empty stdout.
- **Negative cases**
  - `[1] == 1`, `1 < "a"`, `none == 1`, `f == 1`, `e == 1`, `'a' == "a"`,
    `[1] < [2]`, `(1, 2) < (1, 3)`, `none < 1`, `__writeln < __writeln`,
    `__writeln + 1` → `CMP004` (or `RUN099` for arithmetic).
- **Regression cases**
  - `Tests/test_comparisons.py` (numeric/boolean comparisons and ordering).
  - `Tests/data_types/test_dt_complex.py` (list/tuple isolation).
  - `Tests/test_matrix_and_multidim.py::test_alias_independence`.
  - `Tests/data_types/test_dt_scalars.py::test_alias_vs_copy`.
  - Corpus suite (318 snippets) and golden suite.
- **Conformance or golden-baseline impact**
  - See the baseline table above; every change is justified in
    `audit/BASELINE_CHANGE_RECORD.md`.

## Implementation boundaries

- `B_Sharp/Errors/error_catalog.py` — `CMP004`, `SYN093`.
- `B_Sharp/typesys.py` — `fits_signed` helper.
- `B_Sharp/ASTNodes/instances.py` — comparison domains, structural equality,
  truthiness, `not`, checked integer arithmetic.
- `B_Sharp/builtins.py` — `BuiltinFunction` operator protocol.
- `B_Sharp/ASTNodes/interpreter.py` — literal and increment overflow checks.
- `B_Sharp/ASTNodes/parser.py` — `SYN093`.
- `bsharp.py` — stderr diagnostics.
- Tests and baselines listed above.

Prohibited: dependency manifests, CI configuration, grammar files, unrelated
refactors, commits, pushes.

## Approval record

Decision: Approved

Approved scope: the rules R1–R7 above, exactly as stated.

Decision notes:

- SEM-5: "Keep asymmetry, document only" — no behaviour change (R7).
- SEM-14: "Raise MTH001 on overflow" — consistent with the existing
  float-overflow handling (R4).
- SEM-1: "Ordering raises; structural struct equality" — cross-domain
  comparisons raise `ComparisonError`, ordering on collections/structs
  raises, struct equality is structural (R1).
