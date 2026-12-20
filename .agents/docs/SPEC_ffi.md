# Feature Specification: `extern "C"` (foreign function interface)

Status: Implemented (interpreter backend, ctypes)
Owner approval: 2026-12-20, in conversation. The owner asked for a direct
C/C++ port "so I can get rid of Python", requested a step-by-step guide,
added the `extern` keyword, `ExternFunctionNode`, `ExternNodeBlock` and
`CodeExecution/__ffi.py` (C type table) themselves, then: "Implement 4
and beyond yourself now".
Scope: the C ABI only (C++ libraries are reached through `extern "C"`
wrappers). Not part of this change: structs passed by value, arrays and
buffers beyond raw `Pointer`, variadic C functions (`printf`), reading or
writing memory through a Pointer.

## Old vs. new behaviour

| | Before | After |
|---|---|---|
| `extern` | an identifier | a keyword; `extern "C" from "lib" { ... }` at file level |
| `!pragma ffi` | SYN080 (unknown directive) | enables extern blocks in this file |
| `from`, `callback`, `c_int`, ... | identifiers | still identifiers (matched by spelling inside `extern` only) |
| `Pointer` values | did not exist | opaque C addresses, compared with `==`/`!=` |

## Syntax

```
!pragma ffi
extern "C" from "libc" {
    fn strlen(s : c_string) -> c_size
    fn malloc(size : c_size) -> Pointer
    fn free(p : Pointer)                       // no `->`: returns c_void
    callback Compare(a : Pointer, b : Pointer) -> c_int
    fn qsort(base : Pointer, n : c_size, size : c_size, cmp : Compare)
}
```

- Only at file level (SYN112), only `"C"` (SYN113), `from "library"` is
  required (SYN114).
- The block holds only `fn`/`function` declarations without bodies and
  `callback` types (SYN116). A name or parameter declared twice is SYN115.
- Every parameter has a C type; `c_void` is valid only as a return type;
  callbacks cannot return `c_string`; a callback type can be used only
  after its declaration (SYN117 for all of these).
- The block needs `!pragma ffi` at the top of the file (RUN164), because a
  wrong declaration can crash the interpreter.

## Types

| C type | B# value | Notes |
|---|---|---|
| `c_int8` .. `c_int64`, `c_int`, `c_long` | Integer | range-checked (RUN160); `c_long` is the platform's size |
| `c_uint8` .. `c_uint64`, `c_uint`, `c_ulong`, `c_size` | Integer | range-checked; a result above Integer's maximum is RUN160 |
| `c_float`, `c_double` | Float | an Integer argument is RUN159 (kinds are strict) |
| `c_bool` | Bool | |
| `c_string` | String or `none` | UTF-8; `none` is NULL; an embedded NUL is RUN159; returned strings are copied, a NULL result is `none` |
| `Pointer` | Pointer or `none` | `none` is NULL; a NULL result is `none` |
| callback type | Function | the B# function is called by C |
| `c_void` | `none` | return type only |

Test a possibly-NULL result with `__is_Empty(p)`: comparing a Pointer with
`none` is CMP004, like every comparison across type families.

## Runtime

- When the block runs, the library is loaded (`"libm"` and `"m"` use the
  system search; a name with a path or a library extension is a file, and a
  relative one is resolved from the B# file's folder). Not found: RUN161.
- Every function is looked up before any is bound (RUN163 names the
  missing one), then each is bound as a constant: reassigning is MOD002,
  redeclaring ASN001.
- Calls are positional only (RUN142, like builtins); wrong argument count is
  RUN162; a wrong B# type is RUN159.
- A module's foreign functions are exported by `using` like its own
  functions.
- `.type` of a foreign function is `Function`; it prints as
  `<foreign function name>`.

## Callbacks

- The ctypes wrapper is kept alive by the ForeignFunction for as long as
  the program runs (a freed wrapper would crash C).
- A callback called from another thread is refused (RUN165) and returns 0.
- An error inside a callback cannot travel through C: the callback returns
  0 (or nothing), later callbacks in the same C call don't run, and the
  error is reported when the foreign call returns, so `try`/`catch` around
  the call catches it.

## Known hazards (by design)

A declaration that does not match the real C function, or an argument C
does not accept (`strlen(none)`), crashes the process with a segmentation
fault. No B# error can be raised for it.

## Tests

`Tests/unit/runtime/test_ffi.py` (feature `RUN.ffi`): every SYN code,
calls into libc/libm, every RUN code, Pointer values, callbacks (including
errors inside them), module export, and a relative library path (needs a C
compiler; skipped otherwise).
