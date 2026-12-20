# Feature Specification: Two numeric types (`Integer` and `Float`)

Status: Implemented (B# 0.2.0)
Owner approval: 2026-12-20, in conversation: "Go with my plan then ...
Go with my plan." The plan: delete the other number types, rename `Long`
to `Integer` and `Double` to `Float`.
Defaults taken for the open points (recommended in the plan, not
objected to): removed names are an error with a hint, not aliases;
literal suffixes are removed; the release is 0.2.0.

## Problem and objective

B# had six numeric types (`Short` i8, `Single` i16, `Integer` i32, `Long`
i64, `Float` f32, `Double` f64). They existed for the D transpiler, which
is paused, and the interpreter does not store smaller sizes anyway (every
number is a Python object). The extra types made type enforcement harder
(literal narrowing, D006) without a benefit. B# keeps two.

## Old versus new behavior

| | Before 0.2.0 | 0.2.0 |
|---|---|---|
| Integer type | `Long` (64-bit), plus `Short`/`Single`/`Integer` (8/16/32-bit) | `Integer` (64-bit, exactly the old `Long`) |
| Float type | `Double` (64-bit), plus `Float` (32-bit, rounded per op) | `Float` (64-bit, exactly the old `Double`) |
| `var x : Integer = 3000000000` | ASN005 (32-bit range) | ok |
| `16777217.0f` / `cast(16777217, Float)` | `16777216.0` (binary32) | (suffix removed) / `16777217.0` |
| `var x : Short = 1`, `var x : Long = 1` | ok | SYN107 "Type 'Long' was removed in B# 0.2.0", hint: use `Integer` |
| `5L`, `5i`, `5b`, `5s`, `1.5f`, `1.5d` | typed literals | SYN108 "Numeric suffix ... was removed" |
| `5if`, `5for`, `5x` | `5` then a word | unchanged |
| Mixed arithmetic | promotes by rank (`Short + Integer` -> `Integer`, `Long + Float` -> `Double`, ...) | `Integer + Float` -> `Float`, same type keeps its type |
| `/` | `Double` | `Float` (same value) |
| Integer overflow | MTH001 per type width | MTH001 at the 64-bit limits (as the old `Long`) |
| `cast(x, T)` targets | six numeric types, Char, String, Bool | `Integer`, `Float`, Char, String, Bool |
| Builtins | `__is_Short/Single/Integer/Long/Float/Double`, `__to_Long`, `__to_Double` | `__is_Integer`, `__is_Float`, `__to_Integer`, `__to_Float` |
| Typed arrays | `Short[]` ... `Double[]` | `Integer[]`, `Float[]` |
| `.type` of `5` / `1.5` | `"Long"` / `"Double"` | `"Integer"` / `"Float"` |
| D006 (typed arrays did not narrow literals) | open defect | retired: nothing smaller to narrow into |

Unchanged: kind-strict annotations (`var x : Float = 1` and
`var x : Integer = 2.0` are ASN005), exact-type assignment between
variables (`cast` converts), checked overflow, `!pragma precision`,
printing of both types.

## Implementation (delete first, then rename)

1. Deleted the old 32-bit `Integer`/`Float`, `Short`, `Single` (classes,
   array classes, `typesys.TYPES` rows, keywords, predicates, binary32
   helpers `to_f32`/`f32_repr`, `SUFFIX_TO_TYPE`, suffix lexing).
2. Renamed `Long` -> `Integer`, `Double` -> `Float` (classes, arrays,
   `TYPES`, keywords, builtins, messages, StdLib, tests).
   The order matters: renaming first would collide with the old names.
3. Lexer: `tokens.REMOVED_TYPE_NAMES` -> SYN107 in `identifiers()`;
   `tokens.REMOVED_NUMERIC_SUFFIXES` -> SYN108 in `numberize()`
   (only when the letter is not glued to a longer word). SYN083 (invalid
   suffix for a literal) was retired with the suffixes.

## Compatibility impact

Breaking: every program using `Short`, `Single`, `Long`, `Double`, a
suffix, or the 32-bit meaning of `Integer`/`Float`. The SYN107/SYN108
hints name the fix. Results change only where code relied on 32-bit
`Float` rounding or 8/16/32-bit overflow.

## Acceptance tests

- `Tests/unit/types/test_typesys.py` (two-type table, removed names absent)
- `Tests/unit/types/test_annotations_runtime.py::test_removed_*`
- `Tests/unit/lexer/test_lexer.py::test_removed_*`
- Updated arithmetic, overflow, cast, variadic, array and conformance
  tests (R4.4, R4.6 now use 64-bit `Integer` limits).

## Not changed

- `.agents/corpus/*.json` is a historical record of observed behavior and
  already differed from the interpreter before this change; it still
  uses the old names.
