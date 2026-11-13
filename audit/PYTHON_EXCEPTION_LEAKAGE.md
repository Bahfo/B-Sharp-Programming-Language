# B# Language — Python Exception Leakage Investigation

**Audit commit:** `22089c3` (branch `main`)
**Date:** 2026-11-13
**Method:** every claim below was reproduced by execution, in-process
(`B_Sharp.frontend.parse_source` + `Interpreter.visit`) and end-to-end through
the CLI (`python3 bsharp.py <file>`). Nothing here is inferred from reading
code alone; the code references are given so the root cause can be confirmed.

---

## Executive Summary

| ID | User-visible trigger | Host exception | True leak? | Severity |
|----|----------------------|----------------|------------|----------|
| LEAK-1 | `[#ifdef]` directive | `AttributeError: 'NoneType' object has no attribute 'pos_start'` / `'pos_end'` | **Yes** | High |
| LEAK-2 | `...` in source | none — lexes as `TOKEN_DOTDOT` + `TOKEN_DOT` | **No** (lexer defect) | Low |
| LEAK-3 | any binary operator, `is`, or `not` on a builtin function | `AttributeError: 'BuiltinFunction' object has no attribute ...` | **Yes** | High |

Two genuine Python-exception leaks were confirmed (**LEAK-1**, **LEAK-3**).
LEAK-2 was previously filed as a leak but is not one: it produces no Python
exception at all. It is a lexer defect that silently mis-tokenises `...`; it is
retained under its original ID so cross-references stay stable, and is
classified in `COMPREHENSIVE_AUDIT_REPORT.md` as *incorrect language behavior*.

By contrast, **957 out-of-process executions** — 57 curated probes in
`Tests/audit/test_python_exception_leakage.py` plus 900 seeded fuzz programs in
`test_stress_and_fuzz.py` — produced **zero** additional escaping exceptions.
The leaks below are the complete set found.

---

## LEAK-1: `[#ifdef]` crashes the parser

- **Severity:** High
- **Category:** Parser crash → host `AttributeError`
- **Location:** `B_Sharp/ASTNodes/parser.py:1205-1206` (`_pass()`), reached from
  `parser.py:1226`, dereferenced at `B_Sharp/ASTNodes/nodes.py:173-176`
  (`StatementsNode.__init__`)
- **Reproduction fixture:** `Tests/audit/fixtures/defects/01_ifdef_crashes_parser.bsharp`

### Reproduction

```bsharp
var defined = 1
[#ifdef]
var branch = 2
[#endif]
__writeln(defined)
```

```bash
python3 bsharp.py Tests/audit/fixtures/defects/01_ifdef_crashes_parser.bsharp
```

### Observed

`stdout`:

```
Hi
```

`stderr` (exit code **1**):

```
Traceback (most recent call last):
  File ".../bsharp.py", line 139, in main
    run_file(args[0], measure_time=measure_time)
  ...
  File ".../B_Sharp/ASTNodes/parser.py", line 1394, in statements
    return res.success(StatementsNode(statement_list))
  File ".../B_Sharp/ASTNodes/nodes.py", line 176, in __init__
    self.pos_end = statement_nodes[-1].pos_end
AttributeError: 'NoneType' object has no attribute 'pos_end'
```

### Root cause

`Parser.statement()` dispatches `[#ifdef]` to a stub:

```python
# B_Sharp/ASTNodes/parser.py:1205
def _pass(self):
    print("Hi")
```

`_pass()` returns `None` instead of a `ParserResults`/AST node. It also prints
a debug string to `stdout`. `statements()` appends that `None` to its node
list, and `StatementsNode.__init__` immediately dereferences it:

```python
# B_Sharp/ASTNodes/nodes.py:173
if statement_nodes:
    self.pos_start = statement_nodes[0].pos_start   # line 174
    self.pos_end = statement_nodes[-1].pos_end      # line 176
```

Two consequences worth recording:

