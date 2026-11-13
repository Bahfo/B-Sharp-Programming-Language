# B# Language — Comprehensive Audit Report

**Audit commit:** `22089c3` (branch `main`)
**Date:** 2026-11-13
**Interpreter:** Python tree-walking implementation only (see `CODEBASE_ARCHITECTURE.md`)
**Production code modified:** none

---

## 1. Executive summary

This audit examined the B# language implementation as a black box, driving it
through its real front end (`B_Sharp.frontend.parse_source`) and interpreter
(`Interpreter.visit`), and end-to-end through the CLI (`bsharp.py`). Every
finding below was reproduced by execution; none is inferred from reading source
alone (source is cited only to explain a reproduced symptom).

**Headline results**

| Measure | Result |
|---|---|
| Pre-existing project tests | **971 passed**, 0 failed |
| Audit tests added | **156 passed**, 3 expected failures, 0 failed |
| Combined | **1127 passed**, 3 xfailed, 0 failed |
| Confirmed Python-exception leaks | **2** (LEAK-1, LEAK-3) |
| Confirmed lexer defect (mis-filed as a leak) | **1** (LEAK-2) |
| Incorrect / unsound but non-crashing behaviours | **11** |
| Distinct unsupported constructs confirmed | **9** |
| Expected-error paths verified | **100+ distinct diagnostics** |
| Escaping Python exceptions across 957 out-of-process probe/fuzz programs | **0 new** (only the 2 known leaks when deliberately triggered) |
| Hangs / crashes / non-determinism | **0** beyond the documented guards |

**The four most consequential findings**

1. **LEAK-1** — `[#ifdef]` is a stub that returns `None` and prints `"Hi"` to
   `stdout`. Every use crashes the parser with a host `AttributeError`
   (`pos_start`/`pos_end` depending on position). *(Python exception leakage, High.)*
2. **LEAK-3** — Every binary operator, `is`, and `not` applied to a builtin
   function (e.g. `handler == __writeln`) raises a host `AttributeError` because
   `BuiltinFunction` is not a `Value`. Reachable from ordinary code and
   operand-order-dependent. *(Python exception leakage, High.)*
3. **SEM-1** — Comparisons between unrelated types, and *all* comparisons
   involving structs or caught errors, silently return `false` instead of raising
   `ComparisonError`. Structs are not even equal to themselves. *(Incorrect
   behavior, Medium–High: silent wrong answers.)*
4. **SEM-2** — Non-empty lists, tuples and structs are **always falsy** in `if`
   (while non-empty strings and non-zero numbers are truthy). `if ([1])` takes
   the `else` branch. *(Incorrect behavior, Medium: silent wrong branch.)*

---

## 2. Scope and method

### In scope

- Lexer, preprocessor/caller macros, parser/validator, interpreter, runtime
  value model, builtin library, error catalogue and diagnostics, CLI/REPL.
- The implemented language surface: variables/constants, numeric types and
  literals, strings/chars, lists/arrays/tuples, structs, functions/closures,
  containers, control flow, try/catch, pragmas, preprocessor directives, modules.

### Out of scope / not present

- LLVM / D / native backends (no non-Python backend exists in this tree).
- Threading and async runtime (documentation describes them; no executable
  implementation was found to exercise).
- The standard library beyond what the interpreter registers as builtins.

### Method

1. **Baseline:** record the pre-existing suite result, exactly, before changes.
2. **Black-box probing:** run small programs in-process and through the CLI.
3. **Hypothesis-driven probing:** for each language area, write both a valid and
   an invalid program and record the observed outcome.
4. **Characterization:** freeze verified non-obvious behaviour into tests so
   that fixes become visible changes, not silent drift.
5. **Reproduction:** minimize each defect into a fixture under
   `Tests/audit/fixtures/defects/` or `invalid/`.
6. **Stress/fuzz:** bounded, seeded, out-of-process batches with timeouts.
7. **Cross-check documentation:** compare `.agents/MISMATCHES.md` and
   `Docs/` against observed behaviour.

### Classification scheme

| Class | Meaning |
|---|---|
| **Expected B# error** | A diagnosable mistake in user code produces the documented B# diagnostic. Correct, even if the message is terse. |
| **Python exception leakage** | A host exception escapes the interpreter and reaches the user as a traceback. Always a defect. |
| **Internal implementation failure** | The interpreter misbehaves internally or hides internal faults, even if it does not crash. |
| **Incorrect language behavior** | A program runs but produces a result inconsistent with the language's own rules or with reasonable expectations. |
| **Unsupported feature** | Syntax that is documented or conventional but not implemented; rejected (cleanly, unless noted). |
| **Unclear behavior** | The specification does not settle the issue; current behaviour is recorded, not judged. |

---

## 3. Architecture in brief

The full description is in `CODEBASE_ARCHITECTURE.md`. The pipeline is:

```
source text
   │
   ├─ Lexer (B_Sharp/lexer.py)                → tokens (TOKEN_*)
   ├─ Caller-macro pre-pass (CodeExecution/caller_macros.py)
   ├─ Parser + validator (ASTNodes/parser.py) → AST (ASTNodes/nodes.py)
   └─ Interpreter (ASTNodes/interpreter.py)   → runtime Value objects
                                                (ASTNodes/instances.py)
```

Key structural facts that explain the findings:

- `Error` derives from `object`, **not** `Exception`. Only
  `SemanticError` subclasses `Exception`, so `except Exception` in host code
  does not catch B# diagnostics.
- All runtime values derive from `Value`, which defines the operator protocol
  (`is_equal`, `addition`, …). `BuiltinFunction` is the notable exception
  (→ LEAK-3).
- `BuiltinFunction.execute()` wraps every builtin call in
  `try/except Exception` and converts failures to `RUN130` (→ INT-2).
- The parser and interpreter entry points have **no** top-level handler for
  unexpected host exceptions (→ INT-3).

---

## 4. Findings — Python exception leakage

### LEAK-1 — `[#ifdef]` crashes the parser

- **Class:** Python exception leakage
- **Severity:** High
- **Location:** `ASTNodes/parser.py:1205` (`_pass`), `ASTNodes/nodes.py:173-176`
- **Fixture:** `Tests/audit/fixtures/defects/01_ifdef_crashes_parser.bsharp`

`[#ifdef]` is lexed (`TOKEN_PREPROC`) and routed to:

```python
def _pass(self):
    print("Hi")          # no return value
```

`None` is appended to the statement list and dereferenced by
`StatementsNode.__init__`. Observed end-to-end:

```
stdout: Hi
stderr: AttributeError: 'NoneType' object has no attribute 'pos_end'
exit:   1
```

When `[#ifdef]` is the first statement the message says `pos_start` instead, so
the defect is position-dependent but identical in cause. Correct behaviour: a
`syntax` diagnostic (`SYN034` covers its siblings) and no stdout output.

Full traceback and fix options: `PYTHON_EXCEPTION_LEAKAGE.md` §LEAK-1.

### LEAK-3 — Every operator on a builtin function raises `AttributeError`

- **Class:** Python exception leakage
- **Severity:** High
- **Location:** `B_Sharp/builtins.py:8`, `ASTNodes/interpreter.py:306`
- **Tests:** `Tests/audit/test_python_exception_leakage.py::TestBuiltinFunctionLeakage`

```bsharp
var same = __writeln == __writeln
```

```
stderr: AttributeError: 'BuiltinFunction' object has no attribute 'is_equal'
exit:   1
```

`visit_BinaryOpNode` calls the left operand's operator method unguarded.
`BuiltinFunction` is a plain class, not a `Value`, so it lacks all of them.
Verified for `== != < > <= >= + - * / % ~ ^ and or is` and unary `not` (17
forms). The leak is **asymmetric**: `fn f(){} f == __writeln` returns `false`
because the left operand is a normal `Function`.

Full list and fix options: `PYTHON_EXCEPTION_LEAKAGE.md` §LEAK-3.

---

## 5. Findings — Incorrect language behavior

Each finding below runs to completion (no crash) but yields a result that
contradicts the language's own rules or produces a silent wrong answer. All are
pinned by characterization tests in
`Tests/audit/test_semantics_characterization.py` unless stated otherwise.

### LEAK-2 — `...` is never lexed as a single token

- **Class:** Incorrect language behavior (previously mis-filed as a leak)
- **Severity:** Low
- **Location:** `B_Sharp/lexer.py:401-413` (guard `peek(2) == ".."`)

`...` lexes as `TOKEN_DOTDOT` + `TOKEN_DOT`, not `TOKEN_ELLIPSIS`. `peek(2)`
returns one character, so the ellipsis branch is unreachable. No Python
exception is involved. See `PYTHON_EXCEPTION_LEAKAGE.md` §LEAK-2 for why
`.agents/MISMATCHES.md` M-LEX-1 is inaccurate.

### SEM-1 — Comparisons silently answer `false` for incomparable values

- **Class:** Incorrect language behavior
- **Severity:** Medium–High (silent wrong answer)
- **Location:** `ASTNodes/instances.py:79-95` (`Value` defaults)

`Value.is_equal`, `not_equal`, `less_than`, … default to `Boolean(False)` /
`Boolean(True)` rather than raising `ComparisonError`. Consequences:

| Expression | Result | Comment |
|---|---|---|
| `[1] == 1` | `false` | Different types compare successfully |
| `[1] < 5` | `false` | Ordering is meaningless but silent |
| `1 < "a"` | `false` | Numeric vs string |
| `"a" < 1` | `false` | Reverse order |
| `true < false` | `false` | Bools are not ordered |
| `none < 1` | `false` | Empty vs number |
| `[1, 2] < [1, 3]` | `false` | Even same-type ordering is unsupported |
| `struct S { var x }` / `S(x=1) == S(x=1)` | `false` | Structs have no structural equality |
| `var a = S(x=1)` / `a == a` | `false` | A struct is not equal to itself |
| `catch (Error e)` / `e == e` | `false` | A caught error is not equal to itself |
| `catch (Error e)` / `e == 1` | `false` | No diagnostic |

