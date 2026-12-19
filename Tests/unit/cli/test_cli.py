"""The `bsharp.py` command line, exercised as a user runs it (subprocess)."""

import os
import signal
import subprocess
import sys
import time

import pytest

from utilities.harness import BSHARP_PY, run_cli, strip_ansi

feature = pytest.mark.feature


@pytest.fixture
def program(tmp_path):
    def make(source, name="prog.bsharp", encoding="utf-8"):
        path = tmp_path / name
        if isinstance(source, bytes):
            path.write_bytes(source)
        else:
            path.write_text(source, encoding=encoding)
        return path

    return make


# ------------------------------------------------------------ running files


@feature("CLI.run")
@pytest.mark.parametrize("prefix", [[], ["run"]])
def test_run_file(program, prefix):
    path = program('__writeln("hello")\n__write(1, 2)\n')
    result = run_cli([*prefix, path])
    assert (result.returncode, result.stdout, result.stderr) == (0, "hello\n12", "")


@feature("CLI.run")
def test_final_value_is_echoed(program):
    result = run_cli([program("var x = 20\nx + 22")])
    assert result.stdout == "42\n" and result.returncode == 0


@feature("CLI.run")
@pytest.mark.parametrize("src", ["var x = 1", "__writeln(1)", "none", "fn f() { }\nf()", ""])
def test_none_result_is_not_echoed(program, src):
    result = run_cli([program(src)])
    assert result.returncode == 0
    assert not result.stdout.endswith("none\n")


@feature("CLI.run")
def test_relative_path_and_cwd(program, tmp_path):
    program("1 + 1", name="rel.bsharp")
    result = run_cli(["rel.bsharp"], cwd=tmp_path)
    assert result.stdout == "2\n"


@feature("CLI.run")
def test_utf8_bom_is_accepted(program):
    result = run_cli([program("﻿__writeln(\"bom\")", encoding="utf-8")])
    assert result.returncode == 0 and result.stdout == "bom\n"


@feature("CLI.run")
def test_program_reads_stdin(program):
    result = run_cli([program("var n = __readln()\n__writeln(\"hi \" + n)")], stdin="ann\n")
    assert result.stdout == "hi ann\n"


