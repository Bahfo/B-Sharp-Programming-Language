# B# Language — Baseline Test Report

## Test Environment

- **Date:** 2026-11-13
- **Python:** 3.12.3
- **pytest:** 9.1.1
- **Platform:** Linux
- **Repository:** `/home/bahaa/Desktop/apps/EXcellent-TechStacks_Projects/Major-Software/B_Sharp`
- **Git Commit:** `22089c3` (branch `main`)
- **Production code modified:** none (see `FINAL_STATUS.md`)

`Tests/`, `Docs/` and `audit/` are untracked/gitignored in this repository, so
`git status` shows only `?? audit/`. The suite is run directly from the
working tree.

## Test Commands and Results

### 1. Project suite (pre-existing tests, audit excluded)

```bash
python -m pytest Tests/ --ignore=Tests/fuzz --ignore=Tests/audit -q
```

| Metric | Value |
|--------|-------|
| Tests passed | **971** |
| Subtests passed | **10** |
| Failed | 0 |
| Skipped | 0 |
| Duration | ~46 s |

`Tests/fuzz` does not exist; the ignore pattern is historical.

### 2. Audit suite (added by this investigation)

```bash
python -m pytest Tests/audit/ -q
```

| Metric | Value |
|--------|-------|
| Tests passed | **156** |
| Expected failures (`xfail`) | **3** |
| Subtests passed | **455** |
| Failed | 0 |
| Duration | ~24 s |

The 3 `xfail` tests are the correctness contracts for the confirmed defects
(LEAK-1, LEAK-2, LEAK-3). They are written as `@unittest.expectedFailure`, so
the suite stays green while the defects exist and turns **red** the moment any
of them is fixed — which is the intended signal to update the
characterization tests.

### 3. Combined suite

```bash
python -m pytest Tests/ --ignore=Tests/fuzz -q
```

| Metric | Value |
|--------|-------|
| Tests passed | **1127** |
| Expected failures | **3** |
| Subtests passed | **465** |
| Failed | 0 |
| Duration | ~69 s |

`1127 = 971 + 156` and `465 = 10 + 455`, so the audit suite is additive and
does not shadow or replace project tests.

## Project Suite Breakdown (verified)

Counts below were measured per file at `22089c3`. They replace the stale
figures in the first draft of this report (for example, `test_ast.py` is 52
tests, not 58; `test_tuples.py` is 112, not 82).

| Test module | Tests | Focus |
|-------------|------:|-------|
| `Tests/data_types/test_dt_complex.py` | 98 | Complex numeric types |
| `Tests/data_types/test_dt_corpus.py` | 1 (10 subtests) | Corpus-driven type data |
| `Tests/data_types/test_dt_primitives.py` | 58 | Primitive types |
| `Tests/data_types/test_dt_scalars.py` | 70 | Scalar types |
| `Tests/test_ast.py` | 52 | AST construction |
| `Tests/test_atlas.py` | 40 | Broad end-to-end scenarios |
| `Tests/test_audit_fixes.py` | 79 | Previously audited fixes |
| `Tests/test_comparisons.py` | 19 | Comparison operators |
| `Tests/test_conformance.py` | 1 | Conformance gate |
| `Tests/test_containers.py` | 56 | Container semantics |
| `Tests/test_golden.py` | 1 | Corpus golden parity |
| `Tests/test_language_fixes.py` | 24 | Language fixes |
| `Tests/test_llvm_types.py` | 62 | LLVM type-system layer |
| `Tests/test_matrix_and_multidim.py` | 56 | Matrices / multi-dim arrays |
| `Tests/test_module_timing.py` | 4 | Module timing |
| `Tests/test_named_arguments.py` | 38 | Named arguments |
| `Tests/test_nested_complex.py` | 15 | Nested complex scenarios |
| `Tests/test_number_fuzz.py` | 1 | Number fuzzing (31 s) |
| `Tests/test_pragmas.py` | 40 | Pragma handling |
| `Tests/test_programs.py` | 13 | Conformance programs |
| `Tests/test_regressions.py` | 45 | Regression tests |
| `Tests/test_structures_comprehensive.py` | 26 | Structs |
| `Tests/test_syntax.py` | 23 | Syntax parsing |
| `Tests/test_try_catch_comprehensive.py` | 22 | Try/catch |
| `Tests/test_tuples.py` | 112 | Tuple operations |
| `Tests/test_variables.py` | 15 | Variable declarations |
| **Total** | **971** | |

## Audit Suite Breakdown (verified)

| Module | Tests | Subtests | Focus |
|--------|------:|---------:|-------|
| `Tests/audit/test_invalid_programs.py` | 24 | 121 | Verified error-code table + import diagnostics |
| `Tests/audit/test_valid_programs.py` | 30 | 110 | Verified value table + copy/parameter semantics |
| `Tests/audit/test_python_exception_leakage.py` | 13 (3 xfail) | 18 | Leak gate + LEAK-1/2/3 characterization |
| `Tests/audit/test_semantics_characterization.py` | 46 | 28 | Surprising-but-current semantics |
| `Tests/audit/test_stress_and_fuzz.py` | 22 | — | Bounded depth/width/fuzz/guards |
| `Tests/audit/test_large_programs.py` | 20 | 178 | Six large fixtures, 22 invalid fixtures, defects |
| **Total** | **156** | **455** | |

