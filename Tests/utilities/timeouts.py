"""Test timeout signal (kept free of implementation imports)."""


class TestTimeout(BaseException):
    """Raised by the per-test timer. A BaseException so neither the B#
    implementation (`except Exception`) nor the harness swallows it."""

    __test__ = False  # not a pytest test class
