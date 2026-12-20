# Feature Specification: Variadic functions

Status: Implemented (Phase 1 and Phase 2)
Owner approval: 2026-12-19, in conversation: "make it a list design, and start implementation" (Phase 1); "Do the next phase." (Phase 2)

## Problem and objective

Functions such as `print` need an unbounded number of arguments:
`print(x1, x2, x3, ...)`. Before this feature the only option was passing
one List (`print([x1, x2])`).

## Scope

### Included (Phase 1)

- `name...` and `name... : T` as the last parameter of `fn`/`function`
  definitions, including container methods.
- Binding surplus positional arguments into a List (untyped) or `T[]`
  (typed).
- Lexer fix so `...` is one `ELLIPSIS` token (defect D003).
- `StdIO/print` converted to `print(values...)`; Phase 2 adds `sep`/`end`.

### Included (Phase 2)

- Name-only parameters after the variadic:
  `fn print(values..., sep : String = " ", end : String = "\n")`.
- Call-site spread `f(xs...)`: expands a List/Array/Tuple into positional
  arguments before binding.

### Explicitly excluded

- Variadic struct constructors (fields are fixed).
- Passing the variadic by name; defaults on the variadic.
- Name-only parameters without a variadic (no bare marker like Python's `*`).
- Spreading strings (`"abc"...` is RUN156).
- An `Any` type.

## Existing behavior (before)

- `...` lexed as `TOKEN_DOTDOT, TOKEN_DOT` (`lexer.py`, `peek(2) == ".."`
  compared one character with two), so no syntax could use it.
- Surplus positional arguments: RUN122.

## Proposed behavior

```bsharp
fn show(values...) { return values }
show()                    // []                       (List)
show(1, "two", 3.0)       // [1, "two", 3.0]

fn sum(nums... : Integer) -> Integer { ... }
sum(1, 2, 3)              // nums is an Integer[] [1, 2, 3]

fn log(level : String, parts...) { ... }
log("INFO", "a", 1)       // level = "INFO", parts = ["a", 1]
```

Invalid:

| Program | Error |
|---|---|
| `fn f(a..., b...) {}` | SYN098 only one variadic |
| `fn f(a... = 1) {}` | SYN099 variadic cannot have a default |
| `fn f(xs...) {}` then `f(xs = [1])` | RUN154 variadic cannot be passed by name |
| `fn f(xs... : Integer) {}` then `f(1, 2.5)` | ASN005 (per-argument type check failed) |

### Phase 2: name-only parameters and spread

```bsharp
fn print(values..., sep : String = "", end : String = "\n") { ... }
print(1, 2, 3, sep = ", ")          // 1, 2, 3
fn debug(parts...) { print("[debug]", parts..., sep = " ") }
debug("x =", 5)                     // [debug] x = 5
fn add(a, b) { return a + b }
add([2, 3]...)                      // 5: spread works for any callee
```

| Program | Error |
|---|---|
| `fn tag(parts..., label) {}` then `tag(1)` | RUN155 required name-only parameter not named |
| `f(xs = [1]...)` | SYN100 a named argument cannot be spread |
| `f(5...)`, `f("abc"...)` | RUN156 only List, Array and Tuple spread |
| `fn add(a, b) {}` then `add([1, 2, 3]...)` | RUN122 (ordinary count check after expansion) |

## Semantics

- Syntax and parsing: `param = IDENTIFIER , [ "..." ] , [ ":" , type ] , [ EQ , expression ]`;
  a variadic may not have `EQ` and must be the last parameter. Parsed by
  `Parser._parse_param`; `FunctionDefNode.variadic_name` names it.
- Binding (`Function._bind_arguments`): positional arguments fill the
  parameters before the variadic in order; every remaining positional
  argument goes to the variadic (empty when none). Parameters after the
  variadic are name-only: reachable only as `name = value`; without a
  default they must be named on every call (RUN155). Named arguments may
  name any parameter except the variadic (RUN154). Positional-after-named
  stays RUN141.
- Spread (`SpreadNode`, `Interpreter._expand_spread`): `expr...` in a
  call (functions, builtins, struct constructors, methods, `self.m(...)`)
  evaluates `expr` and passes its elements as separate positional
  arguments, before binding, at that position; any number of spreads, in
  any positional slot. Spread elements are values, not literals (no
  literal narrowing). Only List/Array/Tuple (RUN156). A named argument
  cannot be spread (SYN100). `...` outside call arguments is SYN034.
- Types and conversions (`Function._build_variadic`): each argument is
  treated as an argument to an ordinary parameter of type `T`: numeric
  literals are checked (`f(1, 2.5)` into `Integer` fails), a List converts into an array
  element type, and the exact-type rule applies (ASN005). The collection
  is `T[]` when `resolve_type("T[]")` exists (scalar element types),
  otherwise a List whose elements were checked (e.g. `: Function`,
  `: List`). Untyped: List, and the parameter is weakly typed like any
  untyped parameter.
- Mutation and references: the collection is newly built per call and
  list arguments are copied, so the callee never mutates caller data.
- Enforce mode: the variadic is exempt from SYN076 (there is no `Any`
  type for a heterogeneous `values...`); fixed parameters still need types.

## Compatibility impact

- Preserved: every non-variadic function; surplus arguments still RUN122.
- `print` defaults (`sep = ""`, `end = "\n"`) keep the original output;
  `print()` still writes nothing.
- Changed: `...` is one token (it had no valid use before).
- Changed: `StdIO/print` takes values directly. `print([1, 2, 3])` now
  prints the list as one value (`[1, 2, 3]`); use `print(1, 2, 3)`.
  Output format unchanged (no separator, newline; `print()` writes nothing).

## Acceptance tests

- `Tests/unit/runtime/test_variadic.py` (binding, typing, copies, errors).
- `Tests/unit/lexer/test_lexer.py` ellipsis tokenization.
- `Tests/integration/test_stdlib.py::test_stdio_print`.
- `Tests/regression/test_fixed_defects.py::test_r034_ellipsis_never_lexed`.

## Implementation boundaries

`B_Sharp/lexer.py`, `ASTNodes/parser.py`, `ASTNodes/nodes.py`,
`ASTNodes/instances.py`, `ASTNodes/interpreter.py`,
`Errors/error_catalog.py`, `StdLib/StdIO/stdi.bsharp`.

## Approval record

Decision: Approved (Phase 1 and Phase 2)
Approved scope: List-based variadic design; Phases 1 and 2 as above.
Decision notes: List chosen over Tuple so a function may modify its own
copy of the arguments, consistent with ordinary parameters.
