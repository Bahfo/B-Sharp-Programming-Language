# Feature Specification: Conditional compilation (`[#define]`, `[#ifdef]`)

Status: Implemented
Owner approval: 2026-12-20, in conversation: "Implement it then that way. That looks good."
(decisions: defines are per file; names only, no values)

## Problem and objective

`[#ifdef]` crashed the parser (defect D001: `Parser._pass()` was a stub),
and `[#define]` had no syntax. Programs need build-time switches (debug
code, platform capabilities) without C-style text substitution.

## Scope

### Included

- `[#define] NAME`: declares NAME for the rest of the file.
- `[#ifdef] NAME` / `[#ifndef] NAME` ... `[#endif]`.
- `[#else]` for `[#ifdef]`, `[#ifndef]` and `[#ifver]` (at most one).
- `bsharp ... -D NAME` / `-DNAME` / `--define NAME` (also starts the REPL
  when no file is given).
- Built-in names: `__BSHARP` and the host OS name (`__GNU_LINUX`,
  `__NT_KERNEL`, `__DARWIN`).

### Explicitly excluded

- Values (`[#define] NAME value`, SYN106) and text substitution.
- `[#elif]`, `[#undef]`, `[#if expr]`.
- Defines inherited through `using`.
- Reading a defined name as a value in code.

## Existing behavior (before)

- `[#ifdef]` → host `AttributeError` traceback (D001).
- `[#define] X 1` → SYN034; a stray `[#endif]` → SYN034.
- `[#ifver]` had no `[#else]`.

## Proposed behavior

```bsharp
[#define] DEBUG

[#ifdef] DEBUG
    __writeln("debug build")
[#else]
    __writeln("release build")
[#endif]

[#ifver] __GNU_LINUX
[#define] HAS_POSIX        // a conditional block is still the top level
[#endif]
```

## Semantics

- Resolved while parsing (`Parser._conditional_block`): the chosen
  branch's statements are kept; the other branch is skipped token by
  token (tracking nested blocks), so it never becomes code and may contain
  anything lexable.
- A name is defined when: an earlier `[#define]` in the same file declared
  it (source order; a `[#define]` in a skipped branch does not count), or
  `-D NAME` was given for the run, or it is built in.
- `[#define]` declares no variable and does nothing at run time;
  `var DEBUG = true` does not make `[#ifdef] DEBUG` true and
  `__writeln(DEBUG)` after `[#define] DEBUG` is ASN003.
- Scope: per file. A module's `[#define]` never affects its importer or
  vice versa; `-D` applies to every file of the run. REPL lines keep names
  defined on earlier lines (stored on the `<stdin>` `FileConfig`; a failed
  line defines nothing).
- `[#define]` only at the top level of a file: not inside function,
  control-flow, `try`/`catch` or container bodies (SYN102). Conditional
  blocks are transparent. Repeating a define is harmless.
- `[#ifver]` stays strict (OS names only, SYN007); `[#ifdef] __GNU_LINUX`
  gives the same answer.

## Errors

| Program | Error |
|---|---|
| `[#ifdef]`, `[#define]`, `[#define] 3` | SYN101 expected a name |
| `fn f() { [#define] X }` | SYN102 top level only |
| `[#else]` / `[#endif]` with no open block | SYN103 |
| two `[#else]` in one block | SYN104 |
| `[#define] __BSHARP`, `[#define] __DARWIN` | SYN105 built-in name |
| `[#define] X 1` | SYN106 name only |
| missing `[#endif]` | SYN093 (message now says "conditional block") |
| `-D`, `-D 9x`, `-D __DARWIN` | CLI error, exit 1 |

## Compatibility impact

- Changed: stray `[#endif]` is SYN103 (was SYN034); `[#define] X 1` is
  SYN106 (was SYN034); SYN093 message names "conditional block".
- Preserved: all `[#ifver]` behavior.
- VS Code snippet `[#define] name value` replaced by `[#define] NAME`.

## Acceptance tests

- `Tests/unit/parser/test_conditional_compilation.py`
- `Tests/unit/parser/test_statements.py` (preprocessor section)
- `Tests/regression/test_fixed_defects.py::test_r035_ifdef_crashed_the_parser`

## Implementation boundaries

`B_Sharp/tokens.py`, `ASTNodes/parser.py`, `CodeExecution/caller_macros.py`,
`frontend.py`, `Errors/error_catalog.py`, `bsharp.py`, grammar, VS Code
snippets/grammar.

## Approval record

Decision: Approved
Approved scope: as above.
