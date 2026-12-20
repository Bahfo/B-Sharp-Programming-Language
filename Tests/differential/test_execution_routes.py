"""
Differential tests across execution routes.

B# has no compiler backend (see unit/compiler), so interpreter-vs-compiler
differential testing is not applicable. What can diverge today are the
three public routes into the interpreter:

  * in-process  bsharp.run_source (used by embedders and these tests)
  * file        `python bsharp.py prog.bsharp`
  * REPL        `python bsharp.py` with the program on stdin

Every program below must produce the same visible output and the same
diagnostic code through all three. Programs are single-line (statements
separated by ';') so the REPL can run them as one input.
"""

import re

import pytest

from B_Sharp.ASTNodes.instances import Empty
from B_Sharp.CodeExecution.caller_macros import get_config, render_value
from utilities.harness import run, run_cli, strip_ansi

PROGRAMS = [
    "1 + 2 * 3",
    "var x = 10; x / 4",
    "2 ^ 10",
    "-7 % 2",
    '"ab" * 3',
    '"n=" + 42',
    "[1, 2, 3][1..]",
    "(1, \"a\")",
    "var t = 0; for (var i = 0; i < 5; i++) { t = t + i }; t",
    "fn f(n) { if n < 2 then return n; return f(n - 1) + f(n - 2) }; f(12)",
    "struct P { var x = 1 }; P(x = 5)",
    "container C { var v = 3 }; C::v * 2",
    "__writeln(1, 2); __write(\"x\"); 3",
    "__format(\"{} {}\", 1, 2)",
    "cast(3.9, Integer)",
    "5f",
    "nan == nan",
    "var l = [3]; l.push(4); l",
    "try { 1 / 0 } catch (RunTimeError e) { __writeln(e.type) }",
    "1 / 0",
    "2 ^ 63",
    "[1] == 1",
    "undefined_name",
    "1 +",
    "var a = 1; var a = 2",
    "(-1) ^ 0.5",
    "fn f(n) { return f(n) }; f(1)",
]

CODE_RE = re.compile(r"\(([A-Z]{3}\d{3})\)")


def in_process(src):
    outcome = run(src)
    assert outcome.internal_error is None, outcome.describe()
    text = outcome.stdout
    if outcome.error is None and outcome.value is not None and not isinstance(outcome.value, Empty):
        text += render_value(outcome.value, get_config(None)) + "\n"
    return text, outcome.error_code


def via_file(src, tmp_path):
    path = tmp_path / "prog.bsharp"
    path.write_text(src)
    result = run_cli([path])
    codes = CODE_RE.findall(strip_ansi(result.stderr))
    return result.stdout, codes[0] if codes else None


def via_repl(src):
    result = run_cli([], stdin=src + "\n")
    out = strip_ansi(result.stdout)
    body = out.split("press Ctrl+C to exit.\n\n", 1)[1]
    body = body.replace("bsharp> ", "")
    body = body.replace("\nExiting B_Sharp.\n", "")
    codes = CODE_RE.findall(strip_ansi(result.stderr))
    return body, codes[0] if codes else None


@pytest.mark.feature("CLI.run", "CLI.repl")
@pytest.mark.parametrize("src", PROGRAMS)
def test_routes_agree(src, tmp_path):
    expected = in_process(src)
    assert via_file(src, tmp_path) == expected, "file route diverges from in-process"
    assert via_repl(src) == expected, "REPL route diverges from in-process"


@pytest.mark.feature("COMP.backend")
def test_interpreter_vs_compiler_is_not_applicable():
    pytest.skip("not applicable: the repository has no compiler backend to compare against")
