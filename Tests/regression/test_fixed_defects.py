"""
Permanent reproductions of defects that were found and fixed.

Each case states the original failure. They must keep passing; never
delete one because a unit test covers the same ground.

R0xx ids come from the 2026-12-17 review:
  crashes (host exceptions)   R002-R006
  hangs / resource use        R007-R008
  wrong behaviour             R010-R016
  misleading diagnostics      R020-R026
"""

import pytest

from utilities.checks import expect_error, expect_stdout, expect_value
from utilities.harness import REPO_ROOT, run, run_cli

feature = pytest.mark.feature


def no_host_exception(src):
    outcome = run(src)
    assert outcome.internal_error is None, outcome.describe()
    return outcome


# ------------------------------------------------------------ crashes


@feature("RUN.limits")
def test_r002_long_flat_expression_crashed_with_recursion_error():
    # was: RecursionError traceback for ~2,700+ terms
    expect_value("1" + "+1" * 5000, "5001")


@feature("RUN.limits")
def test_r002_long_postfix_chain_is_a_diagnostic():
    outcome = no_host_exception("fn f() { return f }\nf" + "()" * 5000)
    assert outcome.error_code == "RUN151"


@feature("RUN.structs", "RUN.limits")
def test_r003_self_constructing_struct_default_crashed():
    # was: RecursionError; struct construction skipped the call-depth guard
    expect_error("struct P { var x = P() }\nP()", "RUN007")


@feature("RUN.structs")
@pytest.mark.parametrize(
    "tail", ["cast(p, String)", "__to_String(p)", "__writeln(p)", "p"])
def test_r004_cyclic_struct_rendering_crashed(tail):
    # was: RecursionError (cast, final value) or RUN130 (builtins)
    outcome = no_host_exception(f"struct P {{ var x = 0 }}\nvar p = P()\np.x = p\n{tail}")
    assert outcome.ok
    assert "P { x: P { ... } }" in (outcome.stdout + (outcome.value_repr or ""))


@feature("RUN.limits")
@pytest.mark.parametrize(
    "src",
    [
        "var x = (1,)\nvar i = 0\nwhile i < 5000 { x = (x,)\ni++ }\ncast(x, String)",
        "struct N { var n = none }\nvar h = N()\nvar i = 0\n"
        "while i < 5000 { var t = N()\nt.n = h\nh = t\ni++ }\ncast(h, String)",
    ],
)
def test_r005_deep_values_overflowed_the_stack(src):
    assert no_host_exception(src).error_code == "RUN151"


@feature("CLI.errors", "RUN.limits")
def test_r005_deep_final_value_through_cli(tmp_path):
    path = tmp_path / "deep.bsharp"
    path.write_text("var x = (1,)\nvar i = 0\nwhile i < 5000 { x = (x,)\ni++ }\nx")
    result = run_cli([path])
    assert result.returncode == 1 and "RUN151" in result.stderr
    assert "Traceback" not in result.stderr


@feature("TYP.tuples")
def test_r006_huge_tuple_slot_count_overflow_error():
    # was: OverflowError: cannot fit 'int' into an index-sized integer
    expect_error("var x : Tuple(99999999999999999999 : Long) = ()", "ASN006")


# ------------------------------------------------------------ hangs


@feature("TYP.tuples")
@pytest.mark.bsharp_timeout(10)
def test_r007_large_tuple_slot_count_allocated_gigabytes():
    # was: 16 s and >2 GB before reporting the mismatch
    expect_error("var x : Tuple(300000000 : Long) = ()", "ASN006")


@feature("BI.read")
def test_r008_readln_swallowed_ctrl_c():
    # was: KeyboardInterrupt returned "" so `while true { __readln() }`
    # could not be interrupted. Verified end-to-end in unit/cli
    # (test_sigint_exits_130); here: the builtin no longer catches it.
    import inspect

    from B_Sharp import builtins

    for fn in (builtins._read, builtins._readln):
        assert "KeyboardInterrupt" not in inspect.getsource(fn)


# ------------------------------------------------------------ wrong behaviour


@feature("RUN.imports")
def test_r010_importing_a_module_twice_failed(tmp_path):
    (tmp_path / "m.bsharp").write_text("var a = 1\n")
    outcome = run('using "m.bsharp"\nusing "m.bsharp"\na', file_name=str(tmp_path / "main.bsharp"))
    assert outcome.ok and outcome.value_repr == "1"


