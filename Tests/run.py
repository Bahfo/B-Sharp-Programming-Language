#!/usr/bin/env python3
"""
Unified runner for the B# test framework (a thin layer over pytest).

    python Tests/run.py                  # default suite (everything but slow/benchmark)
    python Tests/run.py lexer parser     # one or more suites
    python Tests/run.py regression -v    # extra args are passed to pytest
    python Tests/run.py all --slow       # include slow stress tests
    python Tests/run.py coverage         # default suite + implementation line coverage
    python Tests/run.py bench            # performance benchmarks (not pytest)
    python Tests/run.py --list           # list suites

Any pytest option works after the suite names, e.g. `-k precision`,
`-x`, `--lf`, or a file path: `python Tests/run.py Tests/unit/cli/test_cli.py`.
Reports are written to Tests/reports/ (summary.json, report.md,
feature_coverage.json, traceability.md, known_defects.md, junit.xml).

For an interactive console (suite picker, live progress, reports,
history) use `python Tests/bstest.py`.
"""

import os
import subprocess
import sys
from pathlib import Path

TESTS = Path(__file__).resolve().parent
REPO = TESTS.parent

SUITES = {
    "all": ("everything except slow/benchmark", []),
    "unit": ("all unit suites", ["-m", "unit"]),
    "lexer": ("lexer", ["-m", "lexer"]),
    "parser": ("parser and AST", ["-m", "parser"]),
    "types": ("type system", ["-m", "types"]),
    "semantic": ("scopes, names, const, enforce", ["-m", "semantic"]),
    "runtime": ("interpreter/runtime", ["-m", "runtime"]),
    "interpreter": ("alias of runtime", ["-m", "runtime"]),
    "builtins": ("builtin functions", ["-m", "builtins"]),
    "diagnostics": ("error catalog and rendering", ["-m", "diagnostics"]),
    "compiler": ("compiler/backend status", ["-m", "compiler"]),
    "cli": ("command line", ["-m", "cli"]),
    "integration": ("subsystem integration", ["-m", "integration"]),
    "e2e": ("end-to-end golden programs", ["-m", "e2e"]),
    "regression": ("fixed-defect reproductions", ["-m", "regression"]),
    "conformance": ("approved rules", ["-m", "conformance"]),
    "differential": ("execution-route comparison", ["-m", "differential"]),
    "stress": ("stress tests (add --slow for heavy ones)", ["-m", "stress"]),
    "framework": ("framework self-tests", ["-m", "framework"]),
    "defects": ("known-defect reproductions (strict xfail)", ["-m", "defect"]),
    "coverage": ("default suite + line coverage", ["--bsharp-codecov"]),
}

# The suites shown as pickable building blocks (aliases and meta-suites omitted).
PICKABLE = ["lexer", "parser", "types", "semantic", "runtime", "builtins", "diagnostics",
            "compiler", "cli", "integration", "e2e", "regression", "conformance",
            "differential", "stress", "framework", "defects"]


def build_command(names=(), slow=False, coverage=False, options=(), targets=(),
                  include_all_markers=False):
    """The pytest command line for the given suites and options.

    include_all_markers drops the default marker filter (used when the
    selection is an explicit list of test ids).
    """
    markers, extra = [], []
    for name in names or ["all"]:
        args = SUITES[name][1]
        if args[:1] == ["-m"]:
            markers.append(args[1])
        else:
            extra += args
    if coverage and "--bsharp-codecov" not in extra:
        extra.append("--bsharp-codecov")
    expr = " or ".join(f"({m})" for m in markers) if markers else ""
    if include_all_markers:
        expr = "benchmark or not benchmark"
    elif not slow:
        expr = f"({expr}) and not slow and not benchmark" if expr else "not slow and not benchmark"
    elif expr:
        expr = f"({expr}) and not benchmark"
    else:
        expr = "not benchmark"
    reports = Path(os.environ.get("BSHARP_TEST_REPORTS") or TESTS / "reports")
    reports.mkdir(parents=True, exist_ok=True)
    return [sys.executable, "-m", "pytest", *(list(targets) or [str(TESTS)]), "-m", expr,
            f"--junitxml={reports / 'junit.xml'}", *extra, *options]


def main(argv):
    if "--list" in argv:
        for name, (text, _) in SUITES.items():
            print(f"  {name:<13} {text}")
        print("  bench         performance benchmarks (Tests/performance/benchmarks.py)")
        return 0
    if argv and argv[0] == "bench":
        return subprocess.call([sys.executable, str(TESTS / "performance" / "benchmarks.py"),
                                *argv[1:]], cwd=REPO)

    names, rest = [], []
    for arg in argv:
        (names if arg in SUITES and not rest else rest).append(arg)
    slow = "--slow" in rest
    if slow:
        rest.remove("--slow")
    targets = [a for a in rest if Path(a).exists()]
    options = [a for a in rest if a not in targets]
    cmd = build_command(names, slow=slow, options=options, targets=targets)
    print("$", " ".join(cmd[2:]), flush=True)
    return subprocess.call(cmd, cwd=REPO)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
