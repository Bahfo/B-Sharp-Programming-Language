"""
Tests of the test console (Tests/bstest.py) and its support modules.

Every test that runs the console points BSHARP_TEST_REPORTS at a temporary
directory, so the developer's real reports and history are never touched.
"""

import json
import os
import subprocess
import sys
import time

import pytest

from utilities import events, history
from utilities.feature_inventory import FEATURES
from utilities.harness import TESTS_ROOT
from utilities.reports import clean_selection

BSTEST = TESTS_ROOT / "bstest.py"


# ------------------------------------------------------------ history


def _summary(passed=1, failed=0, label="x"):
    return {"selection": label, "label": label, "duration_seconds": 1.0, "code_coverage": None,
            "tests": {"total": passed + failed, "passed": passed, "failed": failed, "error": 0,
                      "skipped": 0, "xfailed": 0, "xpassed": 0},
            "features": {"by_class": {}}}


def test_history_record_load_and_detail(tmp_path):
    results = {"a": {"outcome": "passed", "duration": 0.1},
               "b": {"outcome": "failed", "duration": 0.2}}
    failures = {"b": {"message": "boom", "text": "E boom"}}
    run_id = history.record(_summary(1, 1), results, failures, 1, tmp_path)
    runs = history.load_runs(tmp_path)
    assert [r["id"] for r in runs] == [run_id]
    assert runs[0]["failed"] == ["b"] and runs[0]["exitstatus"] == 1
    detail = history.load_detail(run_id, tmp_path)
    assert detail["results"] == results and detail["failures"]["b"]["message"] == "boom"
    assert history.latest(tmp_path)["id"] == run_id


def test_history_ids_are_unique_within_a_second(tmp_path):
    ids = {history.record(_summary(), {}, {}, 0, tmp_path) for _ in range(5)}
    assert len(ids) == 5


def test_history_diff():
    old = {"results": {"a": {"outcome": "passed"}, "b": {"outcome": "failed"},
                       "c": {"outcome": "error"}, "gone": {"outcome": "passed"}}}
    new = {"results": {"a": {"outcome": "failed"}, "b": {"outcome": "passed"},
                       "c": {"outcome": "failed"}, "new": {"outcome": "passed"}}}
    d = history.diff(old, new)
    assert d == {"newly_failing": ["a"], "fixed": ["b"], "still_failing": ["c"],
                 "added": ["new"], "removed": ["gone"]}


def test_history_previous_delete_clear_and_prune(tmp_path, monkeypatch):
    monkeypatch.setattr(history, "MAX_RUNS", 3)
    ids = [history.record(_summary(), {}, {}, 0, tmp_path) for _ in range(5)]
    runs = history.load_runs(tmp_path)
    assert [r["id"] for r in runs] == ids[-3:]                   # pruned to MAX_RUNS
    assert not (history.history_dir(tmp_path) / f"{ids[0]}.json").exists()
    assert history.previous_of(ids[-1], tmp_path)["id"] == ids[-2]
    assert history.previous_of(ids[-3], tmp_path) is None
    assert history.delete(ids[-2], tmp_path) and not history.delete("nope", tmp_path)
    assert [r["id"] for r in history.load_runs(tmp_path)] == [ids[-3], ids[-1]]
    assert history.clear(tmp_path) == 2 and history.load_runs(tmp_path) == []


def test_history_skips_corrupt_lines(tmp_path):
    history.record(_summary(), {}, {}, 0, tmp_path)
    with open(history.history_dir(tmp_path) / "runs.jsonl", "a") as fh:
        fh.write("{not json\n")
    assert len(history.load_runs(tmp_path)) == 1


# ------------------------------------------------------------ events


def test_event_tail_handles_partial_lines(tmp_path):
    path = tmp_path / "ev.jsonl"
    tail = events.EventTail(path)
    assert tail.read() == []                       # file does not exist yet
    path.write_text('{"e": "collected", "total": 2}\n{"e": "sta')
    assert tail.read() == [{"e": "collected", "total": 2}]
    with open(path, "a") as fh:
        fh.write('rt", "id": "t1"}\n')
    assert tail.read() == [{"e": "start", "id": "t1"}]