@feature("CLI.run")
def test_running_leaves_no_artifacts(program, tmp_path):
    path = program("var x = [1, 2, 3]\n__writeln(x)")
    before = sorted(p.name for p in tmp_path.iterdir())
    run_cli([path], cwd=tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == before


# ------------------------------------------------------------ options


@feature("CLI.options")
@pytest.mark.parametrize("flag", ["-m", "--measure"])
def test_measure_flag(program, flag):
    result = run_cli([program("1"), flag])
    lines = result.stdout.splitlines()
    assert lines[0] == "1"
    assert lines[1].startswith("Measured runtime: ") and lines[1].endswith("s")
    float(lines[1].split(": ")[1][:-1])


@feature("CLI.options")
@pytest.mark.parametrize("flag", ["-h", "--help"])
def test_help(flag):
    result = run_cli([flag])
    assert result.returncode == 0 and result.stdout.startswith("Usage:")
    assert "-m, --measure" in result.stdout


@feature("CLI.options")
@pytest.mark.parametrize(
    "args, message",
    [
        (["run"], "No file specified"),
        (["-m"], "No file specified"),
        (["a.bsharp", "b.bsharp"], "Expected one file, got 2"),
        (["--bogus", "a.bsharp"], "Unknown option '--bogus'"),
    ],
)
def test_argument_errors(args, message):
    result = run_cli(args)
    assert result.returncode == 1 and result.stdout == ""
    assert message in result.stderr and "Usage:" in result.stderr


# ------------------------------------------------------------ errors and exit codes


@feature("CLI.errors")
@pytest.mark.parametrize(
    "setup, message, code",
    [
        ("missing", "does not exist", 1),
        ("wrong_ext", "Invalid file extension", 1),
        ("directory", "Error reading file", 1),
        ("not_utf8", "not valid UTF-8", 2),
    ],
)
def test_file_errors(tmp_path, setup, message, code):
    if setup == "missing":
        target = tmp_path / "nope.bsharp"
    elif setup == "wrong_ext":
        target = tmp_path / "prog.txt"
        target.write_text("1")
    elif setup == "directory":
        target = tmp_path / "dir.bsharp"
        target.mkdir()
    else:
        target = tmp_path / "bin.bsharp"
        target.write_bytes(b"\xff\xfe\x00")
    result = run_cli([target])
    assert result.returncode == code and message in result.stderr and result.stdout == ""


@feature("CLI.errors")
@pytest.mark.parametrize(
    "src, code, exit_code",
    [
        ("1 +", "SYN007", 2),          # frontend errors exit 2
        ("@", "LEX001", 2),
        ("!pragma nope", "SYN080", 2),
        ("1 / 0", "RUN100", 1),        # runtime errors exit 1
        ("x", "ASN003", 1),
        ("2 ^ 63", "MTH001", 1),
    ],
)
def test_diagnostics_go_to_stderr_with_phase_exit_code(program, src, code, exit_code):
    result = run_cli([program(src)])
    assert result.returncode == exit_code
    assert result.stdout == ""
    assert f"({code})" in result.stderr_plain


@feature("CLI.errors")
def test_output_before_an_error_is_kept(program):
    result = run_cli([program('__writeln("before")\n1 / 0\n__writeln("after")')])
    assert result.stdout == "before\n" and "RUN100" in result.stderr and result.returncode == 1


@feature("CLI.errors")
def test_diagnostic_names_the_file_and_line(program):
    path = program("var a = 1\nvar b = a / 0", name="where.bsharp")
    text = run_cli([path]).stderr_plain
    assert f"╭─ {path}: in Line 2: Col 9" in text


@feature("CLI.errors")
def test_warnings_go_to_stderr_and_do_not_fail(program):
    result = run_cli([program("fn f() { return 1\n__writeln(2) }\n__writeln(f())")])
    assert result.returncode == 0 and result.stdout == "1\n" and "WRN001" in result.stderr


@feature("CLI.errors")
def test_deep_value_does_not_leak_a_traceback(program):
    src = "var x = (1,)\nvar i = 0\nwhile i < 5000 { x = (x,)\ni++ }\nx"
    result = run_cli([program(src)])
    assert result.returncode == 1 and "RUN151" in result.stderr
    assert "Traceback" not in result.stderr


@feature("CLI.errors")
def test_sigint_exits_130(program):
    path = program("while true { __readln() }")
    proc = subprocess.Popen(
        [sys.executable, str(BSHARP_PY), str(path)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    try:
        time.sleep(1.0)
        proc.send_signal(signal.SIGINT)
        _, err = proc.communicate(timeout=20)
    finally:
        if proc.poll() is None:
            proc.kill()
    assert proc.returncode == 130 and "interrupted" in err.lower()


# ------------------------------------------------------------ REPL


@feature("CLI.repl")
def test_repl_session_keeps_state():
    result = run_cli([], stdin="var x = 2\nx * 21\nexit()\n")
    lines = [l for l in strip_ansi(result.stdout).splitlines() if l.startswith("bsharp>")]
    assert lines[0] == "bsharp> 2"
    assert lines[1] == "bsharp> 42"
    assert result.returncode == 0


@feature("CLI.repl")
def test_repl_reports_errors_and_continues():
    result = run_cli([], stdin="1 / 0\n7\n")
    assert "RUN100" in result.stderr
    assert "bsharp> 7" in result.stdout
    assert result.returncode == 0


@feature("CLI.repl")
def test_repl_keeps_pragmas_between_lines():
    result = run_cli([], stdin="!pragma precision 2\n1.0 / 3.0\n")
    assert "bsharp> 0.33" in result.stdout


@feature("CLI.repl")
@pytest.mark.parametrize("stdin", ["quit()\n", "exit()\n", ""])
def test_repl_exits_cleanly(stdin):
    result = run_cli([], stdin=stdin)
    assert result.returncode == 0 and "Traceback" not in result.stderr
