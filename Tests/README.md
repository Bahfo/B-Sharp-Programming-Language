# B# test framework

Automated tests for the B# implementation as it exists in this repository
(lexer, pragma pre-pass, parser, interpreter, type system, builtins,
diagnostics, standard library, CLI/REPL, SDK templates, editor tooling).
Everything runs on the Python standard library plus **pytest**; nothing
else is required.

## Quick start

All commands are run from the repository root.

```bash
python Tests/run.py                 # default suite: everything except slow/benchmark
python Tests/run.py --list          # list suites
python Tests/run.py lexer parser    # one or more suites
python Tests/run.py regression -v   # extra arguments go to pytest
python Tests/run.py all --slow      # include slow stress tests
python Tests/run.py coverage        # default suite + implementation line coverage
python Tests/run.py defects         # only the known-defect reproductions
python Tests/run.py bench           # performance benchmarks (writes reports/benchmarks.*)
python Tests/run.py Tests/unit/cli/test_cli.py        # one file
python Tests/run.py runtime -k precision              # filter by name
```

Plain pytest works too (`python -m pytest Tests`, `python -m pytest Tests -m e2e`).
The default run takes about a minute; `coverage` roughly doubles that.

## Test console (`bstest.py`)

An interactive console and a scriptable CLI on top of the same framework.

```bash
python Tests/bstest.py            # interactive TUI (curses); falls back to a menu
python Tests/bstest.py menu       # numbered-menu console (works without curses, e.g. Windows)
```

| screen | what it does |
|---|---|
| 1 Dashboard | last run (status, counts, bar), feature classification, history trend; `a` run all, `c` run with coverage, `f` rerun last failures, `r` pick suites |
| 2 Run tests | tick suites with Space; toggle *slow*, *coverage*, *shuffle (seed)*, *stop at first failure*, a `-k` filter; Enter on ▶ runs. Choices are remembered |
| 3 Progress | live progress bar, pass/fail/skip/known-defect counts, elapsed + ETA, current test, failures as they happen, recent results; `l` shows the raw pytest log, `c` cancels (partial results are still recorded) |
| 4 Results | any recorded run: filter failing / all / skipped / known defects / slowest; Enter shows the failure traceback; `r` reruns the failing tests; `d` compares with the previous run |
| 5 Features | the feature inventory with classification and counts; `f` filters by classification; Enter lists the feature's tests with their latest outcome; `r` runs exactly those tests |
| 6 Defects | known defects (expected vs actual, location) and their reproductions; `r` runs them |
| 7 History | every recorded run with trends; Enter opens it in Results; `d` details and changes (newly failing / fixed / still failing); `x` delete, `C` clear |
| 8 Coverage | line coverage per implementation file; Enter lists the never-executed lines; `r` runs with coverage |
| 9 Benchmarks | latest benchmark table with baseline ratios; `r` quick run, `R` full run (output streams live) |

Keys everywhere: `1`–`9` / `?` jump to a screen, Tab / Shift-Tab cycle,
arrows or `j`/`k`, PgUp/PgDn, `g`/`G`; `q` or Esc goes back (closes a detail
view, then returns to the Dashboard, then quits); `Q` quits from anywhere and
asks first if a run is active. Runs execute in a background process, so
screens stay usable while tests run.

The same features as commands (exit code = pytest's for `run`; `diff` exits 1
when tests newly fail):

```bash
python Tests/bstest.py run                        # default suite, live progress bar
python Tests/bstest.py run lexer parser --slow --coverage --shuffle 7 -k precision -x
python Tests/bstest.py run --failed [RUN_ID]      # rerun what failed
python Tests/bstest.py run --feature RUN.lists    # tests of one feature
python Tests/bstest.py run --defect D002          # reproductions of one defect
python Tests/bstest.py run --file Tests/unit/cli/test_cli.py
python Tests/bstest.py suites | report | coverage
python Tests/bstest.py features [--class "known defective"]
python Tests/bstest.py feature RUN.copy           # traceability for one feature
python Tests/bstest.py defects
python Tests/bstest.py history [-n 50] [--clear]
python Tests/bstest.py show [RUN_ID]              # one run + changes since the previous
python Tests/bstest.py diff [OLD [NEW]]
python Tests/bstest.py failures [RUN_ID]          # failure output
python Tests/bstest.py bench --quick
```

**History.** Every run that writes reports (console, `run.py`, plain pytest)
is recorded in `Tests/reports/history/` (`runs.jsonl` plus one detail file
per run with every outcome and failure text; the newest 200 runs are kept).
Disable for one run with `--no-bsharp-history`. Run ids are timestamps;
commands accept unique prefixes.