1. **The message is position-dependent.** It is not always `pos_end`.
   - `[#ifdef]` as the first statement → `'NoneType' object has no attribute 'pos_start'` (line 174).
   - `[#ifdef]` after any statement → `'NoneType' object has no attribute 'pos_end'` (line 176).
   - `[#ifdef]` as the only statement → `pos_start`.

   The shipped defect fixture has a leading `var defined = 1`, so the CLI
   reports `pos_end`; both are the same bug.

2. **`ifdef` is lexed but unimplemented.** `[#ifdef]` is in
   `PREDEFINED_MACROS` (`B_Sharp/tokens.py`), so the lexer emits
   `TOKEN_PREPROC`. Only `ifver` (`_check_version`) and the unimplemented
   `ifdef` are routed; every other predefined macro falls through to `SYN034`.

3. **`[#endif]` is silently accepted** anywhere; `statements()` returns an
   empty node list when it sees it (`parser.py:1381-1384`).

### Correct behaviour

The directive is either implemented or rejected with a B# syntax diagnostic
(e.g. `SYN034` "invalid syntax" as its siblings are). It must never raise a
host `AttributeError`, and it must never print to `stdout`.

### Pinned by

- `Tests/audit/test_python_exception_leakage.py::TestKnownLeakage::test_ifdef_raises_attribute_error`
  (characterization, currently passes)
- `...::test_ifdef_reports_a_bsharp_error` (`@expectedFailure` — the correctness
  contract; turns green the moment the bug is fixed)
- `Tests/audit/test_large_programs.py::TestDefectFixtures::test_ifdef_fixture_crashes_the_parser`
- `...::test_ifdef_leaks_attribute_error_directly`

---

## LEAK-2: `...` never lexes as `ELLIPSIS`  — *not a Python leak*

- **Severity:** Low (feature gap; no crash)
- **Category:** Lexer defect / incorrect tokenisation
- **Location:** `B_Sharp/lexer.py:401-413`, guard at line 402
- **Reproduction fixture:** `Tests/audit/fixtures/defects/02_ellipsis_never_lexes.bsharp`

### Reproduction

```python
from B_Sharp.lexer import Lexer
tokens, error = Lexer("<t>", "...").tokenize()
print([t.type for t in tokens if t.type != "EOF"])
```

### Observed

```
['DOTDOT', 'DOT']
```

`TOKEN_ELLIPSIS` is defined and the branch that would emit it exists, but it is
unreachable:

```python
# B_Sharp/lexer.py:401
elif self.current_char == ".":
    if self.peek(2) == "..":                     # line 402 -- never true
        tokens.append(Token(TOKEN_ELLIPSIS, pos_start=self.pos))
        self.forward(); self.forward(); self.forward()
    if self.peek() == ".":                       # line 407 -- no `else`
        tokens.append(Token(TOKEN_DOTDOT, pos_start=self.pos))
        self.forward(); self.forward()
    else:
        tokens.append(Token(TOKEN_DOT, pos_start=self.pos))
        self.forward()
```

`Lexer.peek(offset=1)` returns **one** character:

```python
# B_Sharp/lexer.py:51
def peek(self, offset=1):
    peek_index = self.pos.index + offset
    if peek_index < len(self.text):
        return self.text[peek_index]
    return None
```

So `self.peek(2)` yields a single `str` (e.g. `"."`), which can never equal the
two-character literal `".."`. The `ELLIPSIS` branch is dead. Execution then
falls into the `..` branch (line 407), consuming two dots, and the third dot is
consumed by the next loop iteration as `TOKEN_DOT`.

### Impact

`var range_end = 1 ... 5` parses as `1 .. 5` followed by a stray `.`, so the
program is rejected with `SYN034` rather than accepted — or, if `...` were
meant to be an error, the diagnostic points at the wrong token. No Python
exception is raised, hence reclassification.

### Note on repository documentation

`.agents/MISMATCHES.md` entry **M-LEX-1** describes this defect inaccurately.
It claims the lexer "emits `ELLIPSIS` and then falls through into the `..`
branch, emitting `DOTDOT` as well", and that the fix is "add the missing
`else`". Both statements are wrong for this commit:

- `ELLIPSIS` is **never** emitted (the guard is unreachable).
- Adding an `else` would not help; the guard itself must be corrected (e.g.
  compare `self.text[self.pos.index:self.pos.index + 3]`, or compare
  `self.current_char + (self.peek() or "")`).
