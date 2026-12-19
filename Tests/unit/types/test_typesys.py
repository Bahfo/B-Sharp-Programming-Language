"""Type system: the type table, promotion, ranges, f32 rules, conversions."""

import math
import struct

import pytest

from B_Sharp import typesys as ts

feature = pytest.mark.feature


# ------------------------------------------------------------ type table


@feature("TYP.table")
@pytest.mark.parametrize(
    "name, kind, bits, llvm",
    [
        ("Short", ts.INT, 8, "i8"),
        ("Single", ts.INT, 16, "i16"),
        ("Integer", ts.INT, 32, "i32"),
        ("Long", ts.INT, 64, "i64"),
        ("Float", ts.FLOAT, 32, "float"),   # f32
        ("Double", ts.FLOAT, 64, "double"),  # f64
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
def test_numeric_rank_order():
    ranks = [ts.TYPES[n].rank for n in ("Short", "Single", "Integer", "Long", "Float", "Double")]
    assert ranks == sorted(ranks) and len(set(ranks)) == 6


@feature("TYP.table")
def test_signedness():
    for n in ts.INT_TYPE_NAMES:
        assert ts.TYPES[n].signed
    assert not ts.TYPES["Bool"].signed and not ts.TYPES["Char"].signed


@feature("TYP.table")
def test_defaults_and_suffix_table():
    assert (ts.DEFAULT_INT_TYPE, ts.DEFAULT_FLOAT_TYPE) == ("Long", "Double")
    assert ts.SUFFIX_TO_TYPE == {"l": "Long", "i": "Integer", "s": "Single",
                                 "b": "Short", "f": "Float", "d": "Double"}


# ------------------------------------------------------------ ranges


@feature("TYP.ranges")
@pytest.mark.parametrize(
    "name, lo, hi",
    [("Short", -128, 127), ("Single", -32768, 32767),
     ("Integer", -(2**31), 2**31 - 1), ("Long", -(2**63), 2**63 - 1)],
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
        ("Short", "Short", "Short"),
        ("Short", "Single", "Single"),
        ("Single", "Integer", "Integer"),
        ("Integer", "Long", "Long"),
        ("Short", "Long", "Long"),
        ("Float", "Float", "Float"),
        ("Float", "Double", "Double"),
        ("Short", "Float", "Float"),
        ("Integer", "Float", "Float"),
        ("Long", "Float", "Double"),
        ("Long", "Double", "Double"),
        ("Short", "Double", "Double"),
    ],
)
def test_promotion_is_symmetric(a, b, result):
    assert ts.promote(a, b) == result
    assert ts.promote(b, a) == result


# ------------------------------------------------------------ f32


@feature("TYP.f32")
@pytest.mark.parametrize("value", [0.1, 1 / 3, 3.4e38, 1e-40, 16777217.0, -2.5])
def test_to_f32_matches_ieee_binary32(value):
    expected = struct.unpack("f", struct.pack("f", value))[0]
    assert ts.to_f32(value) == expected


@feature("TYP.f32")
def test_to_f32_overflow_is_infinite():
    assert math.isinf(ts.to_f32(1e39))


@feature("TYP.f32")
@pytest.mark.parametrize(
    "value, text",
    [(0.0, "0.0"), (5.0, "5.0"), (0.1, "0.1"), (16777216.0, "16777216.0"),
     (1e20, "1e+20"), (-2.5, "-2.5"), (float("inf"), "inf"), (float("-inf"), "-inf"),
     (float("nan"), "nan")],
)
def test_f32_repr_is_shortest_round_trip(value, text):
    assert ts.f32_repr(ts.to_f32(value)) == text


@feature("TYP.f32")
def test_f32_repr_round_trips():
    for v in (0.1, 0.2, 1 / 3, 123.456, 3.4e38, 1.17549435e-38):
        f = ts.to_f32(v)
        assert ts.to_f32(float(ts.f32_repr(f))) == f


# ------------------------------------------------------------ conversions


@feature("TYP.cast")
@pytest.mark.parametrize(
    "payload, kind, target, result",
    [
        (1000, ts.INT, "Short", -24),          # int -> int wraps
        (3.9, ts.FLOAT, "Long", 3),             # truncates toward zero
        (-3.9, ts.FLOAT, "Long", -3),
        (float("nan"), ts.FLOAT, "Integer", 0),
        (float("inf"), ts.FLOAT, "Short", 127),  # clamps then wraps
        (float("-inf"), ts.FLOAT, "Short", -128),
        (5, ts.INT, "Double", 5.0),
        (16777217, ts.INT, "Float", 16777216.0),
    ],
)
def test_convert_numeric(payload, kind, target, result):
    assert ts.convert_numeric(payload, kind, target) == result


@feature("TYP.annotations")
@pytest.mark.parametrize(
    "value, is_float, target, result",
    [
        (5, False, "Short", (5, None)),
        (200, False, "Short", (None, "range")),
        (5, False, "Double", (None, "kind")),
        (5.0, True, "Long", (None, "kind")),
        (2.5, True, "Double", (2.5, None)),
    ],
)
def test_context_literal_is_kind_strict(value, is_float, target, result):
    assert ts.context_literal(value, is_float, target) == result