Meanwhile arithmetic on the same operands raises `RUN099`, so the silence is
inconsistent. `ComparisonError` exists in the catalogue but is effectively
unreachable for these operands.

**Why it matters:** a type-confused comparison in a conditional silently takes
the wrong branch. A compiler or strict mode should reject it.

### SEM-2 — Lists, tuples and structs are always falsy

- **Class:** Incorrect language behavior
- **Severity:** Medium (silent wrong branch)
- **Location:** `Value.true_()` default `False`; `List`/`Tuple`/`StructInstance`
  do not override it.

| Condition | Branch |
|---|---|
| `if (0)` | else |
| `if (-1)` | then |
| `if (0.0)` | else |
| `if ("")` | else |
| `if ("x")` | then |
| `if ([])` | else |
| `if ([1])` | **else** |
| `if ([0])` | **else** |
| `if ((1, 2))` | **else** |
| `if (none)` | else |
| `if (nan)` | else |
| `if (inf)` | then |
| `if ('a')` | then |
| `if (S(x = 1))` | **else** |

Non-empty strings and non-zero numbers *are* truthy, so the rule is not
"collections are containers, therefore element-truthiness" — it is simply that
collections never override the default. `if (someList)` is a silent trap.

### SEM-3 — `not` requires a Bool while `if` accepts any truthiness

- **Class:** Incorrect language behavior (inconsistent)
- **Severity:** Low–Medium

`not 0`, `not 1`, `not none`, `not "a"`, `not [1]` all raise `RUN099`, yet
`if (0)`, `if (none)`, `if ([1])` are all legal. Programs therefore cannot
negate the exact value they are allowed to branch on.

### SEM-4 — `if` blocks do not open a scope; `while`/`for`/`do` and functions do

- **Class:** Incorrect language behavior (scope model)
- **Severity:** Medium

```bsharp
if (true) { var hidden = 3 }
hidden                      // -> 3  (leaks to the enclosing scope)

if (true) { var a = 1 }
if (true) { var a = 2 }     // -> ASN001: 'a' already defined

if (true) { const c = 4 }
c                           // -> 4  (consts leak too)

while (n < 1) { var w = 7 } // -> w is scoped to the loop body
w                           // -> ASN003: 'w' is not defined

for (var i = 0; i < 1; i++) { var z = 9 }
z                           // -> ASN003: 'z' is not defined
i                           // -> ASN003: 'i' is not defined
```

Function bodies are scoped too, but a `fn` or `struct` declared inside an `if`
leaks to the enclosing scope and is usable afterwards, while one declared inside
a function does not. The result is a deliberately asymmetric block model where
`if` is transparent but loops and functions are not, so a second `if` cannot
reuse a local name.

This asymmetry is explicitly owner-confirmed in
`audit/CODEBASE_ARCHITECTURE.md` ("If-block declarations leak"); the audit's
contribution is to pin it with tests and to record that loops/functions behave
differently.

### SEM-5 — Copy semantics are asymmetric between collections and structs

- **Class:** Unclear behavior (specification silent), but surprising
- **Severity:** Medium
- **Evidence:** `Tests/audit/test_valid_programs.py::TestCopySemantics`