- The file also points at `Grammar/Lexical.grammar`; no such file exists. The
  only grammar is `B_Sharp/Grammar/semantics.grammar`, which lists `ELLIPSIS`
  as a token but has no `ELLIPSIS` production.

The same entry is inaccurate about `panic`/`allow`/`remember` (**M-LEX-2**):
see `COMPREHENSIVE_AUDIT_REPORT.md` §"Repository documentation drift".

### Pinned by

- `Tests/audit/test_python_exception_leakage.py::TestKnownLeakage::test_ellipsis_currently_splits_into_dotdot_and_dot`
- `...::test_ellipsis_lexes_as_single_token` (`@expectedFailure`)
- `Tests/audit/test_large_programs.py::TestDefectFixtures::test_ellipsis_fixture_lexes_as_dotdot_plus_dot`

---

## LEAK-3: Every operator on a builtin function raises a host `AttributeError`

- **Severity:** High (broadest leak in the codebase; ordinary expressions reach it)
- **Category:** Interpreter type-model gap → host `AttributeError`
- **Location:** `B_Sharp/builtins.py:8` (`class BuiltinFunction`),
  `B_Sharp/ASTNodes/interpreter.py:306` (`visit_BinaryOpNode`)
- **Reproduction fixture:** inline (see below); test lives in
  `Tests/audit/test_python_exception_leakage.py::TestBuiltinFunctionLeakage`

### Reproduction

```bsharp
var same = __writeln == __writeln
```

```bash
python3 bsharp.py /tmp/leak.bsharp
```

### Observed

Exit code **1**, `stderr`:

```
Traceback (most recent call last):
  File ".../bsharp.py", line 139, in main
    run_file(args[0], measure_time=measure_time)
  ...
  File ".../B_Sharp/ASTNodes/interpreter.py", line 306, in visit_BinaryOpNode
    result, error = left.is_equal(right)
                    ^^^^^^^^^^^^^
AttributeError: 'BuiltinFunction' object has no attribute 'is_equal'
```

### Root cause

Every B# value type derives from `Value`, whose comparison/arithmetic methods
exist and return either a result or a `RunTimeError`
(`B_Sharp/ASTNodes/instances.py:79-95`). `BuiltinFunction` does not:

```python
# B_Sharp/builtins.py:8
class BuiltinFunction:          # not a Value subclass
    def __init__(self, name, func):
        self.name = name
        self.func = func
        self.pos_start = None
        self.pos_end = None
```

`visit_BinaryOpNode` assumes the left operand implements the operator protocol
and calls it unguarded (`interpreter.py:305-315`). With a `BuiltinFunction` on
the left, the `getattr` fails and the host exception escapes the interpreter:
there is no `except` around binary dispatch.

### Blast radius — verified operators

All of the following raise `AttributeError` when the builtin is the **left**
operand:

| Expression | Missing attribute |
|------------|-------------------|
| `__writeln == __writeln` | `is_equal` |
| `__writeln != __writeln` | `not_equal` |
| `__writeln < __writeln` | `less_than` |
| `__writeln > __writeln` | `greater_than` |
| `__writeln <= __writeln` | `less_than_equal` |
| `__writeln >= __writeln` | `greater_than_equal` |
| `__writeln + __writeln` | `addition` |
| `__writeln - __writeln` | `subtraction` |
| `__writeln * __writeln` | `multiplication` |
| `__writeln / __writeln` | `division` |
| `__writeln % __writeln` | `integer_division` |
| `__writeln ~ __writeln` | `modulo` |
| `__writeln ^ __writeln` | `power` |
| `__writeln and __writeln` | `and_` |
| `__writeln or __writeln` | `or_` |
| `__writeln is __writeln` | `is_equal` |
| `not __writeln` | `not_` |

### The leak is asymmetric

`visit_BinaryOpNode` dispatches on the **left** operand. Putting the builtin on
the right avoids the leak because the other operand's method returns a normal
`false`:

