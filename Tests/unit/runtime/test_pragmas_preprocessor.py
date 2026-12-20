"""!pragma precision, caller-macro errors, [#ifver] execution, unary operators."""

import platform

import pytest

from utilities.checks import expect_error, expect_stdout, expect_value

feature = pytest.mark.feature


@feature("RUN.precision")
@pytest.mark.parametrize(
    "src, out",
    [
        ("!pragma precision 2\n__writeln(1.0 / 3.0)", "0.33\n"),
        ("!pragma precision 0\n__writeln(2.6)", "3\n"),
        ("!pragma precision 4\n__writeln(3)", "3.0000\n"),
        ("!pragma precision 12\n__writeln(0.1 + 0.2)", "0.300000000000\n"),
        ("!pragma precision 2\n__writeln(\"a\" + 0.3)", "a0.30\n"),
        ("!pragma precision 2\n__writeln([1.5, (2.25, \"a\")])", '[1.50, (2.25, "a")]\n'),
        ("!pragma precision 2\n!pragma precision default\n__writeln(0.1234)", "0.1234\n"),
        ("!pragma precision 2\n__writeln(nan, inf)", "naninf\n"),
    ],
)
def test_precision_rendering(src, out):
    expect_stdout(src, out)


@feature("RUN.precision")
@pytest.mark.parametrize(
    "src, value",
    [
        ("!pragma precision 2\n0.1 + 0.2 == 0.3", "true"),
        ("0.1 + 0.2 == 0.3", "false"),
        ("!pragma precision 2\nvar x = 1.0 / 3.0\nx * 3", "0.99"),
        ("!pragma precision 2\n1.0 / 3.0 * 3.0", "1.0"),   # chain completes at full precision
        ("!pragma precision 2\nif (0.1 + 0.2 - 0.3) then 1 else 2", "2"),
        ("!pragma precision 3\nvar x : Float = 1.0\nx / 3.0", "0.333"),
    ],
)
def test_precision_values(src, value):
    expect_value(src, value)


@feature("RUN.precision", "SEM.enforce")
@pytest.mark.parametrize(
    "src, code",
    [
        ("!pragma precision", "SYN078"),
        ("!pragma precision 13", "SYN078"),
        ("!pragma precision -1", "SYN078"),
        ("!pragma precision banana", "SYN078"),
        ("!pragma frobnicate", "SYN080"),
        ("!pragma optimize", "SYN080"),
        ("!pragma", "SYN094"),
        ("!panic", "SYN095"),
        ("!panic foo", "SYN095"),
        ("!allow", "SYN095"),
        ("!remember", "SYN095"),
        ("!enforce", "SYN074"),
        ("__writeln(1)\n!pragma enforce", "SYN069"),
    ],
)
def test_caller_macro_errors(src, code):
    expect_error(src, code, phase="frontend")


@feature("PAR.ifver")
def test_ifver_selects_the_host_os():
    host = {"Linux": "__GNU_LINUX", "Windows": "__NT_KERNEL", "Darwin": "__DARWIN"}.get(
        platform.system())
    if host is None:
        pytest.skip(f"unrecognised host OS {platform.system()!r}")
    others = [m for m in ("__GNU_LINUX", "__NT_KERNEL", "__DARWIN") if m != host]
    src = (f"[#ifver] {host}\n__writeln(\"host\")\n[#endif]\n"
           f"[#ifver] {others[0]}\n__writeln(\"other\")\n[#endif]\n"
           f"[#ifver] {others[1]}\n__writeln(\"other\")\n[#endif]")
    expect_stdout(src, "host\n")


@feature("PAR.ifver")
def test_skipped_block_is_not_parsed_or_run():
    # blocks are skipped at parse time: tokens must lex, but need not parse
    other = "__NT_KERNEL" if platform.system() != "Windows" else "__GNU_LINUX"
    expect_value(f"[#ifver] {other}\n) var ( 1 / 0 }}\n[#endif]\n5", "5")


@feature("PAR.ifver", "LEX.errors")
def test_skipped_block_must_still_lex():
    other = "__NT_KERNEL" if platform.system() != "Windows" else "__GNU_LINUX"
    expect_error(f"[#ifver] {other}\n@@@\n[#endif]\n5", "LEX001")


@feature("PAR.ifver")
def test_nested_ifver_inside_skipped_block():
    other = "__NT_KERNEL" if platform.system() != "Windows" else "__GNU_LINUX"
    host = "__GNU_LINUX" if platform.system() == "Linux" else other
    src = f"[#ifver] {other}\n[#ifver] {host}\n__writeln(1)\n[#endif]\n__writeln(2)\n[#endif]\n3"
    expect_stdout(src, "")


# ------------------------------------------------------------ unary operators


@feature("PAR.unary")
@pytest.mark.parametrize(
    "src, value",
    [("-5", "-5"), ("+5", "5"), ("-(2 + 3)", "-5"), ("- - 5", "5"), ("-1.5", "-1.5"),
     ("not true", "false"), ("-inf", "-inf"), ("var x : Integer = 5\n(-x).type", '"Integer"')],
)
def test_unary_operators(src, value):
    expect_value(src, value)


@feature("PAR.unary")
@pytest.mark.parametrize("src", ['-"a"', "-true", "-none", "-nan", "-__writeln"])
def test_unary_minus_rejects_non_numbers(src):
    expect_error(src, "RUN003")


@feature("PAR.unary")
@pytest.mark.parametrize("src", ['+"a"', "+true", "+none", "+nan", "+__writeln"])
def test_unary_plus_rejects_non_numbers(src):
    expect_error(src, "RUN003")