The interpreter deliberately deep-copies `List`/`Array` on assignment and at
parameter binding (`instances.py`: "Full isolation: deep copy List/Array args
so caller not mutated"), but does **not** copy structs:

| Operation | Observable |
|---|---|
| `var b = a` (list) then mutate `b` | `a` unchanged |
| `f(a)` (list param) mutating `l[0]` or `l.push` | caller list unchanged |
| `var b = a` (array) then mutate | `a` unchanged |
| `var u = t` (tuple) | copies |
| struct passed to `f`, `f` sets `x.v` | caller struct **changed** |
| struct stored in a list, list passed to `f`, `f` sets `x[0].v` | caller struct **changed** |
| struct containing a list, passed to `f`, `f` pushes | caller list **changed** |

So "passing a list copies it" and "passing a struct aliases it", and a list
buried inside a struct escapes the copy. Any fix must decide which model is
normative; today both coexist.

### SEM-6 — Struct names cannot be used in any type annotation

- **Class:** Unsupported feature (usability gap)
- **Severity:** Medium

| Annotation | Result |
|---|---|
| `fn f(p : Pt) -> Long` | `SYN018` "Unknown data type 'Pt'" |
| `fn f(p) -> Pt` | `SYN064` "Unknown return type 'Pt'" |
| `var p : Pt = ...` | `SYN018` |
| `var l : Pt[] = ...` | `SYN018` |

Built-in types (`List`, `Tuple`, `String`, `Function`, numeric types) *are*
accepted. Struct-typed APIs are therefore unannotated and lose all type
checking. Combined with LEAK-3/`__is_Struct` (SEM-10), there is no way to
type-check a struct value at all.

### SEM-7 — List arithmetic is asymmetric

- **Class:** Incorrect language behavior (inconsistent surface)
- **Severity:** Low–Medium

| Expression | Result |
|---|---|
| `[1, 2, 3] * 2` | `[2, 4, 6]` |
| `2 * [1, 2, 3]` | `[2, 4, 6]` |
| `[1, 2] * [3, 4]` | `[3, 8]` (element-wise) |
| `[1, 2] / 2` | `[0.5, 1.0]` |
| `- [1, 2]` | `[-1, -2]` |
| `[1] + [2]` | `RUN099` |
| `[1, 2] - [1]` | `RUN099` |

Element-wise multiplication/division exist, but the two operations users reach
for first (`+`, `-` for concatenation/difference) do not. `*` on two lists is
element-wise rather than a cartesian or dot product, which is easy to misread.

### SEM-8 — Untyped lists accept `none` and sparse holes; typed arrays do not

- **Class:** Incorrect language behavior (type-safety hole)
- **Severity:** Medium

| Expression | Result |
|---|---|
| `var l = [1,2,3]; l[0] = none` | `[none, 2, 3]` |
| `var l = [1,2]; l.push(none)` | `[1, 2, none]` |
| `var l = [1,2,3]; l[5] = 9` | `[1, 2, 3, none, none, 9]` |
| `var l = [1,2,3]; l[5] = 9; l[4] + 1` | `RUN099` |
| `var l : Long[] = [1,2,3]; l[0] = none` | `RUN115` |
| `var l : Long[] = [1]; l.push(none)` | `RUN115` |
| `var l : Long[] = [1]; l[3] = 9` | `[1, 0, 0, 9]` (typed defaults) |

An untyped list is a hole-riddled `any[]`; arithmetic on a hole fails later,
far from the write that created it.

### SEM-9 — `5.0.type` is a lexical error while `5.type` works

- **Class:** Incorrect language behavior (lexer)
- **Severity:** Low
- **Location:** `Lexer.numberize()` (`dot_count` already 1 when `.type` arrives)

```bsharp
5.type          // "Long"
5.0.type        // LEX002: A number literal cannot contain more than one decimal point
var x = 5.0
x.type          // "Double"  (works)
```

A decimal literal cannot be followed by member access without a space/binding.
A compiler would disambiguate the second dot as member access.

### SEM-10 — Builtin functions are incompletely integrated with the type system

- **Class:** Incorrect language behavior (type model gap) / partial unsupported
- **Severity:** Medium
- **Root cause:** `BuiltinFunction` does not implement the `Value` contract.

| Probe | Result |
|---|---|
| `__is_Function(...)`, `__is_List`, `__is_Array`, `__is_Tuple`, `__is_Struct` | `ASN003` (undefined) |
| `__is_Numeric`, `__is_Long`, `__is_Integer`, `__is_Bool`, `__is_Empty`, `__is_String` | defined |
| `var g : Function = f` (user function) | OK |
| `var g : Function = __to_String` | `ASN005` |
| `__writeln.type` | `"Function"` |
| `[1].type` / `(1,2).type` / `"x".type` | `List` / `Tuple` / `String` |
| `var a : Long[] = [1,2]` / `a.type` | `"Array"` |

So a builtin advertises its type as `Function` and is not assignable to a
`Function`-annotated variable, and half the `__is_*` family is missing. This is
the same root cause as LEAK-3.

### SEM-11 — `while <cond> then <stmt>` consumes exactly one statement

- **Class:** Unclear behavior / footgun
- **Severity:** Low
- **Fixture:** `Tests/audit/fixtures/defects/03_while_then_single_statement.bsharp`

```bsharp
var n = 0
while (n < 3) then n = n + 1
n = n + 10
n            // 13
```

The `then` form takes one statement as the body; the following statement is
outside the loop. A multi-statement body requires braces, as with `if`. This is
consistent with `if … then …`, but a user writing an unbraced block gets a
silently-unaligned loop (and, if the lone body is loop-invariant, an infinite
loop). Braced `while`, `do { } while (cond)`, and `for` are unaffected.

### SEM-12 — Macro name before a directive is not validated

- **Class:** Incorrect language behavior (surface)
- **Severity:** Low

`tokens.py` declares four caller macros (`pragma`, `panic`, `allow`,
`remember`), but `preprocess_pragmas` switches only on the *directive*, so:

| Input | Result |
|---|---|
| `!panic precision 2` | accepted (acts like `!pragma precision 2`) |
| `!remember precision 2` | accepted |
| `!allow precision 2` | accepted |
| `!panic enforce` | accepted |
| `!panic panic` | `SYN080` (unknown *directive*) |

The macro name is decorative. `.agents/MISMATCHES.md` M-LEX-2 claims these
"always fail"; they do not.

### SEM-13 — `[#ifver]` without `[#endif]` is silently accepted

- **Class:** Incorrect language behavior (unbalanced preprocessor block)
- **Severity:** Low

`[#ifver] __GNU_LINUX` / `var x = 7` / `x` (no `[#endif]`) → `7`. Nested
`ifver` blocks work, but an unclosed block is not diagnosed. `[#endif]` alone is
likewise accepted.

### SEM-14 — Integer arithmetic wraps silently

- **Class:** Unclear behavior (fixed-width semantics), documented
- **Severity:** Low

```bsharp
9223372036854775807 + 1        // -9223372036854775808
2 ^ 63                          // -9223372036854775808
2 ^ 64                          // 0
9223372036854775807 * 9223372036854775807   // 1
```

Wrapping is two's-complement `Long`, consistent with a fixed-width model, but
there is no overflow diagnostic or checked-arithmetic mode. `10 ^ 400` → `0`.

### SEM-15 — `swap(element, index)` replaces; it is not an exchange

- **Class:** Unclear behavior / naming
- **Severity:** Low
- **Location:** `instances.py:1031` (`List.swap`), `instances.py:1293` (`Array.swap`)

```bsharp
var a = [1, 2, 3]
a.swap(99, 1)     // [1, 99, 3]
var b = [1, 2, 3]
b.swap(9, 9)      // RUN011 (index out of bounds)
```

The first argument is the new element, the second the index. A user expecting
`swap(i, j)` silently overwrites instead of exchanging.

---

## 6. Findings — Unsupported features

All are rejected cleanly unless noted; none leaks a host exception.

| ID | Construct | Observed diagnostic |
|---|---|---|
| UNSUP-1 | `for (var x in list) { }` | `SYN048` "Expected ';' after for loop initializer" |
| UNSUP-2 | `switch (x) { }` | `SYN034` "Unexpected token or invalid syntax" |
| UNSUP-3 | `cond ? a : b` | `LEX001` (`?` is not a legal character) |
| UNSUP-4 | `fn(x) { return x }` (lambda) | `SYN007` |
| UNSUP-5 | `1 in [1, 2]` | `SYN034` |
| UNSUP-6 | `[#define] FOO 1` | `SYN034` (lexed, no parser rule) |
| UNSUP-7 | `[#ifdef]` | **crashes** (LEAK-1) — not a clean rejection |
| UNSUP-8 | `!panic` / `!allow` / `!remember` as *directives* | no semantics; the name is ignored (SEM-12) |
| UNSUP-9 | `bsharp run <file>` subcommand | exit 1, "Invalid file extension" (documented in the CLI banner, not implemented) |

Positive findings in the same area: `function` is a valid alias for `fn`,
`pass` is a valid no-op statement, and `elif` chains parse correctly.

---

## 7. Findings — CLI and diagnostics

### CLI-1 — Diagnostics are printed to **stdout**, not stderr

- **Class:** Incorrect behavior (tooling)
- **Severity:** Medium
- **Test:** `test_large_programs.py::TestInvalidFixtures::test_diagnostics_are_written_to_stdout_not_stderr`

`bsharp.py` uses `print()` for diagnostics. Consequences:

- `bsharp.py bad.bsharp > /dev/null` hides the error.
- `bsharp.py prog.bsharp | head` can interleave program output and diagnostics.
- Tools cannot distinguish success output from failure text.

Observed: all 22 invalid fixtures write their diagnostic to `stdout` with an
empty `stderr`.

### CLI-2 — ANSI colour is emitted unconditionally

- **Class:** Incorrect behavior (tooling)
- **Severity:** Low–Medium

Colour codes are emitted even when the stream is a pipe and even with
`NO_COLOR=1` and `TERM=dumb`:

```
$ NO_COLOR=1 TERM=dumb python3 bsharp.py bad.bsharp | cat -v
^[[1;31mError: Syntax Error (SYN007)^[[0m
```

There is no TTY detection and no `NO_COLOR` handling. (Audit golden snapshots
avoid the issue by only snapshotting successful programs; invalid-fixture tests
assert on codes, not colour.)

### CLI-3 — Exit codes are phase-based but undocumented

- **Class:** Unclear behavior
- **Severity:** Low

| Situation | Exit |
|---|---|
| Front-end (lex/parse) diagnostic | **2** |
| Runtime diagnostic | **1** |
| Missing file | **1** |
| Wrong / missing extension | **1** |
| `run` subcommand (treated as a filename) | **1** |
| Clean run | **0** |

Exit 2 vs 1 is a useful distinction, but it is not documented in `README.md` or
the CLI help.

### CLI-4 — `--measure` is positional after the filename

- **Class:** Unclear behavior
- **Severity:** Low

`python3 bsharp.py file.bsharp --measure` works and appends
`Measured runtime: 0.000943s` to `stdout`; the flag is not accepted before the
filename. This is noted for tooling authors.

### CLI-5 — REPL banner on empty input

- **Class:** Expected behavior
- **Severity:** None

With no arguments the REPL prints a banner and `bsharp>`, then exits 0 on EOF.
`exit()`/`quit()` are supported.

---

## 8. Findings — Internal implementation failures

### INT-1 — Library code prints to stdout

- **Class:** Internal implementation failure
- **Severity:** Low
- **Location:** `ASTNodes/parser.py:1206` (`print("Hi")`)

Debug output from the parser corrupts program output and cannot be disabled.
Symptom and fix are shared with LEAK-1.

### INT-2 — `RUN130` converts internal faults into catchable runtime errors

- **Class:** Internal implementation failure
- **Severity:** Medium (masks bugs)
- **Location:** `B_Sharp/builtins.py:27-57`

Every builtin call is wrapped in `try/except Exception` and any host exception
becomes `RUN130` with `str(e)` as the detail. Example: printing a self-referential
struct produces

```
__writeln: maximum recursion depth exceeded
```

as a normal `RunTimeError` that user code can `catch`. This prevents a
`RecursionError` traceback (good) but makes interpreter bugs look like user
errors and discards the traceback/location (bad). There is no distinct
"internal error" class.

### INT-3 — No top-level handler for unexpected host exceptions

- **Class:** Internal implementation failure
- **Severity:** High (it is why LEAK-1/LEAK-3 reach the user)
- **Location:** `bsharp.py` `main()` / `run_source()`

The CLI lets any unexpected exception propagate to Python's default handler.
A catch-all at the boundary that emits a distinct internal-error diagnostic
(while preserving the traceback in debug mode) would turn every future leak into
a controlled, reportable failure.

### INT-4 — No wall-clock or instruction budget

- **Class:** Internal implementation failure (operational)
- **Severity:** Low–Medium
- **Test:** `test_stress_and_fuzz.py::TestExecutionLimits::test_interpreter_has_no_wall_clock_step_limit`

`while true { var x = 1 }` runs until an external kill. The interpreter has
depth guards (`RUN007`, `SYN033`) but no time/step budget, so the CLI has no way
to bound untrusted programs. The audit suite compensates with per-batch
subprocess timeouts.

### INT-5 — Documentation drift

- **Class:** Internal implementation failure (process)
- **Severity:** Low
- **Location:** `.agents/MISMATCHES.md`

Four entries contradict the implementation (all re-verified by execution):

| Entry | Claim | Reality |
|---|---|---|
| M-LEX-1 | `...` emits `ELLIPSIS` **and** `DOTDOT`; fix = add `else` | `DOTDOT` + `DOT`; `ELLIPSIS` never emitted; `peek(2)` guard is dead |
| M-LEX-2 | `panic`/`allow`/`remember` always fail | Macro name ignored; `!panic enforce` etc. succeed |
| M-PP-2 | Optional `]` after `[#ifver` accepted | `[#ifver __GNU_LINUX]` → `SYN007` |
| M-SYN-1 | Container placement enforced at runtime | Enforced at **parse** time with `SYN088` |

The file also cites `Grammar/Lexical.grammar`, which does not exist; the only
grammar is `B_Sharp/Grammar/semantics.grammar`.

---

## 9. Findings — Expected B# errors (verified, not defects)

The full catalogue exercised by the audit is tabulated in
`PYTHON_EXCEPTION_LEAKAGE.md` §"Verified safe: non-leaking error paths"
(100+ rows). Summary by class:

| Family | Examples verified | Representative codes |
|---|---|---|
| Lexer | illegal character, double decimal, unterminated string/comment, bad escape, bad char literal, bad numeric suffix | LEX001, LEX002, SYN002, SYN003, SYN004, SYN082, SYN083 |
| Parser/validator | missing expression, unclosed grouping/list/block, bad function/for/do/while headers, missing catch, unknown error type, bad pragma, late macro, container in function, duplicate/trailing-comma parameter, shadowing, self misuse | SYN003–SYN092, SHD001, CMP001 |
| Variables/scope | duplicate declaration, const reassignment, undefined read/write, tuple-unpack arity | ASN001, ASN003, ASN007, MOD002 |
| Functions | named-vs-positional errors, duplicate/unknown parameter, wrong arity, recursion depth, return outside function, missing return | RUN007, RUN008, RUN028, RUN122, RUN141–RUN143 |
| Control flow | break/continue outside loop | RUN024, RUN025 |
| Collections | index bounds, growth limit, bad push index, tuple immutability, append arity, push on non-list, const mutation, non-integer index | RUN011, RUN021–RUN023, RUN109, RUN110, RUN139, MOD001 |
| Types/arithmetic | division/modulo by zero, non-integer modulo, infinity/NaN arithmetic, char/bool/none arithmetic, narrowing rejection | RUN099–RUN104, ASN005 |
| Builtins | bad conversions, bad format template, unexpected arguments, bad cast | RUN131–RUN138 |
| Structs | too many positional, unknown/duplicate field, mixed args, temporary mutation, definition mutation, unknown field | RUN097, RUN140, RUN141, RUN143, RUN144, MOD003, MOD004 |
| Containers | placement, arithmetic, call, `::` misuse, `self` misuse | SYN088, SYN091, SYN092, RUN145–RUN149 |
| Modules | unknown symbol, missing file, circular import, shadowing | RUN016, RUN017, RUN020, RUN026, IMP001, ASN001 |

These are **correct** behaviour: the implementation detects the mistake and
returns a diagnostic object with a code, location and message.

---

## 10. Severity-ranked summary

| Rank | ID | Class | Severity | Silent? |
|---|---|---|---|---|
| 1 | LEAK-1 | Python exception leakage | High | No (traceback) |
| 2 | LEAK-3 | Python exception leakage | High | No (traceback) |
| 3 | SEM-1 | Incorrect behavior | Medium–High | **Yes** |
| 4 | SEM-2 | Incorrect behavior | Medium | **Yes** |
| 5 | SEM-4 | Incorrect behavior (scope) | Medium | Partly |
| 6 | SEM-8 | Incorrect behavior (type safety) | Medium | **Yes** |
| 7 | SEM-10 | Incorrect behavior (type model) | Medium | Partly |
| 8 | SEM-5 | Unclear behavior (copy semantics) | Medium | **Yes** |
| 9 | SEM-6 | Unsupported feature (struct annotations) | Medium | No |
| 10 | CLI-1 | Tooling | Medium | **Yes** (wrong stream) |
| 11 | INT-2 | Internal failure (masking) | Medium | **Yes** |
| 12 | INT-3 | Internal failure | High (enabler) | No |
| 13 | SEM-7 | Incorrect behavior | Low–Medium | No |
| 14 | SEM-3 | Incorrect behavior (inconsistent) | Low–Medium | No |
| 15 | CLI-2 | Tooling | Low–Medium | **Yes** |
| 16 | INT-4 | Internal failure (operational) | Low–Medium | No |
| 17 | LEAK-2 | Incorrect behavior (lexer) | Low | No |
| 18 | SEM-9 | Incorrect behavior (lexer) | Low | No |
| 19 | SEM-11 | Unclear behavior (loop body) | Low | **Yes** |
| 20 | SEM-12 | Incorrect behavior (macros) | Low | **Yes** |
| 21 | SEM-13 | Incorrect behavior (preprocessor) | Low | **Yes** |
| 22 | SEM-14 | Unclear behavior (overflow) | Low | **Yes** |
| 23 | SEM-15 | Unclear behavior (naming) | Low | **Yes** |
| 24 | CLI-3/4/5 | Tooling | Low | No |
| 25 | INT-1 | Internal failure (debug print) | Low | **Yes** |
| 26 | INT-5 | Process (docs drift) | Low | **Yes** |
| 27 | UNSUP-1..9 | Unsupported feature | Low (by design) | No |

"Silent" = the program continues and produces a wrong or misleading result
without any diagnostic. Silent findings are the most dangerous because tests
that only check for crashes will not notice them.

---

## 11. Negative results — what was *not* found

These are as important as the defects, because they bound the risk:

- **No additional Python-exception leaks.** 57 curated leak probes and 900
  seeded fuzz programs (300 expression, 300 statement, 300 mutation) were
  executed out-of-process; every outcome was a value or a B# diagnostic. The
  only escaping exceptions were the deliberately triggered LEAK-1/LEAK-3.
- **No hangs.** Every batch ran under an explicit subprocess timeout. The one
  deliberately non-terminating program (`while true`) was killed by the test's
  own timeout, confirming INT-4 rather than a leak.
- **No crashes on malformed input.** 22 distinct malformed programs produce
  diagnostics, not tracebacks; 300 mutation-fuzzed programs likewise.
- **No state contamination between runs.** Interpreter instances are created
  per run in the harness; the CLI is process-isolated.
- **No non-determinism.** Golden snapshots matched exactly; seeded fuzz is
  reproducible.
- **No backend divergence to test.** No non-Python backend exists in this tree.

---

## 12. Recommendations, prioritized

### P0 — stop the leaks

1. **Remove the `_pass()` stub (LEAK-1).** Route `ifdef` to `SYN034` (or
   implement it) and delete `print("Hi")`.
2. **Give `BuiltinFunction` the operator protocol (LEAK-3).** Derive it from
   `Value` (preferred) or add a capability check in `visit_BinaryOpNode`.
3. **Add a top-level guard (INT-3).** Convert unexpected host exceptions into a
   distinct internal-error diagnostic, preserving the traceback when a debug
   flag is set.

### P1 — silent wrong answers

4. **Make incomparable comparisons raise `ComparisonError` (SEM-1)**, at least
   for mismatched types and for structs/errors. Decide whether structural
   equality is wanted; today structs are unequal to themselves.
5. **Fix collection truthiness (SEM-2).** Non-empty list/tuple/struct should be
   truthy, or `if` should reject non-Bool with a clear diagnostic.
6. **Unify `not` with `if` truthiness (SEM-3).**
7. **Decide and document the scope model (SEM-4).** `if` blocks should either
   scope or document that they do not.
8. **Decide and document copy semantics (SEM-5).** Do not leave list-copy vs
   struct-alias asymmetry implicit.
9. **Close the untyped-list hole (SEM-8)** or document that untyped lists are
   `any[]`.
10. **Print diagnostics to stderr (CLI-1)** and honour `NO_COLOR`/TTY detection
    (CLI-2).

### P2 — surface and documentation

11. **Support struct annotations (SEM-6)** — at least `var`/parameter annotations
    — or document the omission prominently.
12. **Add the missing `__is_*` predicates and make builtins assignable to
    `Function` (SEM-10)**.
13. **Fix the lexer `...` guard (LEAK-2)** and `5.0.type` member access (SEM-9).
14. **Document exit codes and `--measure` (CLI-3/4).**
15. **Correct `.agents/MISMATCHES.md` M-LEX-1, M-LEX-2, M-PP-2, M-SYN-1 (INT-5).**
16. **Add a wall-clock/step budget option (INT-4)** for untrusted execution.
17. **Stop using `RUN130` for internal faults (INT-2);** add an internal-error
    class.

---

## 13. Evidence index

| Artifact | Purpose |
|---|---|
| `Tests/audit/_harness.py` | In-process runner returning `(value, error)` |
| `Tests/audit/_leak_worker.py` | Out-of-process single-program worker |
| `Tests/audit/_batch.py` | Subprocess batch runner with timeout |
| `Tests/audit/test_invalid_programs.py` | 24 tests / 121 subtests: verified error-code table |
| `Tests/audit/test_valid_programs.py` | 30 tests / 110 subtests: verified values + copy semantics |
| `Tests/audit/test_python_exception_leakage.py` | 13 tests (3 xfail) / 18 subtests: leak gate + LEAK-1/2/3 |
| `Tests/audit/test_semantics_characterization.py` | 47 tests / 28 subtests: SEM-1..SEM-15 |
| `Tests/audit/test_stress_and_fuzz.py` | 22 tests: depth/width/fuzz/guards |
| `Tests/audit/test_large_programs.py` | 20 tests / 178 subtests: golden + invalid + defect fixtures |
| `Tests/audit/fixtures/0[1-6]_*.bsharp` | Six ≥300-line realistic programs |
| `Tests/audit/fixtures/expected/*.stdout` | Golden snapshots (and empty `.stderr`) |
| `Tests/audit/fixtures/invalid/` + `manifest.json` | 22 parse-error fixtures with expected code/class/stage |
| `Tests/audit/fixtures/defects/` | LEAK-1, LEAK-2, SEM-11 reproductions |
| `audit/PYTHON_EXCEPTION_LEAKAGE.md` | Full leak analysis, tracebacks, fix options |
| `audit/BASELINE_TEST_REPORT.md` | Pre-existing suite, corrected counts, gap closure |
| `audit/TEST_COVERAGE_REPORT.md` | Coverage map and remaining gaps |
| `audit/STRESS_TEST_REPORT.md` | Bounds, performance, fuzz design |
| `audit/FINAL_STATUS.md` | Deliverables, final counts, no-production-change statement |
| `audit/CODEBASE_ARCHITECTURE.md` | Architecture and data-flow description |

---

## 14. Bottom line

The implementation is **functionally broad and diagnostically disciplined**: it
handles the majority of user mistakes with coded, located B# errors and it does
not leak host exceptions from the paths that the author remembered to guard.

Its weaknesses are concentrated in **three places**:

1. **Unguarded boundaries** — the parser's `ifdef` stub and operator dispatch
   produce host tracebacks (LEAK-1, LEAK-3).
2. **Silent semantic holes** — comparisons that answer `false`, collections
   that are always falsy, and type holes in untyped lists let wrong programs
   run to completion (SEM-1, SEM-2, SEM-8).
3. **An inconsistent object model** — `BuiltinFunction` outside `Value`,
   structs by reference vs lists by value, `if` bodies outside the scope model,
   and structs missing from the type grammar (SEM-5, SEM-6, SEM-10, SEM-4).

All of the above are reproducible with the fixtures and tests in
`Tests/audit/`, and all of them can be fixed without changing the language's
surface syntax. No production file was modified to produce this report.