def test_run_state_aggregates_events():
    st = events.RunState()
    for ev in [{"e": "collected", "total": 3}, {"e": "start", "id": "a"},
               {"e": "result", "id": "a", "outcome": "passed"},
               {"e": "result", "id": "b", "outcome": "failed", "message": "m"},
               {"e": "result", "id": "b", "outcome": "error"},   # teardown error overrides
               {"e": "result", "id": "c", "outcome": "xfailed"},
               {"e": "finished", "exitstatus": 1, "run_id": "R"}]:
        st.apply(ev)
    assert st.total == 3 and st.done == 3 and st.finished and st.run_id == "R"
    assert st.counts()["passed"] == 1 and st.counts()["error"] == 1
    assert [f["id"] for f in st.failures()] == ["b"]


def test_event_writer_round_trip(tmp_path):
    writer = events.EventWriter(tmp_path / "e.jsonl")
    writer.emit(e="start", id="x")
    writer.close()
    assert events.EventTail(tmp_path / "e.jsonl").read() == [{"e": "start", "id": "x"}]


def test_clean_selection_drops_plumbing_options():
    raw = ("Tests -m x --junitxml=/abs/j.xml --bsharp-events /tmp/e.jsonl "
           "--bsharp-label lbl --bsharp-only-ids /tmp/ids.json -k foo")
    assert clean_selection(raw) == "Tests -m x -k foo"


# ------------------------------------------------------------ console CLI


@pytest.fixture
def console_env(tmp_path):
    env = dict(os.environ, BSHARP_TEST_REPORTS=str(tmp_path / "reports"), NO_COLOR="1")
    return env, tmp_path / "reports"


def bstest(env, *args, timeout=300):
    return subprocess.run([sys.executable, str(BSTEST), *args], capture_output=True, text=True,
                          env=env, timeout=timeout, stdin=subprocess.DEVNULL)


def test_console_cli_without_history(console_env):
    env, _ = console_env
    assert "No runs recorded yet." in bstest(env, "history").stdout
    assert bstest(env, "report").returncode == 1
    assert bstest(env, "coverage").returncode == 1
    out = bstest(env, "suites").stdout
    for suite in ("lexer", "parser", "regression", "defects", "all"):
        assert suite in out
    assert "unknown suite" in bstest(env, "run", "nosuch").stdout


@pytest.mark.bsharp_timeout(300)
def test_console_cli_run_report_history_diff(console_env):
    env, reports = console_env
    first = bstest(env, "run", "compiler")
    assert first.returncode == 0, first.stdout + first.stderr
    assert "PASSED" in first.stdout and "recorded as" in first.stdout
    runs = history.load_runs(reports)
    assert len(runs) == 1 and runs[0]["label"] == "suites: compiler"
    assert runs[0]["tests"]["passed"] >= 5

    report = bstest(env, "report").stdout
    assert "suites: compiler" in report and "passed" in report
    assert "No such run" not in bstest(env, "show").stdout
    assert "0 failing" in bstest(env, "failures").stdout
    assert "no failures" in bstest(env, "run", "--failed").stdout

    second = bstest(env, "run", "--feature", "COMP.backend")
    assert second.returncode == 0 and "feature COMP.backend" in second.stdout
    hist = bstest(env, "history").stdout
    assert "feature COMP.backend" in hist and "suites: compiler" in hist
    diff = bstest(env, "diff")
    assert diff.returncode == 0 and "newly failing" in diff.stdout

    feat = bstest(env, "feature", "COMP.backend").stdout
    assert "PASS" in feat and "test_no_backend_code_in_the_implementation" in feat
    assert "D006" in bstest(env, "defects").stdout
    assert bstest(env, "history", "--clear").stdout.startswith("Deleted 2")


@pytest.mark.bsharp_timeout(300)
def test_console_runs_defect_reproductions(console_env):
    env, reports = console_env
    result = bstest(env, "run", "--defect", "D006")
    assert result.returncode == 0, result.stdout
    run = history.load_runs(reports)[-1]
    assert run["tests"]["xfailed"] >= 2 and run["tests"]["passed"] == 0


# ------------------------------------------------------------ TUI through a pty


