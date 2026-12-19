"""
Conditional compilation: `[#define] NAME`, `[#ifdef]`, `[#ifndef]`,
`[#else]`, and `-D NAME` on the command line.

Spec: .agents/docs/SPEC_conditional_compilation.md. Directives are resolved
while parsing: the losing branch is skipped and never becomes code. A name
is defined by the file's own `[#define]` (from that line on), by `-D`, or
built in (`__BSHARP`, the host OS name). Names are not variables.
"""

import platform

import pytest

from B_Sharp.CodeExecution.caller_macros import set_command_line_defines
from utilities.checks import expect_error, expect_stdout
from utilities.harness import REPO_ROOT, run_cli

feature = pytest.mark.feature

HOST_OS = {"Linux": "__GNU_LINUX", "Windows": "__NT_KERNEL", "Darwin": "__DARWIN"}.get(
    platform.system()
)
OTHER_OS = next(n for n in ("__GNU_LINUX", "__NT_KERNEL", "__DARWIN") if n != HOST_OS)


@pytest.fixture
def cli_defines():
    """Sets command-line defines for in-process runs, then clears them."""
    def define(*names):
        set_command_line_defines(names)
    yield define
    set_command_line_defines(())


# ------------------------------------------------------------ define / ifdef


@feature("PAR.ifdef")
@pytest.mark.parametrize(
    "src, out",
    [
        ("[#ifdef] X\n1\n[#endif]\n__writeln(2)", "2\n"),
        ("[#define] X\n[#ifdef] X\n__writeln(1)\n[#endif]", "1\n"),
        ("[#ifndef] X\n__writeln(1)\n[#endif]", "1\n"),
        ("[#define] X\n[#ifndef] X\n__writeln(1)\n[#endif]\n__writeln(2)", "2\n"),
        ("[#ifdef] X\n__writeln(1)\n[#else]\n__writeln(2)\n[#endif]", "2\n"),
        ("[#define] X\n[#ifdef] X\n__writeln(1)\n[#else]\n__writeln(2)\n[#endif]", "1\n"),
        ("[#ifndef] X\n__writeln(1)\n[#else]\n__writeln(2)\n[#endif]", "1\n"),
    ],
)
def test_ifdef_ifndef_else_choose_a_branch(src, out):
    expect_stdout(src, out)


@feature("PAR.ifdef")
def test_define_applies_only_from_its_line_on():
    src = (
        "[#ifdef] DEBUG\n__writeln(\"A\")\n[#endif]\n"
        "[#define] DEBUG\n"
        "[#ifdef] DEBUG\n__writeln(\"B\")\n[#endif]"
    )
    expect_stdout(src, "B\n")


@feature("PAR.ifdef")
@pytest.mark.parametrize(
    "src",
    [
        "var DEBUG = true\n[#ifdef] DEBUG\n__writeln(1)\n[#endif]",
        "const DEBUG = 1\n[#ifdef] DEBUG\n__writeln(1)\n[#endif]",
    ],
)
def test_variables_are_not_defined_names(src):
    expect_stdout(src, "")


@feature("PAR.ifdef")
def test_a_defined_name_is_not_a_variable():
    expect_error("[#define] DEBUG\n__writeln(DEBUG)", "ASN003")


@feature("PAR.ifdef")
def test_skipped_branch_is_never_parsed():
    expect_stdout("[#ifdef] X\nthis is ][ not code\n[#else]\n__writeln(1)\n[#endif]", "1\n")


@feature("PAR.ifdef")
def test_define_inside_a_skipped_branch_does_not_count():
    src = "[#ifdef] X\n[#define] Y\n[#endif]\n[#ifdef] Y\n__writeln(1)\n[#endif]"
    expect_stdout(src, "")


@feature("PAR.ifdef", "PAR.ifver")
def test_define_inside_a_kept_conditional_counts():
    # conditional blocks are transparent: still the top level of the file
    src = (
        f"[#ifver] {HOST_OS}\n[#define] HAS_HOST\n[#endif]\n"
        "[#ifdef] HAS_HOST\n__writeln(1)\n[#endif]"
    )
    expect_stdout(src, "1\n")


@feature("PAR.ifdef")
def test_repeated_define_is_harmless():
    expect_stdout("[#define] X\n[#define] X\n[#ifdef] X\n__writeln(1)\n[#endif]", "1\n")


@feature("PAR.ifdef")
def test_nested_blocks_and_else_inside_a_skipped_branch():
    src = (
        "[#define] D\n"
        "[#ifdef] OUTER\n[#ifdef] D\n1\n[#else]\n2\n[#endif]\n"
        "[#else]\n__writeln(\"ok\")\n[#endif]"
    )
    expect_stdout(src, "ok\n")


@feature("PAR.ifdef")
def test_conditional_inside_a_function_body():
    src = (
        "[#define] D\n"
        "fn f() {\n[#ifdef] D\nreturn 1\n[#else]\nreturn 2\n[#endif]\n}\n__writeln(f())"
    )
    expect_stdout(src, "1\n")


