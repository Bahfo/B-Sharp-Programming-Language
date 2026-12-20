#!/usr/bin/env python3
"""
B# test console: an interactive TUI and a scriptable CLI for the test framework.

    python Tests/bstest.py                    # interactive console (TUI)
    python Tests/bstest.py menu               # numbered-menu console (no curses needed)

    python Tests/bstest.py run                # default suite with a live progress bar
    python Tests/bstest.py run lexer parser   # chosen suites
    python Tests/bstest.py run --slow --coverage --shuffle 7 -k precision -x
    python Tests/bstest.py run --failed       # rerun what failed in the last run
    python Tests/bstest.py run --feature RUN.lists
    python Tests/bstest.py run --defect <ID>

    python Tests/bstest.py suites             # list suites
    python Tests/bstest.py report             # last report summary
    python Tests/bstest.py features [--class "known defective"]
    python Tests/bstest.py feature RUN.lists  # traceability for one feature
    python Tests/bstest.py defects
    python Tests/bstest.py failures [RUN_ID]
    python Tests/bstest.py history [-n 20] [--clear]
    python Tests/bstest.py show RUN_ID
    python Tests/bstest.py diff [OLD [NEW]]   # compare runs (default: last two)
    python Tests/bstest.py coverage
    python Tests/bstest.py bench [--quick ...]

Only the Python standard library is used (curses for the TUI; on systems
without curses, `menu` and every subcommand still work).
"""

from __future__ import annotations

import argparse
import json
import locale
import os
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

TESTS = Path(__file__).resolve().parent
REPO = TESTS.parent
# BSHARP_TEST_REPORTS redirects reports/history (used by the console's own tests).
REPORTS = Path(os.environ.get("BSHARP_TEST_REPORTS") or TESTS / "reports")
CONSOLE_DIR = REPORTS / "console"
if str(TESTS) not in sys.path:
    sys.path.insert(0, str(TESTS))

import run as runner  # noqa: E402  (Tests/run.py)
from utilities import history  # noqa: E402
from utilities.events import EventTail, RunState  # noqa: E402
from utilities.feature_inventory import KNOWN_DEFECTS, features_as_dicts  # noqa: E402

FAILING = ("failed", "error", "xpassed")
CLASSES = ["fully tested", "partially tested", "tested, failing", "known defective",
           "untested", "not implemented", "not applicable"]


# =====================================================================
# symbols and colours
# =====================================================================

def _unicode_ok():
    enc = (getattr(sys.stdout, "encoding", None) or "").lower()
    return "utf" in enc


UNI = _unicode_ok()
SYM = {
    "passed": "✓" if UNI else "+", "failed": "✗" if UNI else "x", "error": "!",
    "skipped": "○" if UNI else "s", "xfailed": "◌" if UNI else "~", "xpassed": "◆" if UNI else "X",
    "bar_full": "█" if UNI else "#", "bar_empty": "░" if UNI else ".",
    "check_on": "[x]", "check_off": "[ ]", "arrow": "▶" if UNI else ">",
    "spark": "▁▂▃▄▅▆▇█" if UNI else "_.-=+*#@",
}
OUTCOME_LABEL = {"passed": "PASS", "failed": "FAIL", "error": "ERR ", "skipped": "SKIP",
                 "xfailed": "XFAIL", "xpassed": "XPASS"}


class Ansi:
    enabled = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    CODES = {"green": "32", "red": "31", "yellow": "33", "cyan": "36", "magenta": "35",
             "dim": "2", "bold": "1", "blue": "34"}

    @classmethod
    def c(cls, text, *styles):
        if not cls.enabled or not styles:
            return str(text)
        return "\x1b[" + ";".join(cls.CODES[s] for s in styles) + "m" + str(text) + "\x1b[0m"


OUTCOME_STYLE = {"passed": "green", "failed": "red", "error": "red", "skipped": "yellow",
                 "xfailed": "magenta", "xpassed": "red"}
CLASS_STYLE = {"fully tested": "green", "partially tested": "cyan", "tested, failing": "red",
               "known defective": "magenta", "untested": "yellow", "not implemented": "dim",
               "not applicable": "dim"}


# =====================================================================
# data access (reports and history; never imports the B# implementation)
# =====================================================================

def load_report(name):
    path = REPORTS / name
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def feature_rows():
    rows = load_report("feature_coverage.json")
    if rows:
        return rows
    return [dict(f, classification="(no report yet)", counts={}, tests=[])
            for f in features_as_dicts()]


def test_results():
    """nodeid -> latest known result, newest run first (last 30 runs)."""
    merged = dict(load_report("test_results.json") or {})
    for entry in history.load_runs(REPORTS)[::-1][:30]:
        detail = history.load_detail(entry["id"], REPORTS) or {}
        for nodeid, res in detail.get("results", {}).items():
            merged.setdefault(nodeid, res)
    return merged


INDEX_PATH = CONSOLE_DIR / "test_index.json"


def _sources_mtime():
    paths = list(TESTS.rglob("*.py")) + list((TESTS / "fixtures").rglob("*.bsharp"))
    return max((p.stat().st_mtime for p in paths if "reports" not in p.parts), default=0)


def test_index(refresh=False):
    """nodeid -> {features, defects, suites} for every test, from collection.

    Cached in reports/console/test_index.json and rebuilt when any test
    source is newer than the cache (about two seconds).
    """
    fresh = INDEX_PATH.exists() and INDEX_PATH.stat().st_mtime >= _sources_mtime()
    if refresh or not fresh:
        CONSOLE_DIR.mkdir(parents=True, exist_ok=True)
        tmp = INDEX_PATH.with_suffix(".tmp")
        subprocess.run([sys.executable, "-m", "pytest", str(TESTS), "--collect-only", "-q",
                        "-m", "benchmark or not benchmark", "--bsharp-index", str(tmp)],
                       cwd=REPO, capture_output=True, text=True)
        if tmp.exists():
            tmp.replace(INDEX_PATH)
    try:
        return json.loads(INDEX_PATH.read_text())
    except (OSError, json.JSONDecodeError):
        return {}


def tests_for_feature(fid):
    return sorted(n for n, r in test_index().items() if fid in r.get("features", []))


def tests_for_defect(did):
    return sorted(n for n, r in test_index().items() if did in r.get("defects", []))


def time_ago(iso):
    try:
        then = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return "?"
    secs = int((datetime.now() - then).total_seconds())
    if secs < 60:
        return f"{secs}s ago"
    if secs < 3600:
        return f"{secs // 60}m ago"
    if secs < 86400:
        return f"{secs // 3600}h ago"
    return f"{secs // 86400}d ago"


def fmt_duration(seconds):
    if seconds is None:
        return "-"
    seconds = float(seconds)
    if seconds < 60:
        return f"{seconds:.1f}s"
    return f"{int(seconds // 60)}m{int(seconds % 60):02d}s"


def sparkline(values, width=None):
    if not values:
        return ""
    values = values[-width:] if width else values
    lo, hi = min(values), max(values)
    chars = SYM["spark"]
    if hi == lo:
        return chars[0] * len(values)
    return "".join(chars[int((v - lo) / (hi - lo) * (len(chars) - 1))] for v in values)


def run_status(entry):
    t = entry.get("tests", {})
    if t.get("failed") or t.get("error") or t.get("xpassed"):
        return "failed"
    if entry.get("exitstatus") not in (0, None):
        return "error"
    return "passed"


def compress_lines(lines):
    """[1,2,3,7,9,10] -> '1-3, 7, 9-10'"""
    out, start, prev = [], None, None
    for n in sorted(lines):
        if start is None:
            start = prev = n
        elif n == prev + 1:
            prev = n
        else:
            out.append(f"{start}-{prev}" if prev != start else str(start))
            start = prev = n
    if start is not None:
        out.append(f"{start}-{prev}" if prev != start else str(start))
    return ", ".join(out)


# =====================================================================
# run engine
# =====================================================================

class TestRun:
    """A pytest run in a subprocess, followed through the event stream."""

    kind = "pytest"

    def __init__(self, label, names=(), slow=False, coverage=False, shuffle=None,
                 keyword=None, failfast=False, ids=None, targets=()):
        CONSOLE_DIR.mkdir(parents=True, exist_ok=True)
        stamp = f"{os.getpid()}-{time.time_ns()}"
        self.label = label
        self.events_path = CONSOLE_DIR / f"events-{stamp}.jsonl"
        self.log_path = CONSOLE_DIR / "last_run.log"
        self.ids_path = None
        options = ["-q", "--bsharp-events", str(self.events_path), "--bsharp-label", label]
        if shuffle is not None:
            options += ["--bsharp-shuffle", str(shuffle)]
        if keyword:
            options += ["-k", keyword]
        if failfast:
            options.append("-x")
        if ids is not None:
            self.ids_path = CONSOLE_DIR / f"ids-{stamp}.json"
            self.ids_path.write_text(json.dumps(sorted(ids)))
            options += ["--bsharp-only-ids", str(self.ids_path)]
        self.cmd = runner.build_command(names, slow=slow, coverage=coverage, options=options,
                                        targets=targets, include_all_markers=ids is not None)
        self.state = RunState()
        self.tail = EventTail(self.events_path)
        self.proc = None
        self.started = None
        self.ended = None
        self.cancelled = False

    def start(self):
        self._log = open(self.log_path, "w", encoding="utf-8")
        kwargs = {"start_new_session": True} if os.name == "posix" else {}
        self.proc = subprocess.Popen(self.cmd, cwd=REPO, stdout=self._log,
                                     stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, **kwargs)
        self.started = time.time()
        return self

    def poll(self):
        """Consumes new events; returns True while the run is in progress."""
        for event in self.tail.read():
            self.state.apply(event)
        if self.proc is not None and self.proc.poll() is not None and self.ended is None:
            for event in self.tail.read():
                self.state.apply(event)
            self.ended = time.time()
            self._log.close()
            self._cleanup()
        return self.ended is None

    def cancel(self):
        if self.proc is None or self.proc.poll() is not None:
            return
        self.cancelled = True
        try:
            if os.name == "posix":
                os.killpg(self.proc.pid, signal.SIGINT)  # pytest still writes reports
            else:
                self.proc.terminate()
        except OSError:
            pass

    def kill(self):
        if self.proc is not None and self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait()
            self.poll()

    def _cleanup(self):
        for path in (self.events_path, self.ids_path):
            if path is not None:
                try:
                    path.unlink()
                except OSError:
                    pass

    @property
    def returncode(self):
        return None if self.proc is None else self.proc.returncode

    @property
    def elapsed(self):
        if self.started is None:
            return 0.0
        return (self.ended or time.time()) - self.started

    def eta(self):
        total, done = self.state.total, self.state.done
        if not total or not done or self.ended:
            return None
        return self.elapsed / done * (total - done)

    def log_tail(self, n):
        try:
            lines = self.log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return []
        return lines[-n:]


