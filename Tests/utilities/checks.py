"""
Assertion helpers. Each one fails with a message that states what the
program actually produced (value, B# error, or internal host exception).
"""

from __future__ import annotations

from .harness import Outcome, run


def _no_internal(outcome: Outcome):
    if outcome.internal_error is not None:
        raise AssertionError(
            "implementation raised a host exception (a B# defect): "
            f"{type(outcome.internal_error).__name__}: {outcome.internal_error}\n"
            f"source:\n{outcome.source}"
        )


def expect_value(source: str, expected_repr: str, **kwargs) -> Outcome:
    """The program succeeds and its final value renders as expected_repr."""
    outcome = run(source, **kwargs)
    _no_internal(outcome)
    assert outcome.error is None, (
        f"expected value {expected_repr!r}, got {outcome.describe()}\nsource:\n{source}"
    )
    assert outcome.value_repr == expected_repr, (
        f"expected value {expected_repr!r}, got {outcome.value_repr!r}\nsource:\n{source}"
    )
    return outcome


def expect_type(source: str, expected_type: str, **kwargs) -> Outcome:
    outcome = run(source, **kwargs)
    _no_internal(outcome)
    assert outcome.error is None, f"{outcome.describe()}\nsource:\n{source}"
    assert outcome.value_type == expected_type, (
        f"expected type {expected_type}, got {outcome.value_type}\nsource:\n{source}"
    )
    return outcome


def expect_error(source: str, code: str, line: int = None, phase: str = None, **kwargs) -> Outcome:
    """The program fails with B# diagnostic `code` (optionally on `line`)."""
    outcome = run(source, **kwargs)
    _no_internal(outcome)
    assert outcome.error is not None, (
        f"expected error {code}, got {outcome.describe()}\nsource:\n{source}"
    )
    assert outcome.error_code == code, (
        f"expected error {code}, got {outcome.error_code}: "
        f"{getattr(outcome.error, 'details', '')}\nsource:\n{source}"
    )
    if line is not None:
        assert outcome.error_line == line, (
            f"expected error on line {line}, got line {outcome.error_line}"
        )
    if phase is not None:
        assert outcome.error_phase == phase, (
            f"expected {phase} error, got {outcome.error_phase}"
        )
    return outcome


def expect_stdout(source: str, expected: str, **kwargs) -> Outcome:
    """The program succeeds and writes exactly `expected` to stdout."""
    outcome = run(source, **kwargs)
    _no_internal(outcome)
    assert outcome.error is None, f"{outcome.describe()}\nsource:\n{source}"
    assert outcome.stdout == expected, (
        f"stdout mismatch\nexpected: {expected!r}\nactual:   {outcome.stdout!r}"
    )
    return outcome