```bsharp
fn f() { return 1 }
f == __writeln      // -> false, no leak
__writeln == f      // -> AttributeError
```

This asymmetry is itself evidence of the missing type check: the same
comparison succeeds or crashes depending only on operand order.

### Related values that do **not** leak (for contrast)

- `if (__writeln) then 1 else 2` → `1`; `BuiltinFunction.true_()` exists.
- `__writeln.type` → `"Function"`; attribute access is handled by
  `visit_GetNode`, not by the operator protocol.
- User-defined `Function` values complete the protocol; `fn f(){} f == 1` → `false`.
- Container values are guarded with their own `RUN145` diagnostic.

So the defect is specific to `BuiltinFunction` (and any future `Value`
look-alike that bypasses `Value`).

### Correct behaviour

Either `BuiltinFunction` should derive from `Value` (inheriting the safe
`false`/`RUN099` defaults), or `visit_BinaryOpNode` should verify the operand
implements the operator and otherwise emit `RUN099`. In both cases the builtin
must never produce a host traceback.

### Pinned by

- `Tests/audit/test_python_exception_leakage.py::TestBuiltinFunctionLeakage::test_every_binary_operator_leaks_attribute_error`
- `...::test_is_operator_and_unary_not_leak_too`
- `...::test_builtin_on_the_right_hand_side_is_safe`
- `...::test_truthiness_of_a_builtin_is_defined`
- `...::test_builtin_function_comparison_reports_bsharp_diagnostic` (`@expectedFailure`)
- `...::test_leak_reaches_the_cli_as_a_traceback` (end-to-end)

---

## Leakage risk assessment

### Why there are not more leaks

The interpreter has two broad catch-alls that absorb most host errors before
they reach the user:

1. **`BuiltinFunction.execute()`** (`B_Sharp/builtins.py:27-57`) wraps the
   builtin call in `try/except Exception` and converts anything raised into
   `RUN130`, with `str(e)` as the detail:

   ```python
   except Exception as e:
       return res.failure(RunTimeError(
           call_pos_start, call_pos_end, "RUN130",
           {"function_name": self.name, "error_details": str(e)}))
   ```

   This is why a self-referential struct printed with `__writeln` yields
   `RUN130: __writeln: maximum recursion depth exceeded` instead of a host
   `RecursionError`. It is effective, but it also **masks** genuine
   implementation failures: a Python bug inside a builtin becomes an ordinary
   B# runtime error that a program can `catch`. The user sees no traceback and
   no hint that the interpreter is at fault.

2. **Bounds/depth guards** (`RUN007` for call depth, `SYN033` for parse depth)
   keep runaway recursion inside B# diagnostics.

The leaks that remain are on paths *outside* those catch-alls: the parser
(LEAK-1) and operator dispatch (LEAK-3).

### High-risk areas still worth monitoring

| Area | Status | Note |
|------|--------|------|
| `BuiltinFunction.execute()` | Absorbs host errors → `RUN130` | Safe from leaks, but hides internal faults (see above) |
| `Interpreter.visit` dispatch (`interpreter.py:98-111`) | `RUN001` fallback | Safe |
| Module loading (`interpreter.py:1730-1822`) | `RUN016`/`RUN017` | Safe |
| Operator dispatch (`visit_BinaryOpNode`) | **Leaks (LEAK-3)** | Left operand protocol assumed |
| Parser predefined macros (`parser.py:1205`) | **Leaks (LEAK-1)** | Stub returns `None` |
| `struct.unpack/pack` in `to_f32` | Not reached by tested inputs | Low priority |

---

## Verified safe: non-leaking error paths

The audit suite exercises the whole diagnostic catalogue. Every input below
produces a B# diagnostic object (or a clean value); none escapes as a Python
exception.

### Lexer errors

| Input | Code |
|-------|------|
| `var a = @` | LEX001 |
| `var x = 1.2.3` | LEX002 |
| `var s = "unterminated` | SYN003 |
| `var s = "bad\q"` | SYN002 |
| `/* unterminated` | SYN004 |
| `var c = 'ab'` | SYN082 |
| `var x = 5.0b` | SYN083 |

### Parser / syntax errors

