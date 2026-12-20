"""
Conformance with accepted language rules.

Sources (the only ones that define intended behaviour today):
  * .agents/docs/SEMANTIC_STABILITY.md  - owner-confirmed rules O1-O6
  * .agents/docs/SPEC_comparison_overflow_cli.md (Approved 2026-11-13)
    rules R1.x comparison domains, R2.x truthiness, R3.x builtin
    protocol, R4.x checked integer arithmetic, SEM-13, CLI-1.
Test names carry the rule id.
"""

import pytest

from utilities.checks import expect_error, expect_value
from utilities.harness import run_cli

feature = pytest.mark.feature


# ------------------------------------------------- owner-confirmed rules


@feature("SEM.scope")
def test_o1_if_declarations_leak():
    expect_value("if true { var a = 1 }\na", "1")


@feature("SEM.scope")
@pytest.mark.parametrize(
    "src", ["var i = 0\nwhile i < 1 { var w = 1\ni++ }\nw",
            "for (var k = 0; k < 1; k++) { var z = 1 }\nz"])
def test_o2_loop_declarations_do_not_leak(src):
    expect_error(src, "ASN003")


@feature("SEM.scope")
def test_o3_function_declarations_do_not_leak():
    expect_error("fn f() { var z = 1 }\nf()\nz", "ASN003")


@feature("SEM.functions")
def test_o4_function_name_is_a_value():
    expect_value("fn f() { }\nf.type", '"Function"')


@feature("SEM.functions")
def test_o5_function_annotation():
    expect_value("fn f() { return 3 }\nvar g : Function = f\ng()", "3")


@feature("SEM.functions")
def test_o6_functions_passed_and_invoked_indirectly():
    expect_value("fn ap(h, x) { return h(x) }\nfn inc(n) { return n + 1 }\nap(inc, 1)", "2")


# ------------------------------------------------- R1 comparison domains


@feature("RUN.compare")
@pytest.mark.parametrize("src", ["[1] == 1", '1 < "a"', "none == 1", "'a' == \"a\""])
def test_r1_1_cross_domain_comparison_raises(src):
    expect_error(src, "CMP004")


@feature("RUN.compare")
@pytest.mark.parametrize("src", ["[1] < [2]", "(1,) > (0,)", "none <= none"])
def test_r1_2_ordering_only_for_numeric_text_char(src):
    expect_error(src, "CMP005")


@feature("RUN.compare")
@pytest.mark.parametrize("src", ["1 == true", "2 > true", "false < 1"])
def test_r1_3_bool_is_numeric(src):
    expect_value(src, "true")


@feature("RUN.compare")
@pytest.mark.parametrize("src, v", [("nan == nan", "false"), ("nan != nan", "true"),
                                    ("nan < 5", "false")])
def test_r1_4_nan_poison(src, v):
    expect_value(src, v)


@feature("RUN.compare")
@pytest.mark.parametrize("src, v", [("inf == -inf", "false"), ("inf <= inf", "true")])
def test_r1_5_inf(src, v):
    expect_value(src, v)


@feature("RUN.compare", "TYP.arrays")
def test_r1_6_array_and_list_share_a_domain():
    expect_value("var a : Integer[] = [1, 2]\na == [1, 2]", "true")


@feature("RUN.compare", "RUN.structs")
def test_r1_7_structural_cycle_safe_struct_equality():
    expect_value("struct P { var x = 0 }\nvar p = P()\np.x = p\np == p", "true")
    expect_value("struct P { var x = 0 }\nP(x = 1) == P(x = 1)", "true")
    expect_value("struct P { var x = 0 }\nstruct Q { var x = 0 }\nP() == Q()", "false")


@feature("RUN.compare")
def test_r1_8_identity_for_callables_and_errors():
    expect_value("fn f() { }\nfn g() { }\nf == g", "false")
    expect_value("__writeln == __writeln", "true")


@feature("RUN.compare")
def test_r1_9_is_aliases_equality():
    expect_value("1 is 1", "true")
    expect_error("[1] is 1", "CMP004")


@feature("RUN.compare")
def test_r1_10_char_and_string_differ():
    expect_error("'a' == \"a\"", "CMP004")


# ------------------------------------------------- R2 truthiness / not


@feature("RUN.truthiness")
@pytest.mark.parametrize(
    "src, v", [("if [1] then 1 else 2", "1"), ("if [] then 1 else 2", "2"),
               ("if (1, 2) then 1 else 2", "1"), ("if () then 1 else 2", "2"),
               ("struct P { var x = 0 }\nif P() then 1 else 2", "1")])
def test_r2_1_to_r2_3_collection_truthiness(src, v):
    expect_value(src, v)


@feature("RUN.truthiness")
@pytest.mark.parametrize(
    "src, v", [("not 0", "true"), ("not 1", "false"), ("not none", "true"),
               ('not "a"', "false"), ("not [1]", "false"), ("not []", "true")])
def test_r2_4_not_negates_truthiness(src, v):
    expect_value(src, v)


# ------------------------------------------------- R3 builtin protocol


@feature("BI.protocol")
def test_r3_builtin_operator_protocol():
    expect_value("__writeln == __writeln", "true")           # R3.2
    expect_value("fn f() { }\n__writeln == f", "false")      # R3.2
    expect_error("__writeln < __writeln", "CMP005")          # R3.3
    expect_error("__writeln + 1", "RUN099")                  # R3.4
    expect_value("not __writeln", "false")                   # R3.5


# ------------------------------------------------- R4 checked integers


@feature("RUN.int_arith")
@pytest.mark.parametrize("src", ["9223372036854775807 + 1", "(-9223372036854775807 - 1) - 1",
                                 "9223372036854775807 * 2"])
def test_r4_1_add_sub_mul_overflow(src):
    expect_error(src, "MTH001")


@feature("RUN.power")
@pytest.mark.parametrize("src", ["2 ^ 63", "10 ^ 400"])
def test_r4_2_power_overflow(src):
    expect_error(src, "MTH001")


@feature("RUN.div")
def test_r4_3_min_div_minus_one():
    expect_error("(-9223372036854775807 - 1) % -1", "MTH001")
    expect_value("(-9223372036854775807 - 1) ~ -1", "0")


@feature("RUN.increment")
def test_r4_4_increment_overflow():
    expect_error("var i = 9223372036854775807\ni++", "MTH001")


@feature("LEX.int")
def test_r4_5_oversized_literal():
    expect_error("9223372036854775808", "MTH001")


@feature("TYP.cast")
def test_r4_6_cast_keeps_wrapping():
    # Only a Float -> Integer cast can leave the range now (0.2.0); it wraps.
    expect_value("cast(1e19, Integer)", "-8446744073709551616")


# ------------------------------------------------- SEM-13 / CLI-1


@feature("PAR.ifver")
def test_sem13_unterminated_ifver():
    expect_error("[#ifver] __GNU_LINUX", "SYN093")


@feature("CLI.errors")
def test_cli1_diagnostics_on_stderr(tmp_path):
    path = tmp_path / "bad.bsharp"
    path.write_text("1 / 0")
    result = run_cli([path])
    assert result.stdout == "" and "RUN100" in result.stderr
