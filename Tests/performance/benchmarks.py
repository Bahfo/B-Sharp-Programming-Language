"""
B# performance benchmarks.

    python Tests/performance/benchmarks.py                 # run, write reports
    python Tests/performance/benchmarks.py --quick         # fewer repetitions
    python Tests/performance/benchmarks.py --save-baseline # record a baseline
    python Tests/performance/benchmarks.py --only lexer    # filter by name

Results go to Tests/reports/benchmarks.{json,md}. When
Tests/performance/baseline.json exists, each result is compared with it
(ratio > 1 means slower). Benchmarks never fail on timing; they measure.

Each workload is deterministic. Times are the median of N runs
(wall clock, time.perf_counter); memory is the tracemalloc peak of one run.
"""

from __future__ import annotations

import argparse
import json
import platform
import statistics
import subprocess
import sys
import time
import tracemalloc
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTS = HERE.parent
REPO = TESTS.parent
sys.path[:0] = [str(REPO), str(TESTS)]

from B_Sharp.lexer import Lexer  # noqa: E402
from B_Sharp.frontend import parse_source  # noqa: E402
from utilities.harness import run  # noqa: E402


def big_source(lines: int) -> str:
    out = []
    for i in range(lines):
        out.append(f"var v{i} : Integer = {i} * 2 + ({i} % 7) - 1 // comment {i}")
        if i % 50 == 0:
            out.append(f'fn f{i}(a : Integer, b : String) -> Integer {{ if a > 0 {{ return a }} return {i} }}')
    return "\n".join(out)


SOURCE_10K = big_source(10_000)

WORKLOADS = {
    # name: (kind, payload, unit-count for throughput, unit name)
    "lexer.10k_lines": ("lex", SOURCE_10K, 10_000, "lines"),
    "parser.10k_lines": ("parse", SOURCE_10K, 10_000, "lines"),
    "interp.fib_20": ("run", "fn fib(n) { if n < 2 then return n\nreturn fib(n-1) + fib(n-2) }\nfib(20)", None, None),
    "interp.loop_100k": ("run", "var s = 0\nfor (var i = 0; i < 100000; i++) { s = s + i }\ns", 100_000, "iterations"),
    "interp.sieve_5000": ("run", (
        "var p = []\nfor (var i = 0; i <= 5000; i++) { p.push(true) }\n"
        "for (var i = 2; i * i <= 5000; i++) { if p[i] { for (var m = i * i; m <= 5000; m = m + i) { p[m] = false } } }\n"
        "var c = 0\nfor (var i = 2; i <= 5000; i++) { if p[i] { c++ } }\nc"), None, None),
    "interp.calls_20k": ("run", "fn id(x) { return x }\nvar s = 0\nfor (var i = 0; i < 20000; i++) { s = s + id(i) }\ns", 20_000, "calls"),
    "interp.string_build_5k": ("run", 'var s = ""\nfor (var i = 0; i < 5000; i++) { s = s + "x" }\ns.length', None, None),
    "interp.struct_churn_5k": ("run", "struct P { var x = 0\nvar y = 0 }\nvar t = 0\nfor (var i = 0; i < 5000; i++) { var p = P(x = i)\nt = t + p.x }\nt", None, None),
    "interp.list_50k": ("run", "var l = []\nfor (var i = 0; i < 50000; i++) { l.push(i) }\nl.length", 50_000, "elements"),
    "interp.flat_expr_50k": ("run", "1" + " + 1" * 49_999, 50_000, "terms"),
    "interp.deep_recursion_499": ("run", "fn f(n) { if n == 0 then return 0\nreturn 1 + f(n - 1) }\nf(499)", None, None),
    "interp.nested_list_1000": ("run", "var x = [1]\nvar i = 0\nwhile i < 1000 { x = [x]\ni++ }\n1", None, None),
    "end_to_end.10k_lines": ("run", SOURCE_10K + "\nv9999", 10_000, "lines"),
    "cli.startup": ("cli", "1", None, None),
}

NOT_APPLICABLE = {
    "semantic_analysis": "B# has no separate semantic pass: checks run inside the parser and interpreter (covered by parser.* and interp.*)",
    "compilation": "no compiler backend exists in the repository",
}


def _once(kind, payload):
    if kind == "lex":
        tokens, err = Lexer("bench.bsharp", payload).tokenize()
        assert err is None
    elif kind == "parse":
        res = parse_source("bench.bsharp", payload)
        assert res.error is None, res.error.details
    elif kind == "run":
        out = run(payload)
        assert out.ok, out.describe()
    elif kind == "cli":
        path = TESTS / "reports" / "bench_startup.bsharp"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(payload)
        subprocess.run([sys.executable, str(REPO / "bsharp.py"), str(path)],
                       capture_output=True, check=True)
        path.unlink()


def measure(name, repeats):
    kind, payload, units, unit_name = WORKLOADS[name]
    _once(kind, payload)  # warm-up (imports, caches)
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        _once(kind, payload)
        times.append(time.perf_counter() - t0)
    peak = None
    if kind != "cli":
        tracemalloc.start()
        _once(kind, payload)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    median = statistics.median(times)
    result = {"median_s": round(median, 5), "min_s": round(min(times), 5),
              "runs": repeats, "peak_memory_bytes": peak}
    if units:
        result["throughput"] = f"{units / median:,.0f} {unit_name}/s"
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true", help="1 run per workload")
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--only", default="", help="substring filter on workload names")
    ap.add_argument("--save-baseline", action="store_true")
    args = ap.parse_args(argv)
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 10_000))

    repeats = 1 if args.quick else args.repeats
    names = [n for n in WORKLOADS if args.only in n]
    baseline_path = HERE / "baseline.json"
    baseline = json.loads(baseline_path.read_text())["results"] if baseline_path.exists() else {}

    results = {}
    for name in names:
        print(f"{name:<28}", end="", flush=True)
        results[name] = measure(name, repeats)
        r = results[name]
        extra = f"  {r['throughput']}" if "throughput" in r else ""
        if name in baseline:
            r["vs_baseline"] = round(r["median_s"] / baseline[name]["median_s"], 2)
            extra += f"  x{r['vs_baseline']} vs baseline"
        print(f"{r['median_s'] * 1000:10.1f} ms{extra}")

    report = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "repeats": repeats,
        "results": results,
        "not_applicable": NOT_APPLICABLE,
    }
    out_dir = TESTS / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "benchmarks.json").write_text(json.dumps(report, indent=1))
    lines = ["# B# benchmarks", "", f"Python {report['python']} on {report['platform']}, "
             f"median of {repeats} run(s).", "",
             "| workload | median ms | throughput | peak memory | vs baseline |",
             "|---|---:|---|---:|---:|"]
    for name, r in results.items():
        mem = f"{r['peak_memory_bytes'] / 1e6:.1f} MB" if r["peak_memory_bytes"] else "n/a"
        lines.append(f"| {name} | {r['median_s'] * 1000:.1f} | {r.get('throughput', '')} "
                     f"| {mem} | {r.get('vs_baseline', '')} |")
    lines += ["", "Not applicable:", ""] + [f"- **{k}**: {v}" for k, v in NOT_APPLICABLE.items()]
    (out_dir / "benchmarks.md").write_text("\n".join(lines) + "\n")
    if args.save_baseline:
        baseline_path.write_text(json.dumps(report, indent=1))
        print(f"baseline saved to {baseline_path}")
    print(f"report: {out_dir / 'benchmarks.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