@feature("RUN.imports")
def test_r010_diamond_imports_failed(tmp_path):
    (tmp_path / "base.bsharp").write_text("var a = 1\n")
    (tmp_path / "l.bsharp").write_text('using "base.bsharp"\nvar l = 1\n')
    (tmp_path / "r.bsharp").write_text('using "base.bsharp"\nvar r = 1\n')
    outcome = run('using "l.bsharp"\nusing "r.bsharp"\nl + r',
                  file_name=str(tmp_path / "main.bsharp"))
    assert outcome.ok and outcome.value_repr == "2"


@feature("PAR.ifver")
def test_r011_nested_ifver_in_skipped_block():
    import platform

    # the outer block names an OS other than the host, so it is skipped
    skipped = "__NT_KERNEL" if platform.system() != "Windows" else "__DARWIN"
    outcome = no_host_exception(
        f"[#ifver] {skipped}\n[#ifver] __GNU_LINUX\n1\n[#endif]\n2\n[#endif]\n3")
    assert outcome.ok and outcome.value_repr == "3" and outcome.stdout == ""


@feature("TYP.special", "BI.protocol")
@pytest.mark.parametrize(
    "src", ["fn f(g : Function) { return g(1) }\nf(__to_String)",
            "var h : Function = __to_String\nh(1)",
            "fn f() -> Function { return __to_String }\nf()(1)"])
def test_r012_function_annotation_rejected_builtins(src):
    expect_value(src, '"1"')


@feature("STD.stdio", "STD.math", "STD.f90")
def test_r013_stdlib_modules_did_not_load_or_misprinted():
    std = REPO_ROOT / "StdLib"
    assert run(f'using "{std}/StdMath/math.bsharp"\nM_PIl').ok
    assert run(f'using "{std}/StdFortran/f90.bsharp"\n1').ok
    # was: print([1, 2, 3]) wrote "123\n3"
    expect_stdout(f'using "{std}/StdIO/stdi.bsharp"\nprint([1, 2, 3])', "123\n")


@feature("SDK.templates")
def test_r014_sdk_templates_were_invalid_bsharp():
    import re

    text = (REPO_ROOT / "SDK/Utils/scan.d").read_text()
    for tpl in re.findall(r'q"BSHARP\n(.*?)\nBSHARP"', text, flags=re.S):
        assert run(tpl).ok, tpl


@feature("CLI.options")
def test_r015_run_subcommand_was_treated_as_a_file(tmp_path):
    path = tmp_path / "p.bsharp"
    path.write_text("1")
    assert run_cli(["run", path]).stdout == "1\n"


@feature("TYP.f32")
@pytest.mark.parametrize("src, value", [("5f", "5.0"), ("var x : Float\nx", "0.0")])
def test_r016_float_printed_like_an_integer(src, value):
    expect_value(src, value)


# ------------------------------------------------------------ diagnostics


@feature("RUN.functions")
def test_r020_not_a_function_leaked_ast_text():
    outcome = run("__writeln(1)(2)")
    assert outcome.error_code == "RUN152"
    assert "INT" not in outcome.error.details and "[" not in outcome.error.details


@feature("RUN.power")
def test_r021_complex_power_said_too_large():
    expect_error("(-1) ^ 0.5", "MTH002")


@feature("RUN.props")
def test_r022_property_assignment_said_not_indexable():
    expect_error("var x = [1]\nx.length = 5", "RUN153")


@feature("LEX.macros")
@pytest.mark.parametrize(
    "src, code", [("!pragma", "SYN094"), ("!panic", "SYN095"), ("[#", "SYN096"),
                  ("[#bogus]", "SYN097")])
def test_r023_macro_errors_said_caller_macro_after_exclamation(src, code):
    expect_error(src, code)


@feature("RUN.float_arith", "TYP.cast")
@pytest.mark.parametrize("src", ["1e999", "cast(1e300, Float)"])
def test_r024_float_overflow_silently_became_inf(src):
    expect_error(src, "MTH001")


@feature("BI.format")
def test_r025_auto_numbered_placeholders_were_ignored():
    expect_value('__format("{}-{}", 1, 2)', '"1-2"')


@feature("RUN.limits")
def test_r026_deep_recursion_depth_not_reduced_by_guard():
    # the nesting guard must not lower the reachable recursion depth
    expect_value("fn f(n) { if n == 0 then return 0\nreturn f(n - 1) }\nf(499)", "0")
