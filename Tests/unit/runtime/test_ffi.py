"""`extern "C"`: calling C functions from B# (the foreign function interface).

The tests call the system C and math libraries, which exist on every
supported platform; they are skipped where ctypes cannot find them.
None of them passes a value that would crash C (a NULL to strlen, say):
a wrong foreign call ends the process, which no test can observe.
"""

import ctypes.util
import shutil
import subprocess

import pytest

from utilities.checks import expect_error, expect_stdout
from utilities.harness import parse, run

feature = pytest.mark.feature

needs_libc = pytest.mark.skipif(
    ctypes.util.find_library("c") is None or ctypes.util.find_library("m") is None,
    reason="the system C/math libraries are not available",
)

LIBC = """!pragma ffi
extern "C" from "libm" {
    fn cos(x : c_double) -> c_double
}
extern "C" from "libc" {
    fn abs(n : c_int) -> c_int
    fn toupper(c : c_uint8) -> c_int
    fn strlen(s : c_string) -> c_size
    fn getenv(name : c_string) -> c_string
    fn malloc(size : c_size) -> Pointer
    fn calloc(n : c_size, size : c_size) -> Pointer
    fn free(p : Pointer)
    callback Compare(a : Pointer, b : Pointer) -> c_int
    fn qsort(base : Pointer, n : c_size, size : c_size, cmp : Compare)
}
"""


def _parse_error(src):
    result = parse(src)
    return result.error.error_code if result.error else None


# ------------------------------------------------------------ parser


@feature("RUN.ffi", "PAR.errors")
@pytest.mark.parametrize(
    "src, code",
    [
        ('fn f() { extern "C" from "libm" { } }', "SYN112"),        # not file level
        ('container C { extern "C" from "libm" { } }', "SYN112"),
        ('struct S { extern "C" from "libm" { } }', "SYN112"),
        ('if true { extern "C" from "libm" { } }', "SYN112"),
        ('extern "C++" from "libm" { }', "SYN113"),                # only "C"
        ("extern C from \"libm\" { }", "SYN113"),
        ('extern "C" "libm" { }', "SYN114"),                        # no `from`
        ('extern "C" from libm { }', "SYN114"),
        ('extern "C" from "m" { fn a()\n fn a() }', "SYN115"),      # declared twice
        ('extern "C" from "m" { fn a(x : c_int, x : c_int) }', "SYN115"),
        ('extern "C" from "m" { callback C()\n callback C() }', "SYN115"),
        ('extern "C" from "m" { var x = 1 }', "SYN116"),            # not a declaration
        ('extern "C" from "m" { fn a() { } }', "SYN116"),           # has a body
        ('extern "C" from "m" { fn a(x : c_int }', "SYN116"),
        ('extern "C" from "m" { fn a(x) }', "SYN117"),              # untyped parameter
        ('extern "C" from "m" { fn a(x : Integer) }', "SYN117"),    # a B# type
        ('extern "C" from "m" { fn a(x : c_void) }', "SYN117"),     # void parameter
        ('extern "C" from "m" { fn a() -> Float }', "SYN117"),
        ('extern "C" from "m" { fn a(f : Cmp)\n callback Cmp() }', "SYN117"),  # used before declared
        ('extern "C" from "m" { callback C() -> c_string }', "SYN117"),
        ('extern "C" from "m" { fn a()', "SYN036"),                 # unclosed
        ('extern "C" from "m" fn a()', "SYN035"),
    ],
)
def test_extern_syntax_errors(src, code):
    assert _parse_error(src) == code


@feature("RUN.ffi")
def test_extern_parses_declarations():
    block = parse(
        'extern "C" from "libc" {\n'
        "    callback Cmp(a : Pointer, b : Pointer) -> c_int\n"
        "    fn qsort(base : Pointer, n : c_size, s : c_size, f : Cmp)\n"
        "    fn abort()\n"
        "}"
    ).ast_root.statement_nodes[0]
    assert block.library == "libc"
    assert [f.name_tok.value for f in block.functions] == ["qsort", "abort"]
    assert [t for _, t in block.functions[0].params] == ["Pointer", "c_size", "c_size", "Cmp"]
    assert block.functions[1].return_type == "c_void"
    assert block.callbacks[0].return_type == "c_int"


@feature("RUN.ffi")
def test_extern_signature_may_continue_after_a_comma():
    block = parse(
        'extern "C" from "m" {\n fn f(a : c_int,\n      b : c_int) -> c_int\n}'
    ).ast_root.statement_nodes[0]
    assert [n.value for n, _ in block.functions[0].params] == ["a", "b"]


@feature("RUN.ffi")
def test_from_callback_and_c_types_are_not_keywords():
    expect_stdout(
        "var from = 1\nvar callback = 2\nvar c_int = 3\n__writeln(from + callback + c_int)",
        "6\n",
    )


@feature("RUN.ffi")
def test_extern_requires_the_ffi_pragma():
    expect_error('extern "C" from "libc" { fn abs(n : c_int) -> c_int }', "RUN164")


@feature("RUN.ffi")
def test_ffi_pragma_takes_no_argument():
    expect_error("!pragma ffi on\n__writeln(1)", "SYN079")


@feature("RUN.ffi")
def test_ffi_pragma_keeps_other_pragmas():
    expect_stdout(
        "!pragma precision 2\n!pragma ffi\n!pragma enforce\n"
        'extern "C" from "libm" { fn sqrt(x : c_double) -> c_double }\n'
        "var r : Float = sqrt(2.0)\n__writeln(r)",
        "1.41\n",
    )


# ------------------------------------------------------------ calls


@needs_libc
@feature("RUN.ffi")
@pytest.mark.parametrize(
    "expr, out",
    [
        ("cos(0.0)", "1.0"),
        ("abs(-5)", "5"),
        ("toupper(97)", "65"),
        ('strlen("hello")', "5"),
        ('strlen("")', "0"),
        ('strlen("é")', "2"),                   # UTF-8 bytes
        ('getenv("BSHARP_NO_SUCH_VARIABLE")', "none"),  # NULL -> none
        ("abs", "<foreign function abs>"),
        ("abs.type", "Function"),
    ],
)
def test_foreign_calls(expr, out):
    expect_stdout(LIBC + f"__writeln({expr})", out + "\n")


@needs_libc
@feature("RUN.ffi")
def test_returned_string_is_a_bsharp_string():
    expect_stdout(LIBC + 'var home = getenv("PATH")\n__writeln(__is_String(home))', "true\n")


@needs_libc
@feature("RUN.ffi")
def test_pointers():
    expect_stdout(
        LIBC
        + "var p = malloc(16)\n"
        "var q = p\n"
        "__writeln(p.type, \" \", __is_Empty(p), \" \", p == q, \" \", p != q)\n"
        "__writeln(free(p))\n"
        "__writeln(free(none))\n",               # free(NULL) is a no-op in C
        "Pointer false true false\nnone\nnone\n",
    )


@needs_libc
@feature("RUN.ffi")
def test_pointer_compared_with_another_type_is_cmp004():
    expect_error(LIBC + "var p = malloc(1)\np == 1", "CMP004")


@needs_libc
@feature("RUN.ffi")
@pytest.mark.parametrize(
    "call, code",
    [
        ("abs(1.5)", "RUN159"),                 # Float to c_int
        ('abs("1")', "RUN159"),
        ("cos(1)", "RUN159"),                   # Integer to c_double: kinds are strict
        ("free(5)", "RUN159"),                  # Integer to Pointer
        ("strlen(5)", "RUN159"),
        ('strlen("a" + cast(cast(0, Char), String) + "b")', "RUN159"),  # embedded NUL
        ("qsort(malloc(8), 1, 8, 5)", "RUN159"),  # not a Function for a callback
        ("abs(3000000000)", "RUN160"),          # out of c_int range
        ("toupper(256)", "RUN160"),             # out of c_uint8 range
        ("toupper(-1)", "RUN160"),
        ("malloc(-1)", "RUN160"),               # c_size is unsigned
        ("abs()", "RUN162"),                    # arity
        ("abs(1, 2)", "RUN162"),
        ("abs(n = 1)", "RUN142"),               # positional only, like builtins
        ("abs = 5", "MOD002"),                  # bound as a constant
        ("var abs = 5", "ASN001"),
    ],
)
def test_foreign_call_errors(call, code):
    expect_error(LIBC + call, code)


@needs_libc
@feature("RUN.ffi")
@pytest.mark.parametrize(
    "src, code",
    [
        ('extern "C" from "libbsharp_no_such_library" { fn f() }', "RUN161"),
        ('extern "C" from "./bsharp_no_such_library.so" { fn f() }', "RUN161"),
        ('extern "C" from "bsharp_no_such_library.so.1" { fn f() }', "RUN161"),
        ('extern "C" from "libc" { fn bsharp_no_such_symbol() }', "RUN163"),
    ],
)
def test_loading_errors(src, code):
    expect_error("!pragma ffi\n" + src, code)


@needs_libc
@feature("RUN.ffi")
def test_missing_symbol_binds_nothing():
    # Every symbol is resolved before any is bound.
    expect_error(
        '!pragma ffi\nextern "C" from "libc" {\n fn abs(n : c_int) -> c_int\n'
        " fn bsharp_no_such_symbol()\n}\n"
        "abs(1)",
        "RUN163",
    )


# ------------------------------------------------------------ callbacks


@needs_libc
@feature("RUN.ffi")
def test_callback_runs_bsharp_code():
    expect_stdout(
        LIBC
        + "var calls = [0]\n"
        "fn same(a, b) {\n calls[0] = calls[0] + 1\n return 0\n}\n"
        "var base = calloc(4, 8)\n"
        "qsort(base, 4, 8, same)\n"
        "free(base)\n"
        "__writeln(calls[0] > 0)",
        "true\n",
    )


@needs_libc
@feature("RUN.ffi")
def test_error_inside_callback_is_reported_after_the_call():
    expect_error(
        LIBC + "fn bad(a, b) { return 1 / 0 }\nqsort(calloc(4, 8), 4, 8, bad)",
        "RUN100",
    )


@needs_libc
@feature("RUN.ffi")
def test_callback_returning_wrong_type_is_reported():
    expect_error(
        LIBC + 'fn bad(a, b) { return "x" }\nqsort(calloc(4, 8), 4, 8, bad)',
        "RUN159",
    )


@needs_libc
@feature("RUN.ffi")
def test_program_continues_after_callback_error_is_caught():
    expect_stdout(
        LIBC
        + "fn bad(a, b) { return 1 / 0 }\n"
        "try { qsort(calloc(4, 8), 4, 8, bad) } catch (Error e) { __writeln(\"caught\") }\n"
        "fn ok(a, b) { return 0 }\n"
        "qsort(calloc(4, 8), 4, 8, ok)\n"
        "__writeln(\"done\")",
        "caught\ndone\n",
    )


# ------------------------------------------------------------ modules


@needs_libc
@feature("RUN.ffi", "RUN.imports")
def test_module_exports_its_foreign_functions(tmp_path):
    lib = tmp_path / "cmath.bsharp"
    lib.write_text('!pragma ffi\nextern "C" from "libm" { fn fabs(x : c_double) -> c_double }\n')
    expect_stdout(f'using "{lib}"\n__writeln(fabs(-2.5))', "2.5\n")


@needs_libc
@feature("RUN.ffi")
def test_library_file_name_uses_the_system_search():
    name = ctypes.util.find_library("m")   # e.g. "libm.so.6"
    expect_stdout(
        f'!pragma ffi\nextern "C" from "{name}" {{ fn fabs(x : c_double) -> c_double }}\n'
        "__writeln(fabs(-1.5))",
        "1.5\n",
    )


@pytest.mark.skipif(shutil.which("cc") is None, reason="needs a C compiler")
@feature("RUN.ffi")
def test_relative_library_path_is_resolved_from_the_bsharp_file(tmp_path):
    (tmp_path / "add.c").write_text("int add3(int a, int b, int c) { return a + b + c; }\n")
    subprocess.run(
        ["cc", "-shared", "-fPIC", "-o", str(tmp_path / "libadd.so"), str(tmp_path / "add.c")],
        check=True,
    )
    main = tmp_path / "main.bsharp"
    source = (
        '!pragma ffi\nextern "C" from "./libadd.so" { fn add3(a : c_int, b : c_int, c : c_int) -> c_int }\n'
        "__writeln(add3(1, 2, 3))"
    )
    main.write_text(source)
    outcome = run(source, file_name=str(main))
    assert outcome.error is None and outcome.internal_error is None, outcome
    assert outcome.stdout == "6\n"
