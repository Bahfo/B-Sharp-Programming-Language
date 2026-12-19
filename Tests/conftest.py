"""
pytest plugin for the B# test framework.

* Suite markers are derived from the directory layout (see SUITES), so
  `-m lexer`, `-m regression`, `-m e2e` ... select a suite without any
  per-file boilerplate.
* `@pytest.mark.feature("ID", ...)` links a test to the feature inventory
  (utilities/feature_inventory.py). Unknown ids are a usage error.
* `@pytest.mark.defect("D00x")` marks a test that reproduces a known
  defect: it becomes a strict xfail (it must fail; if the bug is fixed the
  test XPASSes and fails the run, prompting removal of the marker).
* Every test gets a wall-clock timeout (default 60 s, override with
  `@pytest.mark.bsharp_timeout(seconds)` or --bsharp-timeout).
* At the end of a run, reports are written to Tests/reports/.
"""

from __future__ import annotations

import json
import os
import signal
import sys
import threading
import time
from pathlib import Path

import pytest

TESTS_ROOT = Path(__file__).resolve().parent
REPO_ROOT = TESTS_ROOT.parent
for p in (str(REPO_ROOT), str(TESTS_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

# Directory (relative to Tests/) -> markers applied to every test in it.
SUITES = {
    "unit/lexer": ("unit", "lexer"),
    "unit/parser": ("unit", "parser"),
    "unit/types": ("unit", "types"),
    "unit/semantic": ("unit", "semantic"),
    "unit/runtime": ("unit", "runtime"),
    "unit/builtins": ("unit", "builtins"),
    "unit/diagnostics": ("unit", "diagnostics"),
    "unit/compiler": ("unit", "compiler"),
    "unit/cli": ("unit", "cli"),
    "integration": ("integration",),
    "end_to_end": ("e2e",),
    "regression": ("regression",),
    "conformance": ("conformance",),
    "differential": ("differential",),
    "stress": ("stress",),
    "performance": ("benchmark",),
    "framework": ("framework",),
}

MARKER_HELP = {
    "unit": "unit tests of one subsystem",
    "lexer": "lexer suite",
    "parser": "parser and AST suite",
    "types": "type-system suite",
    "semantic": "semantic rules (scopes, names, const, enforce)",
    "runtime": "interpreter/runtime suite",
    "builtins": "builtin functions suite",
    "diagnostics": "error catalog and rendering suite",
    "compiler": "compiler/backend suite",
    "cli": "command-line interface suite",
    "integration": "subsystem integration tests",
    "e2e": "end-to-end programs through the CLI",
    "regression": "permanent reproductions of past defects",
    "conformance": "approved language rules and owner-confirmed behavior",
    "differential": "same program through different execution routes",
    "stress": "deep nesting, large programs, repetition",
    "framework": "self-tests of the test framework",
    "slow": "long-running; excluded by default",
    "benchmark": "performance measurements; excluded by default",
    "feature(*ids)": "links a test to feature inventory ids",
    "defect(id)": "reproduces a known defect (strict xfail)",
    "bsharp_timeout(seconds)": "per-test wall-clock timeout",
}


def pytest_addoption(parser):
    group = parser.getgroup("bsharp")
    group.addoption(
        "--bsharp-codecov",
        action="store_true",
        help="measure implementation line coverage (sys.monitoring)",
    )
    group.addoption(
        "--bsharp-timeout",
        type=float,
        default=60.0,
        help="default per-test timeout in seconds (0 disables)",
    )
    group.addoption(
        "--bsharp-reports",
        default=os.environ.get("BSHARP_TEST_REPORTS") or str(TESTS_ROOT / "reports"),
        help="directory for generated reports",
    )
    group.addoption(
        "--bsharp-shuffle",
        type=int,
        default=None,
        metavar="SEED",
        help="run tests in a random order (proves order independence)",
    )
    group.addoption(
        "--no-bsharp-reports",
        action="store_true",
        help="do not write reports (and do not record history)",
    )
    group.addoption(
        "--no-bsharp-history",
        action="store_true",
        help="write reports but do not record the run in history",
    )
    group.addoption(
        "--bsharp-events",
        default=None,
        metavar="PATH",
        help="append live JSON-lines events to PATH (used by Tests/bstest.py)",
    )
    group.addoption(
        "--bsharp-index",
        default=None,
        metavar="PATH",
        help="write every collected test's features/defects/suites to PATH (JSON)",
    )
    group.addoption(
        "--bsharp-label",
        default=None,
        metavar="TEXT",
        help="human-readable name for this run in reports and history",
    )
    group.addoption(
        "--bsharp-only-ids",
        default=None,
        metavar="PATH",
        help="run only the test ids listed in PATH (a JSON array)",
    )


_STATE = {"codecov": None, "results": {}, "items": {}, "failures": {}, "start": None,
          "events": None}


def _emit(**event):
    writer = _STATE["events"]
    if writer is not None:
        writer.emit(**event)


def pytest_configure(config):
    for name, text in MARKER_HELP.items():
        config.addinivalue_line("markers", f"{name}: {text}")
    if config.getoption("--bsharp-codecov"):
        from utilities.codecov import LineCoverage

        if not LineCoverage.available:
            raise pytest.UsageError("--bsharp-codecov needs Python 3.12+")
        cov = LineCoverage()
        cov.start()
        _STATE["codecov"] = cov
    _STATE["start"] = time.time()
    if config.getoption("--bsharp-events"):
        from utilities.events import EventWriter

        _STATE["events"] = EventWriter(config.getoption("--bsharp-events"))


def _suite_markers(path: Path):
    try:
        rel = path.resolve().relative_to(TESTS_ROOT).as_posix()
    except ValueError:
        return ()
    best = ""
    for prefix in SUITES:
        if (rel == prefix or rel.startswith(prefix + "/")) and len(prefix) > len(best):
            best = prefix
    return SUITES.get(best, ())


def pytest_collection_modifyitems(config, items):
    from utilities.feature_inventory import FEATURE_IDS, KNOWN_DEFECTS

    seed = config.getoption("--bsharp-shuffle")
    if seed is not None:
        import random

        random.Random(seed).shuffle(items)

    only = config.getoption("--bsharp-only-ids")
    if only:
        wanted = set(json.loads(Path(only).read_text(encoding="utf-8")))
        keep = [i for i in items if i.nodeid in wanted]
        dropped = [i for i in items if i.nodeid not in wanted]
        if dropped:
            config.hook.pytest_deselected(items=dropped)
        items[:] = keep

    for item in items:
        for name in _suite_markers(Path(str(item.fspath))):
            item.add_marker(getattr(pytest.mark, name))
        features = set()
        for mark in item.iter_markers("feature"):
            for fid in mark.args:
                if fid not in FEATURE_IDS:
                    raise pytest.UsageError(
                        f"{item.nodeid}: unknown feature id '{fid}'"
                    )
                features.add(fid)
        for mark in item.iter_markers("defect"):
            did = mark.args[0]
            if did not in KNOWN_DEFECTS:
                raise pytest.UsageError(f"{item.nodeid}: unknown defect id '{did}'")
            item.add_marker(
                pytest.mark.xfail(
                    strict=True,
                    reason=f"known defect {did}: {KNOWN_DEFECTS[did]['title']}",
                )
            )
            features.update(KNOWN_DEFECTS[did]["features"])
        defects = [m.args[0] for m in item.iter_markers("defect")]
        _STATE["items"][item.nodeid] = {"features": sorted(features), "defects": defects}

    index_path = config.getoption("--bsharp-index")
    if index_path:
        index = {
            item.nodeid: dict(
                _STATE["items"][item.nodeid],
                suites=sorted({m.name for m in item.iter_markers()} & set(MARKER_HELP)),
            )
            for item in items
        }
        Path(index_path).write_text(json.dumps(index))


@pytest.fixture(autouse=True)
def _bsharp_timeout(request):
    mark = request.node.get_closest_marker("bsharp_timeout")
    seconds = mark.args[0] if mark else request.config.getoption("--bsharp-timeout")
    usable = (
        seconds
        and hasattr(signal, "setitimer")
        and threading.current_thread() is threading.main_thread()
    )
    if not usable:
        yield
        return

    from utilities.timeouts import TestTimeout

    def _expire(signum, frame):
        raise TestTimeout(f"test exceeded {seconds}s timeout")

    previous = signal.signal(signal.SIGALRM, _expire)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def pytest_collection_finish(session):
    _emit(e="collected", total=len(session.items))


def pytest_runtest_logstart(nodeid, location):
    _emit(e="start", id=nodeid)


def _final_outcome(report):
    """Outcome of a test from one phase report, or None if not final."""
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        if hasattr(report, "wasxfail"):
            if report.outcome == "failed":
                return "failed"  # strict xpass
            return "xpassed" if report.outcome == "passed" else "xfailed"
        if report.when == "setup" and report.outcome == "failed":
            return "error"
        return report.outcome
    if report.when == "teardown" and report.outcome == "failed":
        return "error"
    return None


def _failure_message(report):
    crash = getattr(getattr(report, "longrepr", None), "reprcrash", None)
    if crash is not None and getattr(crash, "message", None):
        return crash.message.splitlines()[0][:300]
    text = report.longreprtext or ""
    lines = [l for l in text.splitlines() if l.strip()]
    return (lines[-1] if lines else "")[:300]


def pytest_runtest_logreport(report):
    outcome = _final_outcome(report)
    if outcome is None:
        return
    duration = round(report.duration, 4) if report.when != "teardown" else 0.0
    _STATE["results"][report.nodeid] = {"outcome": outcome, "duration": duration}
    message = ""
    if outcome in ("failed", "error"):
        message = _failure_message(report)
        _STATE["failures"][report.nodeid] = {
            "message": message,
            "text": (report.longreprtext or "")[-8000:],
        }
    elif outcome == "skipped" and isinstance(report.longrepr, tuple):
        message = str(report.longrepr[2])[:300]
    _emit(e="result", id=report.nodeid, outcome=outcome, duration=duration, message=message)


def pytest_sessionfinish(session, exitstatus):
    run_id = None
    try:
        run_id = _finish_reports(session, exitstatus)
    finally:
        _emit(e="finished", exitstatus=int(exitstatus), run_id=run_id)
        if _STATE["events"] is not None:
            _STATE["events"].close()
            _STATE["events"] = None


def _finish_reports(session, exitstatus):
    config = session.config
    cov = _STATE["codecov"]
    if cov is not None:
        cov.stop()
    if config.getoption("--no-bsharp-reports") or config.getoption("collectonly"):
        return None
    if not _STATE["results"]:
        return None
    from utilities.reports import write_reports

    out_dir = Path(config.getoption("--bsharp-reports"))
    out_dir.mkdir(parents=True, exist_ok=True)
    code_cov = cov.write(out_dir) if cov is not None else None
    summary = write_reports(
        out_dir,
        _STATE["results"],
        _STATE["items"],
        code_cov,
        duration=time.time() - _STATE["start"],
        selection=" ".join(config.invocation_params.args),
        label=config.getoption("--bsharp-label"),
    )
    config._bsharp_summary = summary
    if config.getoption("--no-bsharp-history"):
        return None
    from utilities import history

    return history.record(summary, _STATE["results"], _STATE["failures"], exitstatus, out_dir)


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    summary = getattr(config, "_bsharp_summary", None)
    if not summary:
        return
    tr = terminalreporter
    tr.section("B# test framework report")
    c = summary["tests"]
    tr.write_line(
        f"tests: {c['total']}  passed: {c['passed']}  failed: {c['failed']}  "
        f"errors: {c['error']}  skipped: {c['skipped']}  "
        f"xfailed (known defects): {c['xfailed']}  xpassed: {c['xpassed']}"
    )
    f = summary["features"]
    tr.write_line(
        f"features: {f['total']} inventoried, {f['with_tests']} with tests, "
        f"{f['without_tests']} without tests; classification: {f['by_class']}"
    )
    if summary.get("code_coverage") is not None:
        tr.write_line(f"code coverage: {summary['code_coverage']}% of implementation lines")
    tr.write_line(f"reports: {summary['report_dir']}")