## Conformance & Golden Tests

- **Conformance programs:** 13 files in `Tests/programs/` with recorded
  stdout/stderr/exit code (`test_programs.py`, `test_conformance.py`).
- **Corpus golden parity:** `.agents/corpus/*.json` (316 documented cases across
  six areas) checked by `Tests/test_golden.py` and `Tests/golden_runner.py`.
- **Audit golden snapshots:** six full-stdout snapshots under
  `Tests/audit/fixtures/expected/*.stdout` (plus empty `.stderr`), compared
  byte-for-byte by `test_large_programs.py`.

## Known Pre-Existing Issues (recorded, not concealed)

The repository documents mismatches in `.agents/MISMATCHES.md`. Most entries
are accurate; **four are contradicted by the implementation at `22089c3`** and
should be corrected. All four were re-verified by execution during this audit:

| Entry | Documented claim | Actual behaviour (verified) |
|-------|------------------|-----------------------------|
| **M-LEX-1** | `...` emits `ELLIPSIS` *and* `DOTDOT`; fix is "add the missing `else`". | `...` lexes as **`DOTDOT` + `DOT`**. `ELLIPSIS` is **never** emitted: the guard is `peek(2) == ".."`, and `peek()` returns one character, so it is unreachable. Adding an `else` would not fix it. See LEAK-2. |
| **M-LEX-2** | `panic`/`allow`/`remember` "always fail" (`SYN080`/`SYN068`). | The **macro name is not validated**; only the directive is. `!panic enforce`, `!allow precision 2`, `!remember precision 2` all succeed. Only an unknown *directive* fails (`!panic panic` → `SYN080`). |
| **M-PP-2** | Optional `]` after `[#ifver` is accepted. | `[#ifver __GNU_LINUX]` (no `]` right after the word) fails with **`SYN007`**; only `[#ifver] __GNU_LINUX` is accepted. |
| **M-SYN-1** | Container placement is enforced at runtime via `_block_depth`. | Container placement is rejected at **parse time** with **`SYN088`** inside `fn`, `if`, `while` and `for`. |

Other entries (M-LEX-3 `%`/`~`, M-PP-1 `[#ifdef]`, M-SYN-2..7) were spot-checked
and are consistent with observed behaviour. `M-LEX-1` and `M-LEX-2` are also
inconsistent about file paths: they reference `Grammar/Lexical.grammar`, which
does not exist. The only grammar is `B_Sharp/Grammar/semantics.grammar`.

## Gaps in the Baseline — Now Closed by the Audit Suite

The baseline suite had five gaps. Each is now covered:

| Gap | Resolution |
|-----|-----------|
| No fuzz directory (`--ignore=Tests/fuzz` targets nothing) | `test_stress_and_fuzz.py`: three seeded fuzz corpora (900 mutated/plausible programs), depth/width stress, timeout-bounded |
| No large-input or deep-nesting stress tests | `test_stress_and_fuzz.py` + six ≥300-line fixtures in `test_large_programs.py` |
| No cross-backend tests | Backend coverage is documented as out of scope: only the Python interpreter exists (`CODEBASE_ARCHITECTURE.md`) |
| Almost no state-contamination tests | `test_large_programs.py` golden snapshots + `test_semantics_characterization.py` scope/copy cases |
| No dedicated Python-exception-leakage tests | `test_python_exception_leakage.py`: out-of-process probe gate + 3 known leaks pinned |

Additional gaps discovered and closed:

- **No negative tests for 22 distinct parse diagnostics** →
  `Tests/audit/fixtures/invalid/` + `manifest.json`, asserted by code, class and
  exit code.
- **No executable evidence for documented semantics** (copy-on-assign,
  truthiness, scope leaks, comparison silence, container rules) →
  `test_semantics_characterization.py`.
- **No reproducible fixtures for confirmed defects** →
  `Tests/audit/fixtures/defects/`.

## Test Quality Observations

1. **Broad functional coverage** of the implemented language surface.
2. **Corpus-driven** cases with recorded expected outcomes.
3. **Error-code assertions** (RUN/SYN/LEX/ASN/…) rather than message matching.
4. **Golden parity gates** prevent silent behaviour drift.
5. **Weaknesses in the baseline:** no leak gate, no stress/fuzz, no large
   programs, and no characterization of the surprising semantics later found
   (silent `false` comparisons, collection falsiness, scope leaks). These are
   addressed by `Tests/audit/`.

## Reproduce

```bash
cd /home/bahaa/Desktop/apps/EXcellent-TechStacks_Projects/Major-Software/B_Sharp

# Project suite
python -m pytest Tests/ --ignore=Tests/fuzz --ignore=Tests/audit -q

# Audit suite
python -m pytest Tests/audit/ -q

# Combined
python -m pytest Tests/ --ignore=Tests/fuzz -q
```