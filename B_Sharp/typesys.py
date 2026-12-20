# (C) COPYRIGHT 2026 Gizmo Microsystems - All Rights Reserved.
# The source code of B_Sharp Programming Language.
# The code is guarded and licensed under the GPLv3 License.
# ----------------------------------------------------------------
# Module: typesys.py: Single source of truth for B_Sharp data types.
#
# Every type rule lives here exactly once and is shared by both
# execution routes:
#   * the tree-walking interpreter (simulated LLVM semantics over
#     Python payloads), and
#   * the LLVM compiler backend (real i8/i16/i32/i64/float/double/ptr
#     types plus the %BSValue tagged-union ABI).
#
# B# has two numeric types: a 64-bit signed integer (overflow is an
# error, MTH001) and a 64-bit IEEE-754 float.

import math
import struct

# Type kinds
INT = "int"
FLOAT = "float"
BOOL = "bool"
CHAR = "char"
STRING = "string"
EMPTY = "empty"
NAN = "nan"
INF = "inf"
LIST = "list"
ARRAY = "array"
TUPLE = "tuple"
FUNCTION = "function"
STRUCT = "struct"
ERROR = "error"


class BSharpType:
    """
    Descriptor for one B# data type (name, width, LLVM type,
    ABI tag).
    """

    __slots__ = (
        "name",
        "kind",
        "bits",
        "signed",
        "llvm",
        "rank",
        "tag",
    )

    def __init__(
        self,
        name,
        kind,
        bits=0,
        signed=True,
        llvm="ptr",
        rank=0,
        tag=0,
    ):
        self.name = name
        self.kind = kind
        self.bits = bits
        self.signed = signed
        self.llvm = llvm
        self.rank = rank
        self.tag = tag

    def __repr__(self):
        return f"BSharpType({self.name})"


TYPES = {
    "Integer": BSharpType("Integer", INT, bits=64, signed=True, llvm="i64", rank=4, tag=4),
    "Float": BSharpType("Float", FLOAT, bits=64, llvm="double", rank=6, tag=6),
    "Bool": BSharpType("Bool", BOOL, bits=1, signed=False, llvm="i1", rank=0, tag=7),
    "Char": BSharpType("Char", CHAR, bits=32, signed=False, llvm="i32", rank=0, tag=8),
    "String": BSharpType("String", STRING, llvm="ptr", rank=0, tag=9),
    "Empty": BSharpType("Empty", EMPTY, llvm="i8", rank=0, tag=10),
    "NaN": BSharpType("NaN", NAN, llvm="ptr", rank=0, tag=11),
    "Inf": BSharpType("Inf", INF, llvm="ptr", rank=0, tag=12),
    "List": BSharpType("List", LIST, llvm="ptr", rank=0, tag=13),
    "Array": BSharpType("Array", ARRAY, llvm="ptr", rank=0, tag=14),
    "Tuple": BSharpType("Tuple", TUPLE, llvm="ptr", rank=0, tag=15),
    "Function": BSharpType("Function", FUNCTION, llvm="ptr", rank=0, tag=16),
    "Struct": BSharpType("Struct", STRUCT, llvm="ptr", rank=0, tag=17),
    "Error": BSharpType("Error", ERROR, llvm="ptr", rank=0, tag=18),
}

INT_TYPE_NAMES = ("Integer",)
FLOAT_TYPE_NAMES = ("Float",)
NUMERIC_TYPE_NAMES = INT_TYPE_NAMES + FLOAT_TYPE_NAMES

INT_RANGES = {
    name: (-(1 << (TYPES[name].bits - 1)), (1 << (TYPES[name].bits - 1)) - 1)
    for name in INT_TYPE_NAMES
}

DEFAULT_INT_TYPE = "Integer"
DEFAULT_FLOAT_TYPE = "Float"

CASTABLE_TYPES = NUMERIC_TYPE_NAMES + ("Char", "String", "Bool")


def wrap_signed(value, bits):
    """Two's-complement wrap of an integer to `bits` width (LLVM default)."""
    value = int(value)
    mod = 1 << bits
    value %= mod
    if value >= 1 << (bits - 1):
        value -= mod
    return value


def fits_signed(value, bits):
    """True when a Python int fits the signed `bits`-wide range.

    Used by the checked-arithmetic rules: an integer result that leaves the
    range of its (promoted) type is an overflow, not a wrap.
    """
    value = int(value)
    limit = 1 << (bits - 1)
    return -limit <= value <= limit - 1


def fits_int(type_name, value):
    """True when a Python int fits the range of a fixed-width int type."""
    low, high = INT_RANGES[type_name]
    return low <= int(value) <= high


def normalize_payload(type_name, raw):
    """Fold a raw Python payload into the canonical value for a type."""
    kind = TYPES[type_name].kind
    if kind == INT:
        return wrap_signed(raw, TYPES[type_name].bits)
    if kind == FLOAT:
        return float(raw)
    if kind == BOOL:
        return bool(raw)
    if kind == CHAR:
        text = str(raw)
        return text[0] if text else "\0"
    return raw


def promote(name_a, name_b):
    """Result type of a binary numeric operation.

    same type + same type -> that type; Integer + Float (either order) -> Float.
    """
    if name_a == name_b:
        return name_a
    kind_a = TYPES[name_a].kind
    kind_b = TYPES[name_b].kind
    if {kind_a, kind_b} == {INT, FLOAT}:
        return "Float"
    return None


def convert_numeric(payload, from_kind, target_name):
    """LLVM-equivalent numeric conversion (used by `cast` and builtins).

    int -> int wraps (trunc); float -> float rounds; int -> float converts
    (sitofp rounding); float -> int truncates toward zero then wraps
    (NaN -> 0, infinities clamp to the type range edge before wrapping).
    """
    target = TYPES[target_name]
    if target.kind == INT:
        bits = target.bits
        if from_kind == FLOAT:
            value = float(payload)
            if math.isnan(value):
                return 0
            if math.isinf(value):
                low, high = INT_RANGES[target_name]
                return high if value > 0 else low
            return wrap_signed(math.trunc(value), bits)
        return wrap_signed(int(payload), bits)
    if target.kind == FLOAT:
        try:
            value = float(payload)
        except OverflowError:
            value = math.inf if payload >= 0 else -math.inf
        return value
    raise ValueError(f"not a numeric target: {target_name}")


def context_literal(py_value, is_float, target_name):
    """Type a numeric literal against a declared type (annotation narrowing).

    Kind-strict: an int literal narrows only into an int type, a float
    literal only into a float type. Cross-kind literals are rejected even
    when the value would convert exactly — use `cast` or a correctly
    suffixed literal instead.

    Returns (payload, None) on success or (None, reason) where reason is
    "kind" (int/float kind mismatch) or "range" (out of range).
    Rules:
      int literal -> int type:      allowed iff it fits, else "range"
      int literal -> float type:    rejected ("kind")
      float literal -> float type:  always allowed (fptrunc rounding)
      float literal -> int type:    rejected ("kind")
    """
    target = TYPES[target_name]
    if target.kind == INT:
        if is_float:
            return None, "kind"
        value = int(py_value)
        if fits_int(target_name, value):
            return value, None
        return None, "range"
    if target.kind == FLOAT:
        if not is_float:
            return None, "kind"
        try:
            value = float(py_value)
        except OverflowError:
            value = math.inf if py_value >= 0 else -math.inf
        return value, None
    return None, "range"