**How it works.** The console starts pytest in a subprocess with
`--bsharp-events FILE` (the plugin streams JSON-lines events: collected,
start, result, finished) and follows that file; `--bsharp-only-ids FILE`
selects exact test ids (feature/defect/rerun selections); `--bsharp-label`
names the run. The feature → test index comes from test collection
(`--bsharp-index`), is cached in `reports/console/`, and refreshes when test
sources change. Set `BSHARP_TEST_REPORTS=/some/dir` to point the console and
the plugin at another reports directory (the console's own tests do this).

## Layout

```
Tests/
  bstest.py               test console: TUI + scriptable CLI (live runs, reports, history)
  run.py                  unified runner (wraps pytest, writes junit.xml)
  conftest.py             plugin: suite markers, feature/defect markers, timeouts, reports
  pytest.ini              pytest configuration (strict markers, strict xfail)
  utilities/
    harness.py            run programs in-process / via CLI, lex, parse, AST S-expressions
    checks.py             expect_value / expect_error / expect_stdout / expect_type
    feature_inventory.py  the feature inventory and the known-defect list
    reports.py            report generation (JSON + Markdown)
    codecov.py            line coverage via sys.monitoring (no third-party package)
    timeouts.py           the per-test timeout exception
    history.py            run history store (record, load, diff, prune)
    events.py             live event stream between pytest and the console
    vt.py                 minimal terminal emulator used to test the TUI through a pty
  unit/
    lexer/  parser/  types/  semantic/  runtime/  builtins/  diagnostics/  compiler/  cli/
  integration/            imports, pipeline interplay, StdLib, SDK templates, VSCode plugin
  end_to_end/             golden programs run through the CLI
  regression/             permanent reproductions of fixed defects (R0xx)
  conformance/            approved rules (SEMANTIC_STABILITY O1-O6, SPEC R1-R4, SEM-13, CLI-1)
  differential/           same program via in-process API, CLI file, REPL
  stress/                 large/deep/repeated workloads (`slow` ones opt-in)
  performance/            benchmarks.py (+ opt-in smoke test, marker `benchmark`)
  framework/              self-tests of the framework
  fixtures/
    programs/             complete B# programs (+ lib/ modules they import)
    expected/             hand-written golden stdout / stderr / exit codes
  reports/                generated output (git-ignored)
```

Suites are selected by marker; markers come from the directory automatically
(`unit`, `lexer`, `parser`, `types`, `semantic`, `runtime`, `builtins`,
`diagnostics`, `compiler`, `cli`, `integration`, `e2e`, `regression`,
`conformance`, `differential`, `stress`, `framework`, `benchmark`).

## How tests talk to B#

```python
from utilities.checks import expect_value, expect_error, expect_stdout
from utilities.harness import run, run_cli, parse, lex, sexpr, first_statement

expect_value("1 + 2 * 3", "7")                 # final value, rendered with repr
expect_error("1 / 0", "RUN100", line=1)       # B# diagnostic code (+ optional line/phase)
expect_stdout('__writeln("hi")', "hi\n")
outcome = run(src, stdin="input\n")           # Outcome: value / error / internal_error / stdout / stderr
result = run_cli([path], cwd=tmp_path)        # CliResult: returncode / stdout / stderr / timed_out
sexpr(first_statement("1 + 2 * 3"))           # "(+ 1 (* 2 3))"
```

`run()` never lets a host exception escape: a Python exception raised by
the implementation becomes `Outcome.internal_error`, and every `expect_*`
helper fails with "implementation raised a host exception (a B# defect)".
Expected B# failures (diagnostics), implementation crashes and framework
problems are therefore always distinguishable. Each run uses a unique file
name, fresh context and empty stdin, so tests are independent of order.

Every test has a timeout (default 60 s; `@pytest.mark.bsharp_timeout(n)`;
`--bsharp-timeout`). The timeout also interrupts runaway B# programs.

## Adding tests

1. Pick the directory by what you test (see Layout) and name the file `test_*.py`.
2. Tag every test with the feature(s) it exercises:
   ```python
   @pytest.mark.feature("RUN.lists")
   ```
   Ids are in `utilities/feature_inventory.py`; an unknown id is a usage error.
3. Derive expected results from the language rules (grammar, approved specs,
   owner-confirmed behaviour, or arithmetic), not by copying what the
   implementation currently prints.
4. Cover success, variations, boundaries, invalid input and interactions.

### A new language feature

Add a row to `FEATURES` in `utilities/feature_inventory.py`, tag its tests,
and run the suite: `framework/test_framework.py` fails if any inventoried
feature has no test, and the report shows its classification.

### A new builtin

`unit/builtins/test_builtins.py::test_registered_builtins_are_exactly_the_tested_set`
fails until the builtin is added to `EXPECTED_BUILTINS` and given tests.

### Golden (end-to-end) programs

Add `fixtures/programs/NAME.bsharp` with a header such as
`// @feature: RUN.lists, RUN.control`, and write by hand:

- `fixtures/expected/NAME.stdout` — exact stdout (required)
- `fixtures/expected/NAME.exit` — exit code (default 0)
- `fixtures/expected/NAME.stderr` — exact stderr without colours (optional)

Programs run from `fixtures/programs/` so diagnostics show relative paths.
Golden files are never regenerated automatically: on a mismatch the actual
output is saved to `reports/golden/NAME.actual.*` for review.

### Regression tests

When a defect is fixed, add a test to `regression/test_fixed_defects.py`
named `test_rNNN_<what broke>` with a comment stating the original failure.

### Known (unfixed) defects

1. Add an entry `DNNN` to `KNOWN_DEFECTS` (title, location, expected, actual,
   classification, features).
2. Write a test asserting the **correct** behaviour and mark it
   `@pytest.mark.defect("DNNN")`. It becomes a strict xfail: it is reported
   as "known defective" and, once the bug is fixed, it XPASSes and fails the
   run so the marker is removed and the test becomes a normal regression test.

Never weaken an assertion or change an expected value to make a test pass
without an authorised language change (see `.agents/docs/TESTING_POLICY.md`).

## Reports

Every run writes to `Tests/reports/`:

| file | content |
|---|---|
| `summary.json` | counts (passed/failed/errors/skipped/xfailed/xpassed), feature summary, coverage % |
| `report.md` | human-readable summary + per-feature table |
| `feature_coverage.json` | per feature: status, classification, counts, test ids |
| `traceability.md` | feature → test traceability matrix |
| `known_defects.md` | known defects with location, expected and actual behaviour |
| `test_results.json` | outcome and duration of every test |
| `junit.xml` | JUnit XML (from `run.py`) for CI systems |
| `code_coverage.{json,md}` | implementation line coverage (`run.py coverage`) |
| `benchmarks.{json,md}` | benchmark results (`run.py bench`) |
| `golden/` | actual outputs of failing golden tests |

Feature classifications:

| classification | meaning |
|---|---|
| fully tested | implemented; every tagged test passed; at least 5 tests |
| partially tested | fewer than 5 tests, or the feature itself is only partly implemented |
| tested, failing | a tagged test failed, errored or unexpectedly passed |
| known defective | a strict-xfail defect reproduction documents a bug |
| untested | no tagged test ran |
| not implemented | the feature does not exist; tests only pin its absence/rejection |
| not applicable | environment-limited and not runnable here (e.g. no D toolchain) |

Reports describe the selection that ran: a partial run (`run.py lexer`)
reports most features as untested. Use the default run for the full picture.
Code coverage measures in-process execution only (CLI subprocesses are not
traced), and it says nothing about language-feature coverage by itself.

## Stress tests and benchmarks

```bash
python Tests/run.py stress            # fast stress tests
python Tests/run.py stress --slow     # include 250k-iteration and O(n^2) workloads
python Tests/run.py bench             # all benchmarks, median of 5 runs
python Tests/run.py bench --quick     # one run each
python Tests/run.py bench --only interp
python Tests/run.py bench --save-baseline   # later runs report ratios vs baseline
python -m pytest Tests -m benchmark   # check every benchmark workload still runs
```

Benchmarks measure lexer/parser throughput, interpreter workloads, end-to-end
on a 10k-line file, CLI start-up and tracemalloc peak memory. They never fail
on timing. Semantic analysis and compilation are reported as not applicable
(B# has no separate semantic pass and no compiler backend).

## Scope notes

- There is **no compiler or code-generation backend** in the repository
  (no `bsharp build`). `unit/compiler` pins that fact so adding a backend
  forces real backend and interpreter/compiler differential tests.
  `typesys.TYPES` (LLVM names i8/i16/i32/i64/float/double/i1/ptr) is the only
  backend-facing artifact and is tested in `unit/types`.
- The D SDK build test runs only when `dub` is installed; otherwise it is
  reported as skipped (environment) and the feature as "not applicable".