| Input | Code |
|-------|------|
| `var x = 1 ... 5` | SYN034 (consequence of LEAK-2) |
| `[#ifver] __BOGUS … [#endif]` | SYN007 |
| `try { var x = 1 }` | SYN032 |
| `try { } catch (UnknownError e) { }` | SYN029 |
| `!pragma precision 13` | SYN078 |
| `!pragma frobnicate` | SYN080 |
| `__writeln(1)` then `!pragma enforce` | SYN069 |

### Runtime errors — variables and scope

| Input | Code |
|-------|------|
| `var x = 1` / `var x = 2` | ASN001 |
| `const c = 1` / `c = 2` | MOD002 |
| `ghost = 5` | ASN003 |
| `ghost` | ASN003 |
| `var a, b = (1, 2, 3)` | ASN007 |

### Runtime errors — functions

| Input | Code |
|-------|------|
| `f(x = 1, 2)` | RUN141 |
| `f(a = 10)` | RUN142 |
| `f(10, x = 20)` | RUN143 |
| `f(1, 2, 3)` (2 params) | RUN122 |
| `fn loop() { return loop() }` | RUN007 |
| `return 5` at top level | RUN008 |
| `fn g() -> Long { var x = 5 }` | RUN028 |

### Runtime errors — control flow

| Input | Code |
|-------|------|
| `break` at top level | RUN024 |
| `continue` at top level | RUN025 |

### Runtime errors — collections

| Input | Code |
|-------|------|
| `l[5]` on 2-element list | RUN011 |
| `l[-3]` on 2-element list | RUN011 |
| `l[1000001] = 9` | RUN110 |
| `l.push(9, 5)` | RUN109 |
| `t.push(3)` on tuple | RUN139 |
| `l.append()` | RUN023 |
| `5.push(1)` | RUN022 |
| `const cl = [1,2]` / `cl.push(3)` | MOD001 |
| `l[1.5]` | RUN021 |
| `l[true]` | RUN021 |

### Runtime errors — types and arithmetic

| Input | Code |
|-------|------|
| `var x : Integer = 5.0` | ASN005 |
| `var x : Short = 500` | ASN005 |
| `5 / 0` | RUN100 |
| `5 % 0` | RUN100 |
| `5 ~ 0` | RUN104 |
| `7.0 % 2` | RUN101 |
| `10 ^ 400` | wraps to `0` (no error) |
| `inf + 5` | RUN099 |
| `'a' + 1` | RUN099 |
| `true + 5` | RUN099 |
| `none + 5` | RUN099 |

### Runtime errors — built-ins

| Input | Code |
|-------|------|
| `__to_Long("abc")` | RUN136 |
| `__to_Long([1])` | RUN137 |
| `__to_Long()` | RUN135 |
| `__to_Long(1, 2)` | RUN135 |
| `__to_Double([1])` | RUN137 |
| `__format()` | RUN131 |
| `__format(123)` | RUN132 |
| `__time__(1)` | RUN138 |
| `cast("abc", Long)` | RUN136 |
| `cast([1], Long)` | RUN137 |
| `cast(inf, Long)` | RUN137 |

### Runtime errors — structs

| Input | Code |
|-------|------|
| `S(1, 2)` (one field) | RUN140 |
| `S(noob = 1)` | RUN144 |
| `S(a = 1, 2)` | RUN141 |
| `S(a = 1, a = 2)` | RUN143 |
| `P().x = 5` | MOD004 |
| `Pt.x = 5` | MOD003 |
| `P().unknown` | RUN097 |

### Runtime errors — containers

| Input | Code |
|-------|------|
| `container Bad {}` inside function / if / while / for | SYN088 |
| `self.score` outside a container | RUN149 |
| `container P { self::x }` | SYN091 |
| `container P { self = 5 }` | SYN092 |
| `Player()` | RUN148 |
| `Player + 1` | RUN145 |
| `cast(Player, String)` | RUN145 |
| `var x = 1` / `x::y` | RUN146 |

### Import / module errors

| Input | Code |
|-------|------|
| `using "lib:nosuch"` | RUN020 |
| `using "does_not_exist"` | RUN026 |
| circular import | IMP001 |
| `var x = 99` then `using "lib:x"` | ASN001 |

