"""Benchmark workloads stay runnable (opt-in: `-m benchmark`).

Timings are reported by benchmarks.py, never asserted: a slow machine must
not fail the build. This only checks every workload still executes.
"""

import importlib.util
from pathlib import Path

import pytest

pytestmark = [pytest.mark.benchmark, pytest.mark.feature("RUN.limits")]

_spec = importlib.util.spec_from_file_location(
    "bsharp_benchmarks", Path(__file__).with_name("benchmarks.py"))
bench = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bench)


@pytest.mark.bsharp_timeout(300)
@pytest.mark.parametrize("name", list(bench.WORKLOADS))
def test_workload_runs(name):
    result = bench.measure(name, repeats=1)
    assert result["median_s"] > 0