def _drive_tui(env, keys, rows=40, cols=140, settle=2.5):
    import fcntl
    import pty
    import select
    import struct
    import termios

    from utilities.vt import Screen

    pid, fd = pty.fork()
    if pid == 0:  # child: size the terminal before curses starts
        fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
        # An explicit environment: LINES/COLUMNS (which ncurses prefers over
        # the pty size) may be set at the C level in the pytest process.
        child_env = {k: v for k, v in env.items() if k not in ("LINES", "COLUMNS")}
        child_env["TERM"] = "xterm-256color"
        os.execve(sys.executable, [sys.executable, str(BSTEST), "tui"], child_env)
    screen, raw, snaps = Screen(rows, cols), b"", []

    def pump(seconds, until=None):
        nonlocal raw
        end = time.time() + seconds
        while time.time() < end:
            ready, _, _ = select.select([fd], [], [], 0.05)
            if ready:
                try:
                    chunk = os.read(fd, 65536)
                except OSError:
                    return
                raw += chunk
                screen.feed(chunk.decode("utf-8", "replace"))
                if until and until in screen.text():
                    until = None              # matched: let the frame finish drawing
                    end = min(end, time.time() + 0.3)

    pump(settle)
    for key, wait, until in keys:
        os.write(fd, key.encode())
        pump(wait, until)
        snaps.append(screen.text())
    _, status = os.waitpid(pid, 0)
    os.close(fd)
    return os.waitstatus_to_exitcode(status), snaps, raw.decode("utf-8", "replace")


@pytest.mark.skipif(os.name != "posix", reason="pty driving needs a POSIX system")
@pytest.mark.bsharp_timeout(240)
def test_tui_end_to_end(console_env):
    env, reports = console_env
    down = "\x1bOB"
    keys = [("2", 0.6, None)]                       # Run tests screen
    keys += [(down, 0.1, None)] * 7                 # move to "compiler" (8th suite)
    keys += [(" ", 0.3, None),                      # tick it
             ("r", 120, " PASSED "),                # run; wait for completion
             ("4", 0.8, None),                      # Results
             ("f", 0.4, None),                      # filter: all
             ("\r", 0.6, "outcome: passed"),        # detail view
             ("q", 0.4, None),                      # close detail
             ("7", 0.8, None),                      # History
             ("d", 5, "first recorded run"),        # run details
             ("q", 0.4, None),
             ("5", 0.8, None),                      # Features
             ("?", 0.6, "Navigation"),              # Help
             ("q", 0.6, None),                      # back to Dashboard
             ("q", 2.0, None)]                      # quit
    code, snaps, raw = _drive_tui(env, keys)
    assert code == 0 and "Traceback" not in raw
    assert "[x] compiler" in snaps[8]
    assert " PASSED " in snaps[9] and "suites: compiler" in snaps[9]
    assert "filter: all" in snaps[11]
    assert "outcome: passed" in snaps[12]
    assert "suites: compiler" in snaps[14]          # history row
    assert "first recorded run" in snaps[15]        # run details (no previous run)
    n = len(FEATURES)
    assert f"filter: all ({n}/{n})" in snaps[17] and "LEX.int" in snaps[17]   # features list
    assert "Navigation" in snaps[18]                # help
    assert "PASSED" in snaps[19] and "a run all" in snaps[19]   # back on the Dashboard
    runs = history.load_runs(reports)
    assert len(runs) == 1 and runs[0]["label"] == "suites: compiler"
    prefs = json.loads((reports / "console" / "prefs.json").read_text())
    assert prefs["suites"] == ["compiler"]          # selection is remembered


@pytest.mark.skipif(os.name != "posix", reason="pty driving needs a POSIX system")
def test_tui_reports_a_too_small_terminal(console_env):
    env, _ = console_env
    code, snaps, raw = _drive_tui(env, [("q", 1.5, None)], rows=10, cols=40)
    assert code == 0 and "Terminal too small" in raw


def test_menu_console_without_curses(console_env):
    env, _ = console_env
    proc = subprocess.run([sys.executable, str(BSTEST), "menu"], input="4\n7\nq\n",
                          capture_output=True, text=True, env=env, timeout=60)
    assert proc.returncode == 0
    assert "B# test console" in proc.stdout and "No report yet" in proc.stdout
    assert "No runs recorded yet." in proc.stdout