class CommandRun(TestRun):
    """A non-pytest command (benchmarks) followed through its log only."""

    kind = "command"

    def __init__(self, label, cmd):
        CONSOLE_DIR.mkdir(parents=True, exist_ok=True)
        self.label = label
        self.cmd = cmd
        self.log_path = CONSOLE_DIR / "last_command.log"
        self.events_path = CONSOLE_DIR / "none"
        self.ids_path = None
        self.state = RunState()
        self.tail = EventTail(self.events_path)
        self.proc = None
        self.started = None
        self.ended = None
        self.cancelled = False

    def cancel(self):
        self.cancelled = True
        if self.proc is not None and self.proc.poll() is None:
            self.proc.terminate()

    def _cleanup(self):
        pass


def make_run(label, **kw):
    return TestRun(label, **kw)


def bench_run(args=("--quick",)):
    return CommandRun("benchmarks " + " ".join(args),
                      [sys.executable, "-u", str(TESTS / "performance" / "benchmarks.py"), *args])


# =====================================================================
# plain CLI output
# =====================================================================

def progress_line(run, width):
    st = run.state
    c = st.counts()
    total = st.total or 0
    frac = st.done / total if total else 0.0
    bar_w = max(10, min(30, width // 4))
    filled = int(bar_w * frac)
    bad = c["failed"] + c["error"] + c["xpassed"]
    bar = Ansi.c(SYM["bar_full"] * filled, "red" if bad else "green") + \
        Ansi.c(SYM["bar_empty"] * (bar_w - filled), "dim")
    counts = (f"{Ansi.c(SYM['passed'] + str(c['passed']), 'green')} "
              f"{Ansi.c(SYM['failed'] + str(bad), 'red' if bad else 'dim')} "
              f"{Ansi.c(SYM['skipped'] + str(c['skipped']), 'yellow')} "
              f"{Ansi.c(SYM['xfailed'] + str(c['xfailed']), 'magenta')}")
    eta = run.eta()
    timing = fmt_duration(run.elapsed) + (f" eta {fmt_duration(eta)}" if eta else "")
    head = f"{bar} {st.done}/{total or '?'} {int(frac * 100):3d}%  {counts}  {timing}  "
    current = (st.current or "").split("::")[-1]
    visible = len(ansi_strip(head))
    room = max(0, width - visible - 1)
    return head + Ansi.c(current[:room], "dim")


def ansi_strip(text):
    import re

    return re.sub(r"\x1b\[[0-9;]*m", "", text)


def print_run_summary(run):
    st = run.state
    c = st.counts()
    bad = c["failed"] + c["error"] + c["xpassed"]
    status = Ansi.c(" CANCELLED ", "yellow", "bold") if run.cancelled else (
        Ansi.c(" FAILED ", "red", "bold") if bad or run.returncode not in (0, None)
        else Ansi.c(" PASSED ", "green", "bold"))
    print(f"{status} {run.label}  in {fmt_duration(run.elapsed)}")
    print(f"  {Ansi.c(str(c['passed']) + ' passed', 'green')}, "
          f"{Ansi.c(str(c['failed']) + ' failed', 'red' if c['failed'] else 'dim')}, "
          f"{Ansi.c(str(c['error']) + ' errors', 'red' if c['error'] else 'dim')}, "
          f"{c['skipped']} skipped, {Ansi.c(str(c['xfailed']) + ' known defects', 'magenta')}, "
          f"{c['xpassed']} xpassed")
    failures = st.failures()
    if failures:
        print(Ansi.c("\nFailures:", "bold"))
        for f in failures[:30]:
            print(f"  {Ansi.c(OUTCOME_LABEL[f['outcome']], 'red')} {f['id']}")
            if f.get("message"):
                print(f"        {Ansi.c(f['message'][:160], 'dim')}")
        if len(failures) > 30:
            print(f"  ... {len(failures) - 30} more (python Tests/bstest.py failures)")
    if st.run_id:
        print(Ansi.c(f"\nrecorded as {st.run_id}; full log: {run.log_path}", "dim"))
    elif run.returncode not in (0, 1, None) and not st.results:
        print(Ansi.c("\npytest did not run tests; last log lines:", "yellow"))
        for line in run.log_tail(15):
            print("  " + line)


def run_with_progress(run):
    width = shutil.get_terminal_size((100, 20)).columns
    live = sys.stdout.isatty()
    print(Ansi.c(f"{SYM['arrow']} {run.label}", "bold"))
    run.start()
    try:
        while run.poll():
            if live:
                sys.stdout.write("\r\x1b[2K" + progress_line(run, width))
                sys.stdout.flush()
            time.sleep(0.1)
    except KeyboardInterrupt:
        run.cancel()
        while run.poll():
            time.sleep(0.1)
    if live:
        sys.stdout.write("\r\x1b[2K")
    print_run_summary(run)
    return run.returncode if run.returncode is not None else 1


def print_table(headers, rows, styles=None):
    widths = [len(h) for h in headers]
    for row in rows:
        widths = [max(w, len(str(v))) for w, v in zip(widths, row)]
    print("  ".join(Ansi.c(h.ljust(w), "bold") for h, w in zip(headers, widths)))
    for i, row in enumerate(rows):
        cells = [str(v).ljust(w) for v, w in zip(row, widths)]
        if styles and styles[i]:
            idx, style = styles[i]
            cells[idx] = Ansi.c(cells[idx], style)
        print("  ".join(cells).rstrip())


def cmd_suites(_args):
    for name in runner.PICKABLE:
        print(f"  {Ansi.c(name.ljust(13), 'cyan')} {runner.SUITES[name][0]}")
    print(f"  {Ansi.c('all'.ljust(13), 'cyan')} {runner.SUITES['all'][0]}")
    return 0


def cmd_report(_args):
    summary = load_report("summary.json")
    if not summary:
        print("No report yet. Run: python Tests/bstest.py run")
        return 1
    t = summary["tests"]
    print(Ansi.c("Last report", "bold"), Ansi.c(f"({summary.get('label') or summary['selection']}, "
                                                f"{summary['generated']})", "dim"))
    print(f"  tests     {t['total']}: {Ansi.c(t['passed'], 'green')} passed, "
          f"{Ansi.c(t['failed'], 'red' if t['failed'] else 'dim')} failed, "
          f"{Ansi.c(t['error'], 'red' if t['error'] else 'dim')} errors, {t['skipped']} skipped, "
          f"{Ansi.c(t['xfailed'], 'magenta')} known defects, {t['xpassed']} xpassed")
    f = summary["features"]
    print(f"  features  {f['total']} inventoried, {f['with_tests']} with tests")
    for cls, n in f["by_class"].items():
        print(f"            {Ansi.c(cls.ljust(17), CLASS_STYLE.get(cls, 'dim'))} {n}")
    if summary.get("code_coverage") is not None:
        print(f"  coverage  {summary['code_coverage']}% of implementation lines")
    print(f"  duration  {fmt_duration(summary['duration_seconds'])}")
    print(Ansi.c(f"  files     {REPORTS}/report.md, traceability.md, known_defects.md", "dim"))
    return 0


def cmd_features(args):
    rows = feature_rows()
    if args.cls:
        rows = [r for r in rows if r["classification"] == args.cls]
    table, styles = [], []
    for r in rows:
        c = r.get("counts", {})
        table.append([r["id"], r["classification"], c.get("passed", 0),
                      c.get("failed", 0) + c.get("error", 0), c.get("xfailed", 0), r["title"]])
        styles.append((1, CLASS_STYLE.get(r["classification"], "dim")))
    print_table(["feature", "classification", "pass", "fail", "xfail", "title"], table, styles)
    return 0


def cmd_feature(args):
    row = next((r for r in feature_rows() if r["id"] == args.id), None)
    if row is None:
        print(f"unknown feature '{args.id}'")
        return 1
    print(Ansi.c(f"{row['id']} — {row['title']}", "bold"))
    print(f"  implementation: {row['where']}\n  status: {row['status']}   classification: "
          f"{Ansi.c(row['classification'], CLASS_STYLE.get(row['classification'], 'dim'))}")
    if row.get("defects"):
        print(f"  known defects: {', '.join(row['defects'])}")
    results = test_results()
    print(Ansi.c("\n  tests:", "bold"))
    for nodeid in tests_for_feature(args.id):
        outcome = results.get(nodeid, {}).get("outcome", "-")
        print(f"    {Ansi.c(OUTCOME_LABEL.get(outcome, '  - ').ljust(5), OUTCOME_STYLE.get(outcome, 'dim'))} {nodeid}")
    return 0


def cmd_defects(_args):
    if not KNOWN_DEFECTS:
        print("No known defects.")
        return 0
    results = test_results()
    for did, d in KNOWN_DEFECTS.items():
        tests = tests_for_defect(did)
        states = {results[t]["outcome"] for t in tests if t in results}
        state = ("fixed? (xpassed)" if "xpassed" in states or "failed" in states
                 else "reproduced" if states == {"xfailed"} else "not run")
        print(Ansi.c(f"{did}  {d['title']}", "bold"))
        print(f"      {d['class']}  ·  {len(tests)} reproduction(s): {state}")
        print(Ansi.c(f"      where: {d['where']}", "dim"))
        print(f"      expected: {d['expected']}\n      actual:   {d['actual']}\n")
    return 0


def _resolve_run(run_id):
    runs = history.load_runs(REPORTS)
    if not runs:
        return None
    if run_id is None:
        return runs[-1]
    for r in runs:
        if r["id"] == run_id or r["id"].startswith(run_id):
            return r
    return None


def cmd_failures(args):
    entry = _resolve_run(args.run)
    if entry is None:
        print("No such run in history.")
        return 1
    detail = history.load_detail(entry["id"], REPORTS) or {}
    failures = detail.get("failures", {})
    failing = [n for n, r in detail.get("results", {}).items() if r["outcome"] in FAILING]
    print(Ansi.c(f"Run {entry['id']} ({entry.get('label') or entry['selection']}): "
                 f"{len(failing)} failing", "bold"))
    for nodeid in sorted(failing):
        print(f"\n{Ansi.c('●', 'red')} {nodeid}")
        text = failures.get(nodeid, {}).get("text") or "(no failure text recorded)"
        for line in text.splitlines()[-25:]:
            print("    " + line)
    return 0


def cmd_history(args):
    if args.clear:
        n = history.clear(REPORTS)
        print(f"Deleted {n} recorded run(s).")
        return 0
    runs = history.load_runs(REPORTS)
    if not runs:
        print("No runs recorded yet.")
        return 0
    shown = runs[-args.n:][::-1]
    table, styles = [], []
    for r in shown:
        t = r["tests"]
        status = run_status(r)
        table.append([SYM[status if status != "error" else "error"], r["id"], time_ago(r["time"]),
                      t["passed"], t["failed"] + t["error"], t["xfailed"], t["skipped"],
                      fmt_duration(r.get("duration_seconds")),
                      f"{r['code_coverage']}%" if r.get("code_coverage") is not None else "-",
                      (r.get("commit") or "-") + ("*" if r.get("dirty") else ""),
                      (r.get("label") or r["selection"])[:50]])
        styles.append((0, "green" if status == "passed" else "red"))
    print_table(["", "run", "when", "pass", "fail", "xfail", "skip", "time", "cov", "commit",
                 "selection"], table, styles)
    fails = [r["tests"]["failed"] + r["tests"]["error"] for r in runs[-40:]]
    durs = [r.get("duration_seconds") or 0 for r in runs[-40:]]
    print(Ansi.c(f"\nfailures trend  {sparkline(fails)}   duration trend  {sparkline(durs)}", "dim"))
    return 0


def cmd_show(args):
    entry = _resolve_run(args.run)
    if entry is None:
        print("No such run in history.")
        return 1
    for line in run_detail_lines(entry):
        print(line[0])
    return 0


def run_detail_lines(entry):
    """[(text, style)] describing a run and its changes vs the previous run."""
    t = entry["tests"]
    lines = [(f"Run {entry['id']}  ({time_ago(entry['time'])}, {entry['time']})", "bold"),
             (f"selection: {entry.get('label') or entry['selection']}", None),
             (f"commit: {entry.get('commit') or '-'}{' (uncommitted changes)' if entry.get('dirty') else ''}", None),
             (f"tests: {t['total']} total, {t['passed']} passed, {t['failed']} failed, "
              f"{t['error']} errors, {t['skipped']} skipped, {t['xfailed']} known defects, "
              f"{t['xpassed']} xpassed", None),
             (f"duration: {fmt_duration(entry.get('duration_seconds'))}   coverage: "
              f"{entry.get('code_coverage') if entry.get('code_coverage') is not None else '-'}", None),
             ("", None)]
    prev = history.previous_of(entry["id"], REPORTS)
    if prev is not None:
        d = history.diff(history.load_detail(prev["id"], REPORTS),
                         history.load_detail(entry["id"], REPORTS))
        lines.append((f"Changes since {prev['id']}:", "bold"))
        for key, style in (("newly_failing", "red"), ("fixed", "green"),
                           ("still_failing", "yellow"), ("added", None), ("removed", None)):
            items = d[key]
            lines.append((f"  {key.replace('_', ' ')}: {len(items)}", style))
            if key in ("newly_failing", "fixed", "still_failing"):
                lines += [(f"     {n}", style) for n in items[:50]]
    else:
        lines.append(("(first recorded run: nothing to compare)", "dim"))
    detail = history.load_detail(entry["id"], REPORTS) or {}
    if detail.get("failures"):
        lines += [("", None), ("Failure messages:", "bold")]
        for nodeid, f in sorted(detail["failures"].items()):
            lines.append((f"  {nodeid}", "red"))
            lines.append((f"     {f.get('message', '')}", "dim"))
    return lines


def cmd_diff(args):
    runs = history.load_runs(REPORTS)
    if len(runs) < 2 and not (args.old and args.new):
        print("Need at least two recorded runs.")
        return 1
    new = _resolve_run(args.new) if args.new else runs[-1]
    old = _resolve_run(args.old) if args.old else history.previous_of(new["id"], REPORTS)
    if old is None or new is None:
        print("Run not found.")
        return 1
    d = history.diff(history.load_detail(old["id"], REPORTS), history.load_detail(new["id"], REPORTS))
    print(Ansi.c(f"{old['id']} → {new['id']}", "bold"))
    for key, style in (("newly_failing", "red"), ("fixed", "green"), ("still_failing", "yellow"),
                       ("added", "cyan"), ("removed", "dim")):
        print(f"  {Ansi.c(key.replace('_', ' ').ljust(14), style)} {len(d[key])}")
        if key in ("newly_failing", "fixed", "still_failing"):
            for n in d[key][:30]:
                print(f"      {n}")
    return 1 if d["newly_failing"] else 0


def cmd_coverage(_args):
    data = load_report("code_coverage.json")
    if not data:
        print("No coverage report yet. Run: python Tests/bstest.py run --coverage")
        return 1
    print(Ansi.c(f"Implementation line coverage: {data['percent']}% "
                 f"({data['covered_lines']}/{data['executable_lines']})", "bold"))
    for f in data["files"]:
        width = 24
        filled = int(width * f["percent"] / 100)
        style = "green" if f["percent"] >= 85 else "yellow" if f["percent"] >= 60 else "red"
        bar = Ansi.c(SYM["bar_full"] * filled, style) + Ansi.c(SYM["bar_empty"] * (width - filled), "dim")
        print(f"  {bar} {f['percent']:5.1f}%  {f['file']}")
    return 0


def cmd_bench(args):
    return subprocess.call([sys.executable, str(TESTS / "performance" / "benchmarks.py"), *args.rest],
                           cwd=REPO)


def cmd_run(args):
    names = args.suites or []
    for n in names:
        if n not in runner.SUITES:
            print(f"unknown suite '{n}' (see: python Tests/bstest.py suites)")
            return 2
    ids, label = None, "suites: " + (", ".join(names) if names else "all")
    if args.failed is not None:
        entry = _resolve_run(args.failed or None)
        ids = entry.get("failed", []) if entry else []
        label = f"rerun failures of {entry['id']}" if entry else "rerun failures"
        if not ids:
            print("The selected run had no failures.")
            return 0
    elif args.feature:
        ids = tests_for_feature(args.feature)
        label = f"feature {args.feature}"
    elif args.defect:
        ids = tests_for_defect(args.defect)
        label = f"defect {args.defect}"
    if ids is not None and not ids:
        print("No tests match that selection.")
        return 1
    if args.slow:
        label += " +slow"
    if args.coverage:
        label += " +coverage"
    run = make_run(label, names=names, slow=args.slow, coverage=args.coverage,
                   shuffle=args.shuffle, keyword=args.keyword, failfast=args.failfast,
                   ids=ids, targets=args.file or ())
    return run_with_progress(run)


# =====================================================================
# numbered-menu console (no curses)
# =====================================================================

def menu_main():
    actions = [
        ("Run all tests", lambda: run_with_progress(make_run("suites: all"))),
        ("Choose suites to run", _menu_choose),
        ("Rerun failures of the last run", lambda: cmd_run(_ns(failed=""))),
        ("Last report", lambda: cmd_report(None)),
        ("Features", lambda: cmd_features(_ns(cls=None))),
        ("Known defects", lambda: cmd_defects(None)),
        ("History", lambda: cmd_history(_ns(clear=False, n=20))),
        ("Compare last two runs", lambda: cmd_diff(_ns(old=None, new=None))),
        ("Coverage", lambda: cmd_coverage(None)),
        ("Benchmarks (quick)", lambda: cmd_bench(_ns(rest=["--quick"]))),
    ]
    while True:
        print(Ansi.c("\nB# test console", "bold", "cyan"))
        for i, (text, _) in enumerate(actions, 1):
            print(f"  {i:>2}) {text}")
        print("   q) Quit")
        try:
            choice = input("> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if choice in ("q", "quit", "exit"):
            return 0
        if choice.isdigit() and 1 <= int(choice) <= len(actions):
            try:
                actions[int(choice) - 1][1]()
            except KeyboardInterrupt:
                print("\n(interrupted)")
        else:
            print("Pick a number from the list.")


def _menu_choose():
    for i, name in enumerate(runner.PICKABLE, 1):
        print(f"  {i:>2}) {name:<13} {runner.SUITES[name][0]}")
    raw = input("suite numbers (e.g. 1 3 5): ").split()
    names = [runner.PICKABLE[int(x) - 1] for x in raw
             if x.isdigit() and 1 <= int(x) <= len(runner.PICKABLE)]
    if not names:
        print("Nothing selected.")
        return
    slow = input("include slow tests? [y/N] ").strip().lower() == "y"
    return run_with_progress(make_run("suites: " + ", ".join(names), names=names, slow=slow))


def _ns(**kw):
    base = dict(suites=None, slow=False, coverage=False, shuffle=None, keyword=None,
                failfast=False, failed=None, feature=None, defect=None, file=None)
    base.update(kw)
    return argparse.Namespace(**base)


# =====================================================================
# curses TUI
# =====================================================================

def tui_main():
    import curses

    locale.setlocale(locale.LC_ALL, "")
    return curses.wrapper(lambda scr: App(scr, curses).loop())


class ListView:
    def __init__(self):
        self.sel = 0
        self.top = 0

    def clamp(self, n, height):
        if n == 0:
            self.sel = self.top = 0
            return
        self.sel = max(0, min(self.sel, n - 1))
        if self.sel < self.top:
            self.top = self.sel
        if self.sel >= self.top + height:
            self.top = self.sel - height + 1
        self.top = max(0, min(self.top, max(0, n - height)))

    def handle(self, key, n, height, c):
        if key in (c.KEY_UP, ord("k")):
            self.sel -= 1
        elif key in (c.KEY_DOWN, ord("j")):
            self.sel += 1
        elif key == c.KEY_PPAGE:
            self.sel -= max(1, height - 1)
        elif key == c.KEY_NPAGE:
            self.sel += max(1, height - 1)
        elif key in (c.KEY_HOME, ord("g")):
            self.sel = 0
        elif key in (c.KEY_END, ord("G")):
            self.sel = n - 1
        else:
            return False
        self.clamp(n, height)
        return True


class Pager:
    def __init__(self, title, lines):
        self.title = title
        self.lines = lines  # [(text, style)]
        self.top = 0


class Screen:
    name = ""
    key = ""
    hints = []

    def __init__(self, app):
        self.app = app

    def on_show(self):
        pass

    def draw(self, y, x, h, w):
        pass

    def handle(self, key):
        return False


class App:
    TICK_MS = 150

    def __init__(self, scr, curses):
        self.scr = scr
        self.c = curses
        self.run = None
        self.status = ("Welcome. Number keys switch screens; ? for help.", "dim")
        self.pager = None
        self.quit = False
        self._init_colors()
        curses.curs_set(0)
        scr.keypad(True)
        scr.timeout(self.TICK_MS)
        self.screens = [DashboardScreen(self), RunScreen(self), ProgressScreen(self),
                        ResultsScreen(self), FeaturesScreen(self), DefectsScreen(self),
                        HistoryScreen(self), CoverageScreen(self), BenchScreen(self),
                        HelpScreen(self)]
        self.current = self.screens[0]
        self.current.on_show()

    # ---------------------------------------------------------- colours
    def _init_colors(self):
        c = self.c
        self.attr = {None: 0, "bold": c.A_BOLD, "dim": c.A_DIM, "rev": c.A_REVERSE}
        if not c.has_colors():
            for k in ("green", "red", "yellow", "cyan", "magenta", "blue", "header", "sel"):
                self.attr[k] = c.A_BOLD if k in ("header", "sel") else 0
            self.attr["sel"] = c.A_REVERSE
            self.attr["header"] = c.A_REVERSE
            return
        c.start_color()
        try:
            c.use_default_colors()
            bg = -1
        except c.error:
            bg = c.COLOR_BLACK
        pairs = {"green": c.COLOR_GREEN, "red": c.COLOR_RED, "yellow": c.COLOR_YELLOW,
                 "cyan": c.COLOR_CYAN, "magenta": c.COLOR_MAGENTA, "blue": c.COLOR_BLUE}
        for i, (name, fg) in enumerate(pairs.items(), 1):
            c.init_pair(i, fg, bg)
            self.attr[name] = c.color_pair(i)
        c.init_pair(10, c.COLOR_BLACK, c.COLOR_CYAN)
        self.attr["header"] = c.color_pair(10) | c.A_BOLD
        c.init_pair(11, c.COLOR_BLACK, c.COLOR_WHITE)
        self.attr["sel"] = c.color_pair(11)
        self.attr["bar_ok"] = self.attr["green"]

    def a(self, style):
        if isinstance(style, tuple):
            out = 0
            for s in style:
                out |= self.attr.get(s, 0)
            return out
        return self.attr.get(style, 0)

    # ---------------------------------------------------------- drawing
    def put(self, y, x, text, style=None, width=None):
        h, w = self.scr.getmaxyx()
        if y < 0 or y >= h or x >= w:
            return 0
        room = w - x - (1 if y == h - 1 else 0)
        if width is not None:
            room = min(room, width)
        if room <= 0:
            return 0
        text = str(text)[:room]
        try:
            self.scr.addstr(y, x, text, self.a(style))
        except self.c.error:
            pass
        return len(text)

    def segments(self, y, x, parts, width):
        """Draws [(text, style)] left to right within width."""
        used = 0
        for text, style in parts:
            if used >= width:
                break
            used += self.put(y, x + used, text, style, width - used)
        return used

    def fill(self, y, x, w, style):
        self.put(y, x, " " * w, style, w)

    def bar(self, y, x, width, fractions):
        """fractions: [(fraction, style)] drawn as one stacked bar."""
        used = 0
        for frac, style in fractions:
            n = int(round(frac * width))
            n = min(n, width - used)
            if n > 0:
                self.put(y, x + used, SYM["bar_full"] * n, style)
                used += n
        if used < width:
            self.put(y, x + used, SYM["bar_empty"] * (width - used), "dim")

    # ---------------------------------------------------------- frame
    SIDEBAR = 20

    def draw(self):
        scr = self.scr
        scr.erase()
        h, w = scr.getmaxyx()
        if h < 16 or w < 72:
            self.put(0, 0, f"Terminal too small ({w}x{h}); need at least 72x16.", "red")
            self.put(1, 0, "Resize the window, or press q to quit.")
            return
        self._draw_header(w)
        self._draw_sidebar(h)
        x, width = self.SIDEBAR + 1, w - self.SIDEBAR - 2
        if self.pager is not None:
            self._draw_pager(2, x, h - 4, width)
        else:
            self.put(2, x, self.current.name, ("bold", "cyan"))
            self.current.draw(4, x, h - 6, width)
        self._draw_footer(h, w)

    def _draw_header(self, w):
        self.fill(0, 0, w, "header")
        parts = [(" B# Test Console ", "header")]
        commit, dirty = _GIT
        if commit:
            parts.append((f"│ {commit}{'*' if dirty else ''} ", "header"))
        if self.run is not None and self.run.ended is None:
            st = self.run.state
            pct = int(100 * st.done / st.total) if st.total else 0
            parts.append((f"│ running {self.run.label}: {st.done}/{st.total or '?'} ({pct}%) ", "header"))
        else:
            last = history.latest(REPORTS)
            if last:
                t = last["tests"]
                parts.append((f"│ last run {time_ago(last['time'])}: {SYM['passed']}{t['passed']} "
                              f"{SYM['failed']}{t['failed'] + t['error']} "
                              f"{SYM['xfailed']}{t['xfailed']} ", "header"))
        self.segments(0, 0, parts, w)

    def _draw_sidebar(self, h):
        for i, s in enumerate(self.screens):
            if s.key == "":
                continue
            y = 2 + i
            selected = s is self.current and self.pager is None
            label = f" {s.key}  {s.name}"
            if isinstance(s, ProgressScreen) and self.run is not None and self.run.ended is None:
                label += " ●"
            style = "sel" if selected else None
            self.put(y, 0, label.ljust(self.SIDEBAR - 1), style, self.SIDEBAR - 1)
        for y in range(1, h - 1):
            self.put(y, self.SIDEBAR - 1, "│" if UNI else "|", "dim")

    def _draw_footer(self, h, w):
        self.fill(h - 1, 0, w, "rev")
        hints = self.current.hints if self.pager is None else \
            [("↑↓/PgUp/PgDn" if UNI else "up/down", "scroll"), ("q/Esc", "close")]
        parts = []
        extra = [("1-9", "screens"), ("q", "back"), ("Q", "quit")]
        if isinstance(self.current, DashboardScreen):
            extra = [("1-9", "screens"), ("q", "quit")]
        for key, text in hints + (extra if self.pager is None else []):
            parts += [(f" {key} ", ("rev", "bold")), (f"{text} ", "rev")]
        used = self.segments(h - 1, 0, parts, w)
        msg, style = self.status
        if msg and used < w - 10:
            self.put(h - 2, self.SIDEBAR + 1, msg[: w - self.SIDEBAR - 2], style or "dim")

    def _draw_pager(self, y, x, h, w):
        p = self.pager
        self.put(y, x, p.title, ("bold", "cyan"), w)
        body_h = h - 2
        p.top = max(0, min(p.top, max(0, len(p.lines) - body_h)))
        for i, (text, style) in enumerate(p.lines[p.top:p.top + body_h]):
            self.put(y + 2 + i, x, text, style, w)
        if len(p.lines) > body_h:
            self.put(y, x + w - 22, f"lines {p.top + 1}-{min(len(p.lines), p.top + body_h)}/{len(p.lines)}", "dim")

    # ---------------------------------------------------------- input helpers
    def show_pager(self, title, lines):
        self.pager = Pager(title, [(l, None) if isinstance(l, str) else l for l in lines])

    def prompt(self, question, default=""):
        c = self.c
        h, w = self.scr.getmaxyx()
        text = default
        self.scr.timeout(-1)
        c.curs_set(1)
        try:
            while True:
                self.fill(h - 2, 0, w, "rev")
                label = f" {question} "
                self.put(h - 2, 0, label + text, "rev")
                try:
                    self.scr.move(h - 2, min(w - 2, len(label) + len(text)))
                except c.error:
                    pass
                ch = self.scr.get_wch()
                if ch in ("\n", "\r", c.KEY_ENTER):
                    return text
                if ch == "\x1b":
                    return None
                if ch in (c.KEY_BACKSPACE, "\x7f", "\b", 263):
                    text = text[:-1]
                elif isinstance(ch, str) and ch.isprintable():
                    text += ch
        finally:
            c.curs_set(0)
            self.scr.timeout(self.TICK_MS)

    def confirm(self, question):
        answer = self.prompt(f"{question} [y/N]:")
        return answer is not None and answer.strip().lower() in ("y", "yes")

    def set_status(self, text, style="dim"):
        self.status = (text, style)

    # ---------------------------------------------------------- runs
    def start_run(self, run):
        if self.run is not None and self.run.ended is None:
            self.set_status("A run is already in progress (c on the Progress screen cancels it).", "yellow")
            return
        self.run = run.start()
        self.switch(self.screen_of(ProgressScreen))
        self.set_status(f"Started: {run.label}", "cyan")

    def screen_of(self, cls):
        return next(s for s in self.screens if isinstance(s, cls))

    def switch(self, screen):
        self.pager = None
        self.current = screen
        screen.on_show()

    def tick(self):
        if self.run is not None and self.run.ended is None:
            if not self.run.poll():
                st = self.run.state
                c = st.counts()
                bad = c["failed"] + c["error"] + c["xpassed"]
                if self.run.kind == "command":
                    self.set_status(f"Finished: {self.run.label} (exit {self.run.returncode})",
                                    "green" if self.run.returncode == 0 else "red")
                    self.screen_of(BenchScreen).reload()
                elif self.run.cancelled:
                    self.set_status("Run cancelled. Partial results were recorded.", "yellow")
                elif bad:
                    self.set_status(f"Run finished with {bad} failing test(s). Press 4 for results.", "red")
                else:
                    self.set_status(f"Run passed: {c['passed']} passed, {c['xfailed']} known defects.",
                                    "green")
                if self.run.kind == "pytest" and st.run_id:
                    results = self.screen_of(ResultsScreen)
                    results.run_id = st.run_id
                    for s in self.screens:
                        if hasattr(s, "reload"):
                            s.reload()

    def loop(self):
        c = self.c
        while not self.quit:
            self.tick()
            self.draw()
            self.scr.refresh()
            try:
                key = self.scr.getch()
            except KeyboardInterrupt:
                key = ord("Q")
            if key == -1 or key == c.KEY_RESIZE:
                continue
            self.handle(key)
        if self.run is not None and self.run.ended is None:
            self.run.cancel()
            deadline = time.time() + 10
            while self.run.poll() and time.time() < deadline:
                time.sleep(0.1)
            self.run.kill()
        return 0

    def handle(self, key):
        c = self.c
        if self.pager is not None:
            p = self.pager
            h = self.scr.getmaxyx()[0] - 6
            if key in (ord("q"), 27, c.KEY_LEFT, ord("h")):
                self.pager = None
            elif key in (c.KEY_DOWN, ord("j")):
                p.top += 1
            elif key in (c.KEY_UP, ord("k")):
                p.top = max(0, p.top - 1)
            elif key in (c.KEY_NPAGE, ord(" ")):
                p.top += h
            elif key == c.KEY_PPAGE:
                p.top = max(0, p.top - h)
            elif key in (c.KEY_HOME, ord("g")):
                p.top = 0
            elif key in (c.KEY_END, ord("G")):
                p.top = len(p.lines)
            return
        if self.current.handle(key):
            return
        if key in (ord("q"), 27) and not isinstance(self.current, DashboardScreen):
            self.switch(self.screens[0])  # q / Esc = back
        elif key in (ord("Q"), ord("q")):
            if self.run is not None and self.run.ended is None:
                if not self.confirm("A run is in progress. Cancel it and quit?"):
                    return
            self.quit = True
        elif key == ord("?"):
            self.switch(self.screen_of(HelpScreen))
        elif key == ord("\t"):
            visible = [s for s in self.screens if s.key]
            self.switch(visible[(visible.index(self.current) + 1) % len(visible)])
        elif key == c.KEY_BTAB:
            visible = [s for s in self.screens if s.key]
            self.switch(visible[(visible.index(self.current) - 1) % len(visible)])
        else:
            for s in self.screens:
                if s.key and key == ord(s.key):
                    self.switch(s)
                    return


_GIT = (None, None)


# ---------------------------------------------------------------- screens


class DashboardScreen(Screen):
    name, key = "Dashboard", "1"
    hints = [("a", "run all"), ("f", "rerun failures"), ("c", "run with coverage"),
             ("r", "pick suites")]

    def on_show(self):
        self.reload()

    def reload(self):
        self.runs = history.load_runs(REPORTS)
        self.summary = load_report("summary.json")
        self.features = load_report("feature_coverage.json")

    def draw(self, y, x, h, w):
        app = self.app
        last = self.runs[-1] if self.runs else None
        if last is None:
            app.put(y, x, "No runs recorded yet.", "yellow")
            app.put(y + 2, x, "Press  a  to run the whole suite, or  r  to pick suites.")
            return
        t = last["tests"]
        status = run_status(last)
        badge = (" PASSED ", ("green", "rev", "bold")) if status == "passed" else \
            (" FAILED ", ("red", "rev", "bold"))
        app.segments(y, x, [badge, (f"  {last.get('label') or last['selection']}", "bold"),
                            (f"   {time_ago(last['time'])} · {fmt_duration(last.get('duration_seconds'))}", "dim")], w)
        app.segments(y + 2, x, [
            (f"{SYM['passed']} {t['passed']} passed   ", "green"),
            (f"{SYM['failed']} {t['failed']} failed   ", "red" if t["failed"] else "dim"),
            (f"! {t['error']} errors   ", "red" if t["error"] else "dim"),
            (f"{SYM['skipped']} {t['skipped']} skipped   ", "yellow" if t["skipped"] else "dim"),
            (f"{SYM['xfailed']} {t['xfailed']} known defects   ", "magenta"),
            (f"{SYM['xpassed']} {t['xpassed']} xpassed", "red" if t["xpassed"] else "dim")], w)
        total = max(1, t["total"])
        app.bar(y + 3, x, min(60, w), [(t["passed"] / total, "green"),
                                       ((t["failed"] + t["error"] + t["xpassed"]) / total, "red"),
                                       (t["skipped"] / total, "yellow"),
                                       (t["xfailed"] / total, "magenta")])
        row = y + 5
        if last.get("code_coverage") is not None:
            app.put(row, x, f"Implementation line coverage: {last['code_coverage']}%")
            row += 1
        if self.features and row < y + h - 8:
            counts = {}
            for f in self.features:
                counts[f["classification"]] = counts.get(f["classification"], 0) + 1
            label = (self.summary or {}).get("label") or (self.summary or {}).get("selection", "")
            app.segments(row + 1, x, [(f"Features ({len(self.features)} inventoried) ", "bold"),
                                      (f"from last report: {label}", "dim")], w)
            n = len(self.features)
            app.bar(row + 2, x, min(60, w), [(counts.get(cl, 0) / n, CLASS_STYLE[cl] if CLASS_STYLE[cl] != "dim" else "blue")
                                             for cl in CLASSES])
            legend = []
            for cl in CLASSES:
                if counts.get(cl):
                    st = CLASS_STYLE[cl] if CLASS_STYLE[cl] != "dim" else "blue"
                    legend += [(SYM["bar_full"] + " ", st), (f"{cl} {counts[cl]}   ", None)]
            app.segments(row + 3, x, legend, w)
            row += 5
        if len(self.runs) > 1 and row < y + h - 4:
            recent = self.runs[-min(len(self.runs), max(10, w - 22)):]
            marks = [(SYM["passed"] if run_status(r) == "passed" else SYM["failed"],
                      "green" if run_status(r) == "passed" else "red") for r in recent]
            app.put(row + 1, x, f"History ({len(self.runs)} runs)", "bold")
            app.segments(row + 2, x, [("results   ", "dim")] + marks, w)
            fails = [r["tests"]["failed"] + r["tests"]["error"] for r in recent]
            durs = [r.get("duration_seconds") or 0 for r in recent]
            app.segments(row + 3, x, [("failures  ", "dim"), (sparkline(fails), "red")], w)
            app.segments(row + 4, x, [("duration  ", "dim"), (sparkline(durs), "cyan")], w)

    def handle(self, key):
        app = self.app
        if key == ord("a"):
            app.start_run(make_run("suites: all"))
        elif key == ord("c"):
            app.start_run(make_run("suites: all +coverage", coverage=True))
        elif key == ord("r"):
            app.switch(app.screen_of(RunScreen))
        elif key == ord("f"):
            last = self.runs[-1] if self.runs else None
            ids = last.get("failed", []) if last else []
            if not ids:
                app.set_status("The last run had no failures to rerun.", "green")
            else:
                app.start_run(make_run(f"rerun failures of {last['id']}", ids=ids))
        else:
            return False
        return True


class RunScreen(Screen):
    name, key = "Run tests", "2"
    hints = [("Space", "toggle"), ("Enter", "run/edit"), ("a", "all"), ("n", "none"),
             ("r", "run selected")]
    PREFS = CONSOLE_DIR / "prefs.json"

    def __init__(self, app):
        super().__init__(app)
        self.view = ListView()
        self.selected = set()
        self.slow = self.coverage = self.failfast = False
        self.shuffle = None
        self.keyword = ""
        self._load_prefs()

    def _load_prefs(self):
        try:
            prefs = json.loads(self.PREFS.read_text())
        except (OSError, json.JSONDecodeError):
            return
        self.selected = {s for s in prefs.get("suites", []) if s in runner.PICKABLE}
        self.slow = bool(prefs.get("slow"))
        self.coverage = bool(prefs.get("coverage"))
        self.failfast = bool(prefs.get("failfast"))
        self.keyword = prefs.get("keyword", "")

    def _save_prefs(self):
        CONSOLE_DIR.mkdir(parents=True, exist_ok=True)
        self.PREFS.write_text(json.dumps({"suites": sorted(self.selected), "slow": self.slow,
                                          "coverage": self.coverage, "failfast": self.failfast,
                                          "keyword": self.keyword}))

    def rows(self):
        rows = [("suite", s) for s in runner.PICKABLE]
        rows += [("sep", None), ("opt", "slow"), ("opt", "coverage"), ("opt", "shuffle"),
                 ("opt", "failfast"), ("opt", "keyword"), ("sep", None),
                 ("action", "selected"), ("action", "all")]
        return rows

    def draw(self, y, x, h, w):
        app = self.app
        rows = self.rows()
        self.view.clamp(len(rows), h)
        while rows[self.view.sel][0] == "sep":
            self.view.sel += 1
        for i, (kind, val) in enumerate(rows[self.view.top:self.view.top + h]):
            idx = self.view.top + i
            sel = idx == self.view.sel
            base = "sel" if sel else None
            if kind == "suite":
                box = SYM["check_on"] if val in self.selected else SYM["check_off"]
                app.segments(y + i, x, [(f"{box} ", ("green" if val in self.selected else None) if not sel else base),
                                        (f"{val:<13}", ("bold",) if not sel else base),
                                        (runner.SUITES[val][0], "dim" if not sel else base)], w)
            elif kind == "opt":
                text = {
                    "slow": f"{self._box(self.slow)} include slow tests",
                    "coverage": f"{self._box(self.coverage)} measure line coverage",
                    "shuffle": f"{self._box(self.shuffle is not None)} shuffle order"
                               + (f" (seed {self.shuffle})" if self.shuffle is not None else ""),
                    "failfast": f"{self._box(self.failfast)} stop at first failure",
                    "keyword": f"    -k filter: {self.keyword or '(none)'}",
                }[val]
                app.put(y + i, x, text, base or "cyan")
            elif kind == "action":
                label = (f"{SYM['arrow']} Run selected suites ({len(self.selected)})"
                         if val == "selected" else f"{SYM['arrow']} Run everything")
                app.put(y + i, x, label, base or ("green", "bold"))
            if sel and kind != "sep":
                app.put(y + i, x + w - 1, "◀" if UNI else "<", "cyan")

    @staticmethod
    def _box(on):
        return SYM["check_on"] if on else SYM["check_off"]

    def handle(self, key):
        c = self.app.c
        rows = self.rows()
        before = self.view.sel
        h = self.app.scr.getmaxyx()[0] - 6
        if self.view.handle(key, len(rows), h, c):
            step = 1 if self.view.sel >= before else -1
            while rows[self.view.sel][0] == "sep":
                self.view.sel = max(0, min(len(rows) - 1, self.view.sel + step))
            return True
        kind, val = rows[self.view.sel]
        if key == ord(" "):
            self._toggle(kind, val)
        elif key in (10, 13, c.KEY_ENTER):
            if kind == "action":
                self._run(val)
            else:
                self._toggle(kind, val)
        elif key == ord("a"):
            self.selected = set(runner.PICKABLE)
        elif key == ord("n"):
            self.selected = set()
        elif key == ord("r"):
            self._run("selected")
        else:
            return False
        self._save_prefs()
        return True

    def _toggle(self, kind, val):
        if kind == "suite":
            self.selected ^= {val}
        elif kind == "opt":
            if val == "keyword":
                answer = self.app.prompt("-k expression (empty clears):", self.keyword)
                if answer is not None:
                    self.keyword = answer.strip()
            elif val == "shuffle":
                if self.shuffle is None:
                    answer = self.app.prompt("shuffle seed:", str(int(time.time()) % 10000))
                    if answer and answer.strip().isdigit():
                        self.shuffle = int(answer.strip())
                else:
                    self.shuffle = None
            else:
                setattr(self, val, not getattr(self, val))

    def _run(self, which):
        names = [] if which == "all" else [s for s in runner.PICKABLE if s in self.selected]
        if which == "selected" and not names:
            self.app.set_status("Select at least one suite (Space), or choose 'Run everything'.", "yellow")
            return
        label = "suites: " + (", ".join(names) if names else "all")
        for flag, text in ((self.slow, " +slow"), (self.coverage, " +coverage"),
                           (self.failfast, " -x")):
            if flag:
                label += text
        if self.keyword:
            label += f" -k {self.keyword}"
        if self.shuffle is not None:
            label += f" shuffle={self.shuffle}"
        self.app.start_run(make_run(label, names=names, slow=self.slow, coverage=self.coverage,
                                    shuffle=self.shuffle, keyword=self.keyword or None,
                                    failfast=self.failfast))


class ProgressScreen(Screen):
    name, key = "Progress", "3"
    hints = [("c", "cancel run"), ("l", "toggle log"), ("Enter", "results")]

    def __init__(self, app):
        super().__init__(app)
        self.show_log = False

    def draw(self, y, x, h, w):
        app = self.app
        run = app.run
        if run is None:
            app.put(y, x, "No run yet. Start one from the Dashboard (a) or Run tests (2).", "dim")
            return
        st = run.state
        c = st.counts()
        state = ("running", "cyan") if run.ended is None else \
            ("cancelled", "yellow") if run.cancelled else \
            ("failed", "red") if (c["failed"] + c["error"] + c["xpassed"]) or run.returncode not in (0, None) \
            else ("passed", "green")
        app.segments(y, x, [(f" {state[0].upper()} ", (state[1], "rev", "bold")),
                            (f"  {run.label}", "bold")], w)
        if run.kind == "command" or self.show_log:
            app.put(y + 2, x, f"elapsed {fmt_duration(run.elapsed)} · log: {run.log_path}", "dim")
            for i, line in enumerate(run.log_tail(h - 4)):
                app.put(y + 4 + i, x, line, None, w)
            return
        total = st.total or 0
        frac = st.done / total if total else 0.0
        bad = c["failed"] + c["error"] + c["xpassed"]
        bar_w = min(60, w - 16)
        app.bar(y + 2, x, bar_w, [(frac, "red" if bad else "green")])
        app.put(y + 2, x + bar_w + 2, f"{st.done}/{total or '?'} {int(frac * 100)}%", "bold")
        eta = run.eta()
        app.segments(y + 3, x, [
            (f"{SYM['passed']} {c['passed']}  ", "green"),
            (f"{SYM['failed']} {c['failed'] + c['error']}  ", "red" if c["failed"] + c["error"] else "dim"),
            (f"{SYM['skipped']} {c['skipped']}  ", "yellow" if c["skipped"] else "dim"),
            (f"{SYM['xfailed']} {c['xfailed']}  ", "magenta"),
            (f"{SYM['xpassed']} {c['xpassed']}   ", "red" if c["xpassed"] else "dim"),
            (f"elapsed {fmt_duration(run.elapsed)}" + (f" · eta {fmt_duration(eta)}" if eta else ""), "dim")], w)
        if run.ended is None and st.current:
            app.put(y + 4, x, f"{SYM['arrow']} {st.current}", "cyan", w)
        failures = st.failures()
        row = y + 6
        if failures:
            app.put(row, x, f"Failures ({len(failures)})", ("bold", "red"))
            for f in failures[: max(0, min(len(failures), (h - 8) // 2))]:
                row += 1
                app.put(row, x, f"{OUTCOME_LABEL[f['outcome']]:<5} {f['id']}", "red", w)
            row += 2
        app.put(row, x, "Recent", "bold")
        recent = st.order[-max(0, y + h - row - 1):]
        for i, nodeid in enumerate(recent):
            r = st.results[nodeid]
            app.segments(row + 1 + i, x, [(f"{SYM[r['outcome']]} ", OUTCOME_STYLE[r["outcome"]]),
                                          (nodeid, "dim")], w)
        if run.ended is None and st.total is None:
            app.put(y + 4, x, "collecting tests...", "dim")

    def handle(self, key):
        app = self.app
        run = app.run
        if key == ord("c") and run is not None and run.ended is None:
            if app.confirm("Cancel the running tests?"):
                run.cancel()
                app.set_status("Cancelling... pytest will finish its reports.", "yellow")
            return True
        if key == ord("l"):
            self.show_log = not self.show_log
            return True
        if key in (10, 13, app.c.KEY_ENTER) and run is not None and run.ended is not None:
            app.switch(app.screen_of(ResultsScreen))
            return True
        return False


class ResultsScreen(Screen):
    name, key = "Results", "4"
    hints = [("Enter", "details"), ("f", "filter"), ("r", "rerun failing"), ("d", "diff vs previous")]
    FILTERS = ["failing", "all", "skipped", "known defects", "slowest"]

    def __init__(self, app):
        super().__init__(app)
        self.view = ListView()
        self.run_id = None
        self.filter = "failing"
        self.detail = None
        self.rows_cache = []

    def on_show(self):
        self.reload()

    def reload(self):
        entry = _resolve_run(self.run_id)
        self.entry = entry
        self.detail = history.load_detail(entry["id"], REPORTS) if entry else None
        self._build()

    def _build(self):
        results = (self.detail or {}).get("results", {})
        items = sorted(results.items())
        if self.filter == "failing":
            items = [i for i in items if i[1]["outcome"] in FAILING]
        elif self.filter == "skipped":
            items = [i for i in items if i[1]["outcome"] == "skipped"]
        elif self.filter == "known defects":
            items = [i for i in items if i[1]["outcome"] == "xfailed"]
        elif self.filter == "slowest":
            items = sorted(items, key=lambda i: -i[1].get("duration", 0))[:100]
        self.rows_cache = items

    def draw(self, y, x, h, w):
        app = self.app
        if not self.entry:
            app.put(y, x, "No recorded runs yet.", "dim")
            return
        e = self.entry
        t = e["tests"]
        app.segments(y, x, [(f"{e['id']}  ", "bold"), (f"{e.get('label') or e['selection']}  ", None),
                            (time_ago(e["time"]), "dim")], w)
        app.segments(y + 1, x, [(f"{SYM['passed']}{t['passed']} ", "green"),
                                (f"{SYM['failed']}{t['failed'] + t['error']} ", "red"),
                                (f"{SYM['skipped']}{t['skipped']} ", "yellow"),
                                (f"{SYM['xfailed']}{t['xfailed']} ", "magenta"),
                                (f"   filter: {self.filter} ({len(self.rows_cache)})", "cyan")], w)
        body = h - 3
        self.view.clamp(len(self.rows_cache), body)
        if not self.rows_cache:
            app.put(y + 3, x, "Nothing here" + (" — no failing tests." if self.filter == "failing" else "."),
                    "green" if self.filter == "failing" else "dim")
            return
        for i, (nodeid, r) in enumerate(self.rows_cache[self.view.top:self.view.top + body]):
            idx = self.view.top + i
            sel = idx == self.view.sel
            out = r["outcome"]
            dur = f"{r.get('duration', 0):7.3f}s"
            app.segments(y + 3 + i, x, [(f"{OUTCOME_LABEL[out]:<6}", "sel" if sel else OUTCOME_STYLE[out]),
                                        (f"{dur} ", "sel" if sel else "dim"),
                                        (nodeid.ljust(w), "sel" if sel else None)], w)

    def handle(self, key):
        app = self.app
        c = app.c
        h = app.scr.getmaxyx()[0] - 9
        if self.view.handle(key, len(self.rows_cache), h, c):
            return True
        if key == ord("f"):
            self.filter = self.FILTERS[(self.FILTERS.index(self.filter) + 1) % len(self.FILTERS)]
            self.view = ListView()
            self._build()
        elif key in (10, 13, c.KEY_ENTER) and self.rows_cache:
            nodeid, r = self.rows_cache[self.view.sel]
            failure = (self.detail or {}).get("failures", {}).get(nodeid)
            lines = [(f"outcome: {r['outcome']}   duration: {r.get('duration', 0):.4f}s",
                      OUTCOME_STYLE[r["outcome"]]), ("", None)]
            if failure:
                lines += [(l, "red" if l.startswith("E ") else None)
                          for l in failure.get("text", "").splitlines()]
            else:
                lines.append(("No failure output recorded for this test.", "dim"))
            app.show_pager(nodeid, lines)
        elif key == ord("r") and self.entry:
            ids = [n for n, r in (self.detail or {}).get("results", {}).items()
                   if r["outcome"] in FAILING]
            if ids:
                app.start_run(make_run(f"rerun failures of {self.entry['id']}", ids=ids))
            else:
                app.set_status("This run has no failing tests.", "green")
        elif key == ord("d") and self.entry:
            app.show_pager(f"Run {self.entry['id']}", run_detail_lines(self.entry))
        else:
            return False
        return True


class FeaturesScreen(Screen):
    name, key = "Features", "5"
    hints = [("Enter", "tests"), ("f", "filter class"), ("r", "run feature's tests")]

    def __init__(self, app):
        super().__init__(app)
        self.view = ListView()
        self.filter = None

    def on_show(self):
        self.reload()

    def reload(self):
        self.all_rows = feature_rows()
        self.rows = [r for r in self.all_rows if self.filter is None or r["classification"] == self.filter]

    def draw(self, y, x, h, w):
        app = self.app
        app.put(y, x, f"filter: {self.filter or 'all'} ({len(self.rows)}/{len(self.all_rows)})", "cyan")
        body = h - 2
        self.view.clamp(len(self.rows), body)
        for i, r in enumerate(self.rows[self.view.top:self.view.top + body]):
            sel = self.view.top + i == self.view.sel
            c = r.get("counts", {})
            st = CLASS_STYLE.get(r["classification"], "dim")
            app.segments(y + 2 + i, x, [
                (f"{r['id']:<18}", "sel" if sel else "bold"),
                (f"{r['classification']:<17}", "sel" if sel else st),
                (f"{c.get('passed', 0):>4} {c.get('failed', 0) + c.get('error', 0):>3} "
                 f"{c.get('xfailed', 0):>3}  ", "sel" if sel else "dim"),
                (r["title"].ljust(w), "sel" if sel else None)], w)

    def handle(self, key):
        app = self.app
        c = app.c
        if self.view.handle(key, len(self.rows), app.scr.getmaxyx()[0] - 8, c):
            return True
        if key == ord("f"):
            options = [None] + [cl for cl in CLASSES if any(r["classification"] == cl for r in self.all_rows)]
            self.filter = options[(options.index(self.filter) + 1) % len(options)] \
                if self.filter in options else None
            self.view = ListView()
            self.reload()
        elif key in (10, 13, c.KEY_ENTER) and self.rows:
            r = self.rows[self.view.sel]
            results = test_results()
            lines = [(r["title"], "bold"), (f"implementation: {r['where']}", None),
                     (f"status: {r['status']}   classification: {r['classification']}",
                      CLASS_STYLE.get(r["classification"])),
                     (f"known defects: {', '.join(r['defects'])}" if r.get("defects") else "", "magenta"),
                     ("", None), ("Tests:", "bold")]
            for nodeid in tests_for_feature(r["id"]):
                out = results.get(nodeid, {}).get("outcome")
                lines.append((f"  {OUTCOME_LABEL.get(out, ' -  '):<6}{nodeid}", OUTCOME_STYLE.get(out, "dim")))
            app.show_pager(r["id"], lines)
        elif key == ord("r") and self.rows:
            fid = self.rows[self.view.sel]["id"]
            ids = tests_for_feature(fid)
            if ids:
                app.start_run(make_run(f"feature {fid}", ids=ids))
            else:
                app.set_status("No tests are tagged with this feature.", "yellow")
        else:
            return False
        return True


class DefectsScreen(Screen):
    name, key = "Defects", "6"
    hints = [("Enter", "details"), ("r", "run reproductions")]

    def __init__(self, app):
        super().__init__(app)
        self.view = ListView()
        self.ids = list(KNOWN_DEFECTS)

    def draw(self, y, x, h, w):
        app = self.app
        if not self.ids:
            self.app.segments(y, x, [("No known defects.", "dim")], w)
            return
        results = test_results()
        self.view.clamp(len(self.ids), h // 3)
        row = y
        for i, did in enumerate(self.ids):
            d = KNOWN_DEFECTS[did]
            sel = i == self.view.sel
            tests = tests_for_defect(did)
            states = {results[t]["outcome"] for t in tests if t in results}
            state, st = (("may be fixed: reproduction passed", "green") if states & {"xpassed", "failed"}
                         else ("reproduced", "magenta") if states == {"xfailed"} else ("not run yet", "dim"))
            app.segments(row, x, [(f"{did} ", "sel" if sel else ("bold", "magenta")),
                                  (d["title"].ljust(w), "sel" if sel else "bold")], w)
            app.segments(row + 1, x, [(f"     {d['class']} · {len(tests)} test(s) · ", "dim"), (state, st)], w)
            row += 3
            if row > y + h - 2:
                break

    def handle(self, key):
        app = self.app
        c = app.c
        if not self.ids:
            return False
        if self.view.handle(key, len(self.ids), len(self.ids), c):
            return True
        did = self.ids[self.view.sel]
        d = KNOWN_DEFECTS[did]
        if key in (10, 13, c.KEY_ENTER):
            results = test_results()
            lines = [(d["title"], "bold"), ("", None), (f"classification: {d['class']}", None),
                     (f"where:    {d['where']}", None), (f"expected: {d['expected']}", "green"),
                     (f"actual:   {d['actual']}", "red"), (f"features: {', '.join(d['features'])}", None),
                     ("", None), ("Reproductions (strict xfail: they must fail until fixed):", "bold")]
            for nodeid in tests_for_defect(did):
                out = results.get(nodeid, {}).get("outcome")
                lines.append((f"  {OUTCOME_LABEL.get(out, ' -  '):<6}{nodeid}", OUTCOME_STYLE.get(out, "dim")))
            app.show_pager(did, lines)
        elif key == ord("r"):
            ids = tests_for_defect(did)
            if ids:
                app.start_run(make_run(f"defect {did}", ids=ids))
            else:
                app.set_status("This defect has no reproduction tests.", "yellow")
        else:
            return False
        return True


class HistoryScreen(Screen):
    name, key = "History", "7"
    hints = [("Enter", "open in Results"), ("d", "details/diff"), ("x", "delete"), ("C", "clear all")]

    def __init__(self, app):
        super().__init__(app)
        self.view = ListView()

    def on_show(self):
        self.reload()

    def reload(self):
        self.runs = history.load_runs(REPORTS)[::-1]

    def draw(self, y, x, h, w):
        app = self.app
        if not self.runs:
            app.put(y, x, "No runs recorded yet.", "dim")
            return
        fails = [r["tests"]["failed"] + r["tests"]["error"] for r in self.runs[::-1]]
        durs = [r.get("duration_seconds") or 0 for r in self.runs[::-1]]
        app.segments(y, x, [("failures ", "dim"), (sparkline(fails, 40), "red"),
                            ("   duration ", "dim"), (sparkline(durs, 40), "cyan")], w)
        app.put(y + 2, x, f"   {'run':<17} {'when':>8} {'pass':>5} {'fail':>5} {'xfail':>5} "
                          f"{'time':>7} {'cov':>6}  {'commit':<9} selection", "bold", w)
        body = h - 4
        self.view.clamp(len(self.runs), body)
        for i, r in enumerate(self.runs[self.view.top:self.view.top + body]):
            sel = self.view.top + i == self.view.sel
            t = r["tests"]
            status = run_status(r)
            cov = f"{r['code_coverage']}%" if r.get("code_coverage") is not None else "-"
            commit = (r.get("commit") or "-") + ("*" if r.get("dirty") else "")
            text = (f"{r['id']:<17} {time_ago(r['time']):>8} {t['passed']:>5} "
                    f"{t['failed'] + t['error']:>5} {t['xfailed']:>5} "
                    f"{fmt_duration(r.get('duration_seconds')):>7} {cov:>6}  {commit:<9} "
                    f"{r.get('label') or r['selection']}")
            app.segments(y + 3 + i, x, [(f" {SYM['passed'] if status == 'passed' else SYM['failed']} ",
                                         "sel" if sel else ("green" if status == "passed" else "red")),
                                        (text.ljust(w), "sel" if sel else None)], w)

    def handle(self, key):
        app = self.app
        c = app.c
        if self.view.handle(key, len(self.runs), app.scr.getmaxyx()[0] - 10, c):
            return True
        if not self.runs:
            return False
        r = self.runs[self.view.sel]
        if key in (10, 13, c.KEY_ENTER):
            results = app.screen_of(ResultsScreen)
            results.run_id = r["id"]
            results.filter = "failing" if r["failed"] else "all"
            app.switch(results)
        elif key == ord("d"):
            app.show_pager(f"Run {r['id']}", run_detail_lines(r))
        elif key == ord("x"):
            if app.confirm(f"Delete run {r['id']} from history?"):
                history.delete(r["id"], REPORTS)
                self.reload()
                app.set_status(f"Deleted {r['id']}.", "yellow")
        elif key == ord("C"):
            if app.confirm(f"Delete ALL {len(self.runs)} recorded runs?"):
                n = history.clear(REPORTS)
                self.reload()
                app.set_status(f"Deleted {n} runs.", "yellow")
        else:
            return False
        return True


class CoverageScreen(Screen):
    name, key = "Coverage", "8"
    hints = [("Enter", "missing lines"), ("r", "run with coverage")]

    def __init__(self, app):
        super().__init__(app)
        self.view = ListView()

    def on_show(self):
        self.reload()

    def reload(self):
        self.data = load_report("code_coverage.json")

    def draw(self, y, x, h, w):
        app = self.app
        if not self.data:
            app.put(y, x, "No coverage data yet. Press  r  to run everything with line coverage.", "dim")
            return
        d = self.data
        app.put(y, x, f"Implementation line coverage: {d['percent']}%  "
                      f"({d['covered_lines']}/{d['executable_lines']} lines, in-process only)", "bold")
        files = d["files"]
        self.view.clamp(len(files), h - 2)
        for i, f in enumerate(files[self.view.top:self.view.top + h - 2]):
            sel = self.view.top + i == self.view.sel
            style = "green" if f["percent"] >= 85 else "yellow" if f["percent"] >= 60 else "red"
            bar_w = 24
            app.bar(y + 2 + i, x, bar_w, [(f["percent"] / 100, style)])
            app.put(y + 2 + i, x + bar_w + 1, f"{f['percent']:5.1f}%  {f['covered']:>5}/{f['executable']:<5} "
                                              f"{f['file']}", "sel" if sel else None, w - bar_w - 1)

    def handle(self, key):
        app = self.app
        c = app.c
        if key == ord("r"):
            app.start_run(make_run("suites: all +coverage", coverage=True))
            return True
        if not self.data:
            return False
        files = self.data["files"]
        if self.view.handle(key, len(files), app.scr.getmaxyx()[0] - 8, c):
            return True
        if key in (10, 13, c.KEY_ENTER):
            f = files[self.view.sel]
            text = compress_lines(f["missing"]) or "(fully covered)"
            import textwrap

            lines = [(f"{f['covered']}/{f['executable']} lines covered ({f['percent']}%)", "bold"),
                     ("", None), ("Lines never executed:", "bold")]
            lines += [(l, "yellow") for l in textwrap.wrap(text, 90)]
            app.show_pager(f["file"], lines)
            return True
        return False


class BenchScreen(Screen):
    name, key = "Benchmarks", "9"
    hints = [("r", "run quick benchmarks"), ("R", "full benchmarks")]

    def on_show(self):
        self.reload()

    def reload(self):
        self.data = load_report("benchmarks.json")

    def draw(self, y, x, h, w):
        app = self.app
        if not self.data:
            app.put(y, x, "No benchmark results yet. Press  r  for a quick run.", "dim")
            return
        d = self.data
        app.put(y, x, f"Python {d['python']} · median of {d['repeats']} run(s)", "dim", w)
        app.put(y + 2, x, f"{'workload':<26} {'median':>10} {'peak mem':>10}  {'vs base':>7}  throughput",
                "bold", w)
        results = list(d["results"].items())
        times = [r["median_s"] for _, r in results]
        top = max(times) if times else 1
        for i, (name, r) in enumerate(results[: h - 6]):
            mem = f"{r['peak_memory_bytes'] / 1e6:.1f}MB" if r.get("peak_memory_bytes") else "-"
            ratio = r.get("vs_baseline")
            ratio_style = None if ratio is None else ("red" if ratio > 1.1 else "green" if ratio < 0.9 else None)
            app.segments(y + 3 + i, x, [
                (f"{name:<26} {r['median_s'] * 1000:>8.1f}ms {mem:>10}  ", None),
                (f"{('x' + str(ratio)) if ratio else '-':>7}", ratio_style),
                (f"  {r.get('throughput', '')}", "dim")], w)
        rel = [(n, r["median_s"] / top) for n, r in results]
        row = y + 4 + len(results)
        if row + 2 < y + h:
            app.put(row, x, "relative time", "bold")
            for i, (n, frac) in enumerate(rel[: y + h - row - 2]):
                app.put(row + 1 + i, x, f"{n:<26}", "dim")
                app.bar(row + 1 + i, x + 27, min(40, w - 28), [(frac, "cyan")])

    def handle(self, key):
        if key == ord("r"):
            self.app.start_run(bench_run(("--quick",)))
        elif key == ord("R"):
            self.app.start_run(bench_run(()))
        else:
            return False
        return True


class HelpScreen(Screen):
    name, key = "Help", "?"

    def draw(self, y, x, h, w):
        lines = [
            ("Navigation", "bold"),
            ("  1-9 / ?    jump to a screen        Tab / Shift-Tab   next / previous screen", None),
            ("  ↑ ↓ j k    move      PgUp PgDn    page      g G   first / last", None),
            ("  Enter      open / run              q Esc            back (close view / to Dashboard)", None),
            ("  Q          quit from anywhere (q on the Dashboard); asks first if a run is active", None),
            ("", None),
            ("Running", "bold"),
            ("  Dashboard: a run all · c run all with coverage · f rerun last failures", None),
            ("  Run tests: Space toggles suites/options, Enter on a ▶ row starts the run;", None),
            ("             selections are remembered between sessions.", None),
            ("  Progress:  live bar, counts, ETA, current test; c cancels (reports are kept)", None),
            ("  Features/Defects: r runs exactly the tests of the selected item", None),
            ("", None),
            ("Reports", "bold"),
            ("  Results: f cycles failing / all / skipped / known defects / slowest; Enter shows", None),
            ("           the failure traceback; d compares with the previous run", None),
            ("  History: every run is recorded (Tests/reports/history); Enter opens it", None),
            ("", None),
            ("Command line (same features, scriptable):", "bold"),
            ("  python Tests/bstest.py run lexer parser --slow --coverage -k precision -x", "cyan"),
            ("  python Tests/bstest.py run --failed | --feature RUN.lists | --defect <ID>", "cyan"),
            ("  python Tests/bstest.py report | history | diff | failures | features | defects", "cyan"),
            ("  python Tests/bstest.py menu    (console without curses)", "cyan"),
        ]
        for i, (text, style) in enumerate(lines[:h]):
            self.app.put(y + i, x, text, style, w)


# =====================================================================
# entry point
# =====================================================================

def build_parser():
    p = argparse.ArgumentParser(prog="bstest", description="B# test console",
                                formatter_class=argparse.RawDescriptionHelpFormatter,
                                epilog="Without a command, opens the interactive console.")
    sub = p.add_subparsers(dest="command")
    sub.add_parser("tui", help="interactive console (curses)")
    sub.add_parser("menu", help="interactive console without curses")
    r = sub.add_parser("run", help="run tests with live progress")
    r.add_argument("suites", nargs="*", help="suite names (see `suites`); default: all")
    r.add_argument("--slow", action="store_true", help="include slow tests")
    r.add_argument("--coverage", action="store_true", help="measure line coverage")
    r.add_argument("--shuffle", type=int, metavar="SEED", help="random order")
    r.add_argument("-k", dest="keyword", metavar="EXPR", help="pytest -k expression")
    r.add_argument("-x", dest="failfast", action="store_true", help="stop at first failure")
    r.add_argument("--failed", nargs="?", const="", metavar="RUN_ID",
                   help="rerun the failing tests of the last (or given) run")
    r.add_argument("--feature", metavar="ID", help="run the tests of one feature")
    r.add_argument("--defect", metavar="ID", help="run the reproductions of one known defect")
    r.add_argument("--file", nargs="+", metavar="PATH", help="run test file(s)")
    sub.add_parser("suites", help="list suites")
    sub.add_parser("report", help="summary of the last report")
    f = sub.add_parser("features", help="feature coverage table")
    f.add_argument("--class", dest="cls", choices=CLASSES, help="only this classification")
    fe = sub.add_parser("feature", help="traceability for one feature")
    fe.add_argument("id")
    sub.add_parser("defects", help="known defects and their reproductions")
    fa = sub.add_parser("failures", help="failure output of a run")
    fa.add_argument("run", nargs="?", help="run id (prefix ok); default: last")
    h = sub.add_parser("history", help="recorded runs")
    h.add_argument("-n", type=int, default=20, help="how many runs to show")
    h.add_argument("--clear", action="store_true", help="delete all recorded runs")
    s = sub.add_parser("show", help="details of one run and its changes")
    s.add_argument("run", nargs="?")
    d = sub.add_parser("diff", help="compare two runs (default: last two)")
    d.add_argument("old", nargs="?")
    d.add_argument("new", nargs="?")
    sub.add_parser("coverage", help="implementation line coverage")
    b = sub.add_parser("bench", help="performance benchmarks (args go to benchmarks.py)")
    b.add_argument("rest", nargs=argparse.REMAINDER)
    return p


def main(argv=None):
    global _GIT
    args = build_parser().parse_args(argv)
    commands = {"run": cmd_run, "suites": cmd_suites, "report": cmd_report,
                "features": cmd_features, "feature": cmd_feature, "defects": cmd_defects,
                "failures": cmd_failures, "history": cmd_history, "show": cmd_show,
                "diff": cmd_diff, "coverage": cmd_coverage, "bench": cmd_bench}
    if args.command in commands:
        return commands[args.command](args)
    if args.command == "menu":
        return menu_main()
    interactive = sys.stdin.isatty() and sys.stdout.isatty()
    try:
        import curses  # noqa: F401
    except ImportError:
        curses = None
    if args.command == "tui" or (interactive and curses is not None):
        if curses is None:
            print("curses is not available here; using the menu console.")
            return menu_main()
        _GIT = history.git_info()
        return tui_main()
    return menu_main()


if __name__ == "__main__":
    sys.exit(main())
