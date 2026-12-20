"""Type system: the type table, promotion, ranges, conversions."""

import pytest

from B_Sharp import typesys as ts

feature = pytest.mark.feature


# ------------------------------------------------------------ type table


@feature("TYP.table")
@pytest.mark.parametrize(
    "name, kind, bits, llvm",
    [
        ("Integer", ts.INT, 64, "i64"),
        ("Float", ts.FLOAT, 64, "double"),  # f64
        ("Bool", ts.BOOL, 1, "i1"),
        ("Char", ts.CHAR, 32, "i32"),
        ("Empty", ts.EMPTY, 0, "i8"),
    ],
)
def test_scalar_types_map_to_llvm_types(name, kind, bits, llvm):
    t = ts.TYPES[name]
    assert (t.kind, t.bits, t.llvm) == (kind, bits, llvm)


@feature("TYP.table")
@pytest.mark.parametrize(
    "name", ["String", "NaN", "Inf", "List", "Array", "Tuple", "Function", "Struct", "Error"]
)
def test_reference_types_are_ptr(name):
    assert ts.TYPES[name].llvm == "ptr"


@feature("TYP.table")
def test_abi_tags_are_unique_and_nonzero():
    tags = [t.tag for t in ts.TYPES.values()]
    assert len(tags) == len(set(tags)) and min(tags) >= 1


@feature("TYP.table")
def test_only_two_numeric_types():
    assert ts.INT_TYPE_NAMES == ("Integer",)
    assert ts.FLOAT_TYPE_NAMES == ("Float",)
    assert ts.TYPES["Integer"].rank < ts.TYPES["Float"].rank


@feature("TYP.table")
@pytest.mark.parametrize("name", ["Short", "Single", "Long", "Double"])
def test_removed_numeric_types_are_gone(name):
    assert name not in ts.TYPES
    assert name not in ts.CASTABLE_TYPES


@feature("TYP.table")
def test_signedness():
    for n in ts.INT_TYPE_NAMES:
        assert ts.TYPES[n].signed
    assert not ts.TYPES["Bool"].signed and not ts.TYPES["Char"].signed


@feature("TYP.table")
def test_defaults():
    assert (ts.DEFAULT_INT_TYPE, ts.DEFAULT_FLOAT_TYPE) == ("Integer", "Float")


# ------------------------------------------------------------ ranges


@feature("TYP.ranges")
@pytest.mark.parametrize(
    "name, lo, hi",
    [("Integer", -(2**63), 2**63 - 1)],
)
def test_integer_ranges(name, lo, hi):
    assert ts.INT_RANGES[name] == (lo, hi)
    assert ts.fits_int(name, lo) and ts.fits_int(name, hi)
    assert not ts.fits_int(name, lo - 1) and not ts.fits_int(name, hi + 1)


@feature("TYP.ranges")
@pytest.mark.parametrize(
    "value, bits, wrapped",
    [(127, 8, 127), (128, 8, -128), (255, 8, -1), (256, 8, 0), (-129, 8, 127),
     (2**63, 64, -(2**63)), (-(2**63) - 1, 64, 2**63 - 1), (0, 16, 0), (65535, 16, -1)],
)
def test_wrap_signed(value, bits, wrapped):
    assert ts.wrap_signed(value, bits) == wrapped


@feature("TYP.ranges")
@pytest.mark.parametrize("bits", [8, 16, 32, 64])
def test_fits_signed_edges(bits):
    hi = 2 ** (bits - 1) - 1
    assert ts.fits_signed(hi, bits) and ts.fits_signed(-hi - 1, bits)
    assert not ts.fits_signed(hi + 1, bits) and not ts.fits_signed(-hi - 2, bits)


# ------------------------------------------------------------ promotion


@feature("TYP.promotion")
@pytest.mark.parametrize(
    "a, b, result",
    [
        ("Integer", "Integer", "Integer"),
        ("Float", "Float", "Float"),
        ("Integer", "Float", "Float"),
    ],
)
def test_promotion_is_symmetric(a, b, result):
    assert ts.promote(a, b) == result
    assert ts.promote(b, a) == result


# ------------------------------------------------------------ conversions


@feature("TYP.cast")
@pytest.mark.parametrize(
    "payload, kind, target, result",
    [
        (3.9, ts.FLOAT, "Integer", 3),             # truncates toward zero
        (-3.9, ts.FLOAT, "Integer", -3),
        (float("nan"), ts.FLOAT, "Integer", 0),
        (float("inf"), ts.FLOAT, "Integer", 2**63 - 1),  # clamps to the range
        (float("-inf"), ts.FLOAT, "Integer", -(2**63)),
        (5, ts.INT, "Float", 5.0),
        (16777217, ts.INT, "Float", 16777217.0),  # exact in a 64-bit Float
    ],
)
def test_convert_numeric(payload, kind, target, result):
    assert ts.convert_numeric(payload, kind, target) == result


@feature("TYP.annotations")
@pytest.mark.parametrize(
    "value, is_float, target, result",
    [
        (5, False, "Integer", (5, None)),
        (2**63, False, "Integer", (None, "range")),
        (5, False, "Float", (None, "kind")),
        (5.0, True, "Integer", (None, "kind")),
        (2.5, True, "Float", (2.5, None)),
    ],
)
def test_context_literal_is_kind_strict(value, is_float, target, result):
    assert ts.context_literal(value, is_float, target) == result
