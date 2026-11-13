# B# Language — Stress and Fuzz Test Report

**Audit commit:** `22089c3` (branch `main`)
**Date:** 2026-11-13
**Module:** `Tests/audit/test_stress_and_fuzz.py` — 22 tests
**Run:** `python -m pytest Tests/audit/test_stress_and_fuzz.py -q` → **22 passed in ~7 s**

---

## 1. Design constraints

Every stress workload in this audit is:

- **Bounded** — each has an explicit size (depth, width, length, iteration
  count) chosen to finish in seconds, not minutes.
- **Deterministic** — fuzz corpora use fixed seeds; no wall-clock or
  environment-dependent randomness.
- **Isolated** — anything that could hang, crash or exhaust host recursion runs
  in a **child process** with an explicit `subprocess` timeout. A pathological
  input therefore fails a single test rather than wedging the suite.
- **Assertion-bearing** — a workload must either produce a value or a B#
  diagnostic. "It did not crash" is not a pass; the expected code/value is
  asserted.

Helper: `Tests/audit/_batch.py` serializes inputs, spawns
`_leak_worker.py` per batch, applies the timeout, and returns per-input
`{code, value, stdout, leak, detail}` records. Worker failures are reported as
data, not as harness errors.

---

## 2. Depth limits

The parser enforces a nesting-depth guard (`SYN033`).

| Workload | Size | Observed |
|---|---|---|
| Parenthesised expression `((…1…))` | 150 levels | accepted, value `1` |
| Parenthesised expression | 400 levels | **`SYN033`** |
| Nested `if true { … }` blocks | 340 levels | accepted |
| Nested `if true { … }` blocks | 400 levels | **`SYN033`** |
| Unbalanced openers `(`, `)`, `{`, `[` × 100 each | — | diagnosed (no crash, no leak) |

**Interpretation:** the guard is real and sits between 340 and 400 for blocks.
The exact boundary was not treated as a contract; the tests pin one accepted and
one rejected size on each side, which is enough to catch a guard removal or a
drastic shift.

---

## 3. Width limits

Large single constructs do not degrade into crashes.

| Workload | Size | Observed |
|---|---|---|
| Operator chain `1+1+…` | 1000 terms | `1000` |
| List literal `[1,1,…]` | 10 000 elements | `length == 10000` |
| String repetition `"x" * 10000` | 10 000 chars | `length == 10000` |
| Sequential `var vN = N` statements | 5 000 statements | `4999` |
| Function chain `f0…f299`, each calling the previous | 300 functions | `299` |
| Call with 200 arguments | 200 params | `199` |

**Interpretation:** no width-related crash, truncation or state corruption.
These sizes are well beyond typical source files; the limits are linear and
practical.

---

## 4. Numeric extremes

