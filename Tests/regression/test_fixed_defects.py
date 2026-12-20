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
from utilities.harness import REPO_ROOT, parse, run, run_cli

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
    expect_error("var x : Tuple(99999999999999999999 : Integer) = ()", "ASN006")


# ------------------------------------------------------------ hangs


@feature("TYP.tuples")
@pytest.mark.bsharp_timeout(10)
def test_r007_large_tuple_slot_count_allocated_gigabytes():
    # was: 16 s and >2 GB before reporting the mismatch
    expect_error("var x : Tuple(300000000 : Integer) = ()", "ASN006")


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


@feature("STD.stdio", "STD.math")
def test_r013_stdlib_modules_did_not_load_or_misprinted():
    std = REPO_ROOT / "StdLib"
    assert run(f'using "{std}/StdMath/math.bsharp"\nM_PIl').ok
    # was: print([1, 2, 3]) wrote "123\n3" (print is variadic since 2026-12-19)
    expect_stdout(f'using "{std}/StdIO/stdi.bsharp"\nprint(1, 2, 3)', "123\n")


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


@feature("TYP.cast")
@pytest.mark.parametrize("src, value", [("cast(5, Float)", "5.0"), ("var x : Float\nx", "0.0")])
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
@pytest.mark.parametrize("src", ["1e999", 'cast("1e999", Float)'])
def test_r024_float_overflow_silently_became_inf(src):
    expect_error(src, "MTH001")


@feature("BI.format")
def test_r025_auto_numbered_placeholders_were_ignored():
    expect_value('__format("{}-{}", 1, 2)', '"1-2"')


@feature("RUN.limits")
def test_r026_deep_recursion_depth_not_reduced_by_guard():
    # the nesting guard must not lower the reachable recursion depth
    expect_value("fn f(n) { if n == 0 then return 0\nreturn f(n - 1) }\nf(499)", "0")


# ------------------------------------------------------------ known defects fixed 2026-12-19
# R030-R033 retire known defects D002, D004, D005 and D007.


@feature("RUN.copy", "RUN.structs")
@pytest.mark.parametrize(
    "src",
    [
        "var x = [1]\nstruct S { var l = [0] }\nvar s = S()\ns.l = x\nx[0] = 9\ns.l",
        "var x = [1]\nstruct S { var l = [0] }\nvar s = S(l = x)\nx[0] = 9\ns.l",
        "var x = [1]\nstruct S { var l = [0] }\nvar s = S(x)\nx[0] = 9\ns.l",
        "var x = [1]\ncontainer C { var v = [0] }\nC::v = x\nx[0] = 9\nC::v",
        "container C { var v = [0]\nfn set(a) { self.v = a } }\nvar x = [1]\nC::set(x)\nx[0] = 9\nC::v",
        # and the other direction: mutating the field leaves the source alone
        "var x = [1]\nstruct S { var l = [0] }\nvar s = S()\ns.l = x\ns.l[0] = 9\nx",
    ],
)
def test_r030_lists_stored_in_fields_aliased_the_source(src):
    # was D002: the field shared the list, so mutating x changed it ([9])
    expect_value(src, "[1]")


@feature("PAR.unary")
@pytest.mark.parametrize("src", ['+"a"', "+true", "+none"])
def test_r031_unary_plus_accepted_non_numbers(src):
    # was D004: +"a" evaluated to "a" while -"a" was RUN003
    expect_error(src, "RUN003")


@feature("PAR.unary")
@pytest.mark.parametrize(
    "src, value", [("+5", "5"), ("+2.5", "2.5"), ("+inf", "inf"), ("+[1, 2]", "[1, 2]")]
)
def test_r031_unary_plus_still_accepts_numbers_and_lists(src, value):
    expect_value(src, value)


@feature("RUN.lists")
@pytest.mark.parametrize(
    "src, code",
    [
        ("[true] * 2", "RUN099"),
        ("[none] / 2", "RUN099"),
        ('[1, "a"] / 2', "RUN099"),
        ('[1, 2] * [3, true]', "RUN099"),
        ('-[1, "a"]', "RUN003"),
    ],
)
def test_r032_elementwise_ops_kept_unsupported_elements(src, code):
    # was D005: [true] * 2 -> [true], -[1, "a"] -> [-1, "a"], no error
    expect_error(src, code)


@feature("RUN.lists", "PAR.unary")
@pytest.mark.parametrize(
    "src, value",
    [
        ("-[inf, 2]", "[-inf, -2]"),  # inf used to be silently kept un-negated
        ("-[1, [2, 3]]", "[-1, [-2, -3]]"),
        ("var a : Float[] = [1.5, 2.0]\n(-a).type", '"Array"'),
        ('[1, 2] * ["a", "b"]', '["a", "bb"]'),
    ],
)
def test_r032_elementwise_ops_on_valid_elements_unchanged(src, value):
    expect_value(src, value)


@feature("PAR.try")
@pytest.mark.parametrize(
    "src, code",
    [("try {", "SYN026"), ("try {\n", "SYN026"), ("try { }", "SYN025"), ("try {\n}", "SYN025")],
)
def test_r033_unterminated_try_was_called_empty(src, code):
    # was D007: `try {` at end of input reported SYN025 (empty block)
    expect_error(src, code)


@feature("LEX.ellipsis")
@pytest.mark.parametrize(
    "src, value",
    [
        ("fn f(xs...) { return xs }\nf(1, 2)", "[1, 2]"),
        ("var x = [1, 2, 3, 4]\nx[1..3]", "[2, 3]"),  # slices keep '..'
    ],
)
def test_r034_ellipsis_never_lexed(src, value):
    # was D003: '...' lexed as DOTDOT, DOT (`peek(2)` compared one char
    # with ".."), so variadic parameters could not be parsed
    expect_value(src, value)


@feature("PAR.ifdef")
@pytest.mark.parametrize(
    "src, outcome",
    [("[#ifdef] X\n1\n[#endif]\n2", "2"), ("[#ifdef]", "SYN101")],
)
def test_r035_ifdef_crashed_the_parser(src, outcome):
    # was D001: Parser._pass() was a stub (printed "Hi", returned None),
    # so [#ifdef] crashed with AttributeError instead of a B# result
    if outcome.startswith("SYN"):
        expect_error(src, outcome)
    else:
        expect_value(src, outcome)


@feature("ERR.catalog")
def test_r036_hints_printed_escaped_braces():
    # Hints were never .format()ed: SYN026 showed "Close the try block with '}}'".
    outcome = parse("try { 1")
    assert outcome.error.error_code == "SYN026"
    assert outcome.error.hint == "Close the try block with '}'"


@feature("ERR.catalog")
def test_r036_hint_placeholders_are_filled():
    from B_Sharp.Errors.error_catalog import ERROR_CATALOG
    from B_Sharp.Errors.errors import Error

    outcome = run("var x : Double = 1.5")
    assert outcome.error.hint.startswith("Use 'Float' instead")
    for code in ERROR_CATALOG:
        hint = Error(None, None, code).hint
        assert "{{" not in hint and "}}" not in hint, code