### Definition errors

| Input | Code |
|-------|------|
| `fn foo(foo : Long) { }` | SHD001 |
| `fn dup(a : Long, a : Long) { }` | SYN062 |
| duplicate container | ASN001 |
| container member name collision | ASN001 |

---

## Recommendations

### 1. Fix LEAK-1 — replace the `_pass()` stub

`Parser._pass()` must stop returning `None` and stop printing. Minimal fix:
delete the `ifdef` branch so it reaches the existing `SYN034` fallback, or
return a real node. Either way, delete `print("Hi")`:

```python
# parser.py:1222
if self.current_token.type == TOKEN_PREPROC:
    if self.current_token.value == "ifver":
        return self._check_version()
    return res.failure(B_SharpSyntaxError(
        self.current_token.pos_start, self.current_token.pos_end, "SYN034"))
```

### 2. Fix LEAK-2 — correct the ellipsis guard

```python
# lexer.py:401
elif self.current_char == ".":
    if self.text.startswith("...", self.pos.index):
        ...  # emit ELLIPSIS and forward 3
    elif self.peek() == ".":
        ...  # emit DOTDOT and forward 2
    else:
        ...  # emit DOT and forward 1
```

Add a lexer unit test asserting `[...].type == [TOKEN_ELLIPSIS]`.

### 3. Fix LEAK-3 — give `BuiltinFunction` the operator protocol

Preferred: make `BuiltinFunction` inherit from `Value` and let the safe
defaults apply (`==` → identity/false, arithmetic → `RUN099`). Alternatively,
add an explicit capability check in `visit_BinaryOpNode`:

```python
method = getattr(left, op_method_name, None)
if method is None:
    return res.failure(RunTimeError(..., "RUN099", {...}))
```

Regression test: every operator applied to a builtin must produce either a
value or an `Error` instance, never an `AttributeError`.

### 4. General hardenings (not leaks today, but reduce future risk)

- Add a top-level `except Exception` around the parser and interpreter entry
  points that converts unexpected host errors into a distinct internal-error
  diagnostic. Today LEAK-1/LEAK-3 escape to Python's default handler.
- Do not use `RUN130` for interpreter-internal faults; a distinct "internal
  error" diagnostic would keep `str(e)` masking from hiding bugs.
- Remove the debug `print` calls that write to `stdout` from library code.

### 5. Monitoring

- `Tests/audit/test_python_exception_leakage.py` is the regression gate. Its
  `TestNoLeakage*` classes run probes out-of-process and fail on any escaping
  exception, so a new leak fails loudly.
- The known-leak probes are deliberately excluded from the general gate and
  pinned individually, so the gate stays green while any *new* leak is red.

---

## Reproduction commands

```bash
# Full leakage suite (out-of-process, timeout-bounded)
python -m pytest Tests/audit/test_python_exception_leakage.py -q

# LEAK-1
python3 bsharp.py Tests/audit/fixtures/defects/01_ifdef_crashes_parser.bsharp

# LEAK-2
python3 -c "from B_Sharp.lexer import Lexer; \
  print([t.type for t in Lexer('<t>', '...').tokenize()[0] if t.type != 'EOF'])"

# LEAK-3
printf 'var same = __writeln == __writeln\n' > /tmp/leak.bsharp
python3 bsharp.py /tmp/leak.bsharp

# Whole audit suite
python -m pytest Tests/audit/ -q
```

Expected today (defects present):

```
LEAK-1  -> exit 1, stdout "Hi", stderr AttributeError: ... 'pos_end'
LEAK-2  -> ['DOTDOT', 'DOT']
LEAK-3  -> exit 1, stderr AttributeError: 'BuiltinFunction' object has no attribute 'is_equal'
```

Expected after fixes:

```
LEAK-1  -> exit 2, stdout "", stderr: Error: ... (SYN034)
LEAK-2  -> ['ELLIPSIS']
LEAK-3  -> exit 1, stdout "", stderr: Error: RunTime Error (RUN099)   [or a successful comparison]
```