| Workload | Observed |
|---|---|
| 1000-digit integer literal | wraps to `-1` (two's-complement `Long`) |
| 3-D typed array `Long[][][]`, `m[0][0][0] = 7` | `[[[7]]]` |
| 2 000 repeated `a[0] = a[0] + 1` | `2000` |

**Interpretation:** literal conversion and deep indexing are stable at these
sizes. Overflow is silent by design (see `COMPREHENSIVE_AUDIT_REPORT.md`
SEM-14).

---

## 5. Deterministic fuzz

Three corpora, 300 programs each, 900 executions total. Seeds are fixed, so any
failure is reproducible. All ran out-of-process with a 120 s batch timeout.

### 5.1 Expression fuzz — seed `0xB5A4D`

Generates random expressions to depth 3 from:

- atoms: `0`, `1`, `-1`, `42`, `3.5`, `"s"`, `true`, `false`, `none`, `[]`,
  `[1,2,3]`, `(1,2)`
- operators: `+ - * / % ~ ^ == != < > <= >= and or`

Invariant: every program yields a value or a B# diagnostic; no Python
exception. **Result: 300/300 clean.**

### 5.2 Statement fuzz — seed `20261113`

Wraps a random expression in one of nine statement templates (`var`, `const`,
`if`, `while false`, function call, list `push`, tuple index, struct
construction, `try/catch`). This drives expressions through binding, indexing,
mutation and error handling rather than evaluating them in isolation.

Invariant: no leak. **Result: 300/300 clean.**

### 5.3 Mutation fuzz — seed `0xDEADBEEF`

Starts from a valid 10-line program (struct + function + try/catch + list) and
applies 1–6 random character edits (replace/insert/delete) from a realistic B#
alphabet. This is the closest approximation to "a user typo" and is the most
likely to expose malformed-input crashes.

Invariant: no leak; every mutation is either accepted or diagnosed. **Result:
300/300 clean.**

### Fuzz outcome summary

| Corpus | Programs | Leaks | Crashes | Hangs |
|---|---:|---:|---:|---:|
| Expressions | 300 | 0 | 0 | 0 |
| Statements | 300 | 0 | 0 | 0 |
| Mutations | 300 | 0 | 0 | 0 |
| **Total** | **900** | **0** | **0** | **0** |

The known leaks (LEAK-1, LEAK-3) are **not** reachable from these alphabets: no
fuzz program contains `[#ifdef]`, and builtin functions are not used as
operands. Those defects are pinned separately and deliberately.

---

## 6. Runtime guards

| Workload | Observed | Meaning |
|---|---|---|
| `d(900)` (recursive descent) | `RUN007` | Interpreter call-depth guard |
| `d(5000)` | `RUN007` | Guard holds at depth; no host `RecursionError` |
| Self-referential struct printed with `__writeln` | `RUN130` (`maximum recursion depth exceeded`) | Builtin catch-all converts the host recursion into a diagnostic (see INT-2) |
| Self-referential struct compared (`a == a`) | terminates, value `false` | Structural comparison does not recurse (SEM-1) |
| 300-deep nested list, print length | `1` | Construction and length are bounded |

**Interpretation:** the interpreter has two independent guards — a call-depth
budget (`RUN007`) and a parse-depth budget (`SYN033`) — so the two most common
runaway shapes (infinite recursion, pathological nesting) stay inside B#
diagnostics. Printing a cyclic value is the one case that relies on Python's own
recursion limit, absorbed by `RUN130`.

---

## 7. Execution budget

`TestExecutionLimits::test_interpreter_has_no_wall_clock_step_limit`
characterizes the absence of a budget:

```python
with self.assertRaises(subprocess.TimeoutExpired):
    run_batch(["while true { var x = 1 }"], timeout=2)
```

The interpreter provides **no** instruction or time limit. `while true` runs
until an external kill. This is recorded, not treated as a failure, because
bounded execution is a host responsibility today. It does mean the CLI cannot
be handed untrusted programs without an external timeout.

---

## 8. Performance baseline

Measured with `python3 bsharp.py <file> --measure` on this machine, one run
each. "Wall" includes interpreter start-up (~0.3 s).

| Workload | Work | Measured runtime | Wall |
|---|---|---:|---:|
| `fib(22)` (recursive, exponential) | 28 657 calls | 3.39 s | 3.7 s |
| Counting loop | 200 000 iterations | 6.95 s | 7.2 s |
| `l.push(i)` into a growing list | 50 000 pushes | 1.48 s | 1.7 s |
| Struct field updates (3 fields/iteration) | 100 000 iterations (300 000 writes) | 8.52 s | 8.7 s |
| String concatenation `s = s + "x"` | 5 000 concatenations | 0.17 s | 0.4 s |

**Interpretation**

- This is a tree-walking interpreter, so per-operation cost is high and roughly
  linear in AST visits. ~30–35 k simple loop iterations/second is expected for
  this design.
- Struct field writes are the most expensive measured operation
  (~28 k/s), consistent with environment lookups per field.
- String concatenation is comparatively cheap at this size because Python
  string concatenation is linear-ish in total length; it will degrade
  quadratically for much larger counts.
- `fib(22)` at 3.39 s means `fib(30)` is impractical interactively. This is a
  design property, not a defect, but it matters for the large fixtures (which
  avoid exponential recursion deliberately).

The performance numbers are a baseline, not a regression gate; no test asserts
wall-clock time (that would be flaky). The large fixtures are sized so the
whole audit suite finishes in under 30 s.

---

## 9. Boundedness ledger

| Test | Input bound | Timeout | Guarantee |
|---|---|---|---|
| Depth (paren/blocks) | 150/400, 340/400 | default 120 s | terminates |
| Unbalanced nesting | 100 each | 120 s | terminates |
| Width chain/list/string | 1 000–10 000 | in-process | terminates |
| Sequential statements | 5 000 | in-process | terminates |
| Function chain | 300 | in-process | terminates |
| Wide call | 200 args | in-process | terminates |
| 1000-digit literal | 1 000 digits | in-process | terminates |
| 3-D array | 1 element | in-process | terminates |
| Repeated index updates | 2 000 | in-process | terminates |
| Expression fuzz | 300 programs | 120 s | terminates |
| Statement fuzz | 300 programs | 120 s | terminates |
| Mutation fuzz | 300 programs | 120 s | terminates |
| Recursion guard | 900 / 5 000 | 120 s | `RUN007` |
| Cyclic print | 1 cycle | 120 s | `RUN130` |
| Cyclic compare | 1 cycle | 120 s | terminates |
| Nested list print | 300 levels | 60 s | terminates |
| No-budget characterization | `while true` | **2 s** | killed by design |

Total wall time for the module stayed under ~8 s on the audit machine.

---

## 10. Findings surfaced by stress/fuzz

Stress and fuzz did not discover new Python-exception leaks or crashes. They
did confirm and quantify:

| Finding | Evidence |
|---|---|
| **INT-4** — no wall-clock/step budget | `while true` must be killed externally |
| **INT-2** — `RUN130` masks a host recursion error | cyclic struct print |
| **SEM-1** — struct comparison returns `false` and terminates | cyclic compare |
| **SEM-14** — integer overflow wraps silently | 1000-digit literal → `-1` |
| Parser depth guard works | `SYN033` at 400 |
| Interpreter call-depth guard works | `RUN007` at 900 |
| Growth limit works | `RUN110` beyond index 1 000 000 |

---

## 11. Recommendations

1. **Add an optional step/time budget** to `Interpreter` (e.g. a max step count
   or a deadline), surfaced as a distinct diagnostic. Keep it off by default to
   avoid changing semantics.
2. **Add a dedicated internal-error diagnostic** so `RUN130` is not the only
   thing standing between a host bug and the user (INT-2).
3. **Extend fuzz alphabets** to include preprocessor directives (`[#…]`,
   `!…`) and builtin identifiers, which would have caught LEAK-1/LEAK-3
   automatically. (They are deliberately excluded today so the gate stays
   focused on unknown leaks.)
4. **Keep the timeouts** in CI if this suite is ever wired into CI; without
   them a future interpreter change could turn a bounded test into a hang.

---

## 12. Reproduce

```bash
cd /home/bahaa/Desktop/apps/EXcellent-TechStacks_Projects/Major-Software/B_Sharp
python -m pytest Tests/audit/test_stress_and_fuzz.py -q
```

Reference manual benchmarks:

```bash
printf 'fn fib(n) { if n < 2 { return n }\n return fib(n-1) + fib(n-2) }\n__writeln(fib(22))\n' > /tmp/bench.bsharp
python3 bsharp.py /tmp/bench.bsharp --measure
```