# ------------------------------------------------------------ built-in names


@feature("PAR.ifdef", "PAR.ifver")
@pytest.mark.parametrize(
    "src, out",
    [
        ("[#ifdef] __BSHARP\n__writeln(1)\n[#endif]", "1\n"),
        (f"[#ifdef] {HOST_OS}\n__writeln(1)\n[#endif]", "1\n"),
        (f"[#ifdef] {OTHER_OS}\n__writeln(1)\n[#else]\n__writeln(2)\n[#endif]", "2\n"),
        # [#ifver] takes [#else] too
        (f"[#ifver] {OTHER_OS}\n__writeln(1)\n[#else]\n__writeln(2)\n[#endif]", "2\n"),
    ],
)
def test_builtin_names(src, out):
    expect_stdout(src, out)


# ------------------------------------------------------------ errors


@feature("PAR.ifdef")
@pytest.mark.parametrize(
    "src, code",
    [
        ("[#ifdef]", "SYN101"),
        ("[#ifdef] 5\n[#endif]", "SYN101"),
        ("[#define]", "SYN101"),
        ("[#define] 3", "SYN101"),
        ("fn f() {\n[#define] X\n}", "SYN102"),
        ("if true { [#define] X }", "SYN102"),
        ("container C {\n[#define] X\n}", "SYN102"),
        ("try {\n[#define] X\n} catch e { }", "SYN102"),
        ("[#else]", "SYN103"),
        ("1\n[#endif]", "SYN103"),
        ("[#ifdef] X\n[#else]\n[#else]\n[#endif]", "SYN104"),
        ("[#define] X\n[#ifdef] X\n1\n[#else]\n2\n[#else]\n3\n[#endif]", "SYN104"),
        ("[#define] __BSHARP", "SYN105"),
        (f"[#define] {OTHER_OS}", "SYN105"),
        ("[#define] X 1", "SYN106"),
        ("[#ifdef] X\n1", "SYN093"),
        ("[#ifdef] X\n1\n[#else]\n2", "SYN093"),
        ("[#define] X\n[#ifdef] X\n1\n[#else]\n2", "SYN093"),
    ],
)
def test_directive_errors(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ -D NAME


@feature("PAR.ifdef")
def test_command_line_define_in_process(cli_defines):
    cli_defines("DEBUG")
    expect_stdout("[#ifdef] DEBUG\n__writeln(1)\n[#else]\n__writeln(2)\n[#endif]", "1\n")


@feature("PAR.ifdef", "RUN.imports")
def test_defines_do_not_cross_using_but_command_line_defines_do(tmp_path, cli_defines):
    lib = tmp_path / "lib.bsharp"
    lib.write_text(
        "[#define] LIBFLAG\n"
        "[#ifdef] DEBUG\nvar mode = \"debug\"\n[#else]\nvar mode = \"release\"\n[#endif]\n"
    )
    main = (
        f'using "{lib}"\n__writeln(mode)\n'
        "[#ifdef] LIBFLAG\n__writeln(\"leak\")\n[#else]\n__writeln(\"no leak\")\n[#endif]"
    )
    expect_stdout(main, "release\nno leak\n")
    cli_defines("DEBUG")
    expect_stdout(main, "debug\nno leak\n")


@feature("CLI.options")
@pytest.mark.parametrize(
    "flags, out",
    [([], "release\n"), (["-D", "DEBUG"], "debug\n"), (["-DDEBUG"], "debug\n"),
     (["--define", "DEBUG"], "debug\n")],
)
def test_cli_define_option(tmp_path, flags, out):
    prog = tmp_path / "p.bsharp"
    prog.write_text("[#ifdef] DEBUG\n__writeln(\"debug\")\n[#else]\n__writeln(\"release\")\n[#endif]\n")
    result = run_cli(["run", prog, *flags])
    assert result.returncode == 0, result.stderr
    assert result.stdout == out


@feature("CLI.options", "CLI.errors")
@pytest.mark.parametrize(
    "flags, message",
    [(["-D"], "needs a name"), (["-D", "9x"], "Invalid define name"),
     (["-D", "__DARWIN"], "built-in name")],
)
def test_cli_define_option_errors(tmp_path, flags, message):
    prog = tmp_path / "p.bsharp"
    prog.write_text("1\n")
    result = run_cli([prog, *flags])
    assert result.returncode == 1
    assert message in result.stderr


@feature("CLI.repl", "PAR.ifdef")
def test_repl_keeps_defines_across_lines():
    lines = '[#define] X\n[#ifdef] X; __writeln("kept"); [#endif]\n[#ifdef] Y; __writeln("no"); [#endif]\n'
    result = run_cli([], stdin=lines)
    assert "kept" in result.stdout and "no\n" not in result.stdout.replace("bsharp> ", "")


@feature("CLI.repl", "CLI.options")
def test_repl_with_command_line_define():
    result = run_cli(["-D", "X"], stdin='[#ifdef] X; __writeln("defined"); [#endif]\n')
    assert "defined" in result.stdout
