# Foreign Functions Interface for B-Sharp Programming Language
# Written by Bahaa Nofal - 20/12/2026

import ctypes

C_TYPES = {
    "c_int8": (ctypes.c_int8, "int"),
    "c_int16": (ctypes.c_int16, "int"),
    "c_int32": (ctypes.c_int32, "int"),
    "c_int64": (ctypes.c_int64, "int"),
    "c_uint8": (ctypes.c_uint8, "uint"),
    "c_uint16": (ctypes.c_uint16, "uint"),
    "c_uint32": (ctypes.c_uint32, "uint"),
    "c_uint64": (ctypes.c_uint64, "uint"),
    "c_int": (ctypes.c_int, "int"),
    "c_uint": (ctypes.c_uint, "uint"),
    "c_long": (ctypes.c_long, "int"),
    "c_ulong": (ctypes.c_ulong, "uint"),
    "c_size": (ctypes.c_size_t, "uint"),
    "c_float": (ctypes.c_float, "float"),
    "c_double": (ctypes.c_double, "float"),
    "c_bool": (ctypes.c_bool, "bool"),
    "c_string": (ctypes.c_char_p, "string"),
    "Pointer": (ctypes.c_void_p, "pointer"),
    "c_void": (None, "void"),
}


def int_range(c_type):
    """
    (lowest, highest) value an integer C type can hold.
    """
    ctype, kind = C_TYPES[c_type]
    bits = ctypes.sizeof(ctype) * 8
    if kind == "uint":
        return 0, (1 << bits) - 1
    return -(1 << (bits - 1)), (1 << (bits - 1)) - 1


# ----------------------------------------------------------------------
# Runtime: everything below runs when an `extern` block executes or a
# foreign function is called. The parser only needs C_TYPES above.
# ----------------------------------------------------------------------

import ctypes.util
import os
import sys
import threading

from B_Sharp.Errors.errors import RunTimeError
from B_Sharp.ASTNodes.instances import (
    Value,
    Integer,
    Float,
    Boolean,
    String,
    Empty,
    Function,
    type_spelling,
)
from B_Sharp.builtins import BuiltinFunction

INTEGER_MIN, INTEGER_MAX = -(1 << 63), (1 << 63) - 1

# B# type a C type kind accepts, for error messages.
_EXPECTED = {
    "int": "Integer",
    "uint": "Integer",
    "float": "Float",
    "bool": "Bool",
    "string": "String or none",
    "pointer": "Pointer or none",
    "callback": "Function",
}


class Pointer(Value):
    """An opaque C address. Never NULL: a NULL pointer is `none`.

    Pointers compare with `==` / `!=` against other pointers; there is
    no pointer arithmetic.
    """

    def __init__(self, address):
        self.value = address
        self.set_pos()
        self.set_context()

    def _comparison_domain(self):
        return "pointer"

    def is_equal(self, other):
        mismatch = self._domain_mismatch(other)
        if mismatch:
            return None, mismatch
        return Boolean(self.value == other.value), None

    def is_not_equal(self, other):
        mismatch = self._domain_mismatch(other)
        if mismatch:
            return None, mismatch
        return Boolean(self.value != other.value), None

    def true_(self):
        return True

    def __repr__(self):
        return f"<pointer 0x{self.value:x}>"


class CallbackType:
    """A `callback Name(p : c_type) -> c_type` declaration."""

    def __init__(self, name, params, return_type):
        self.name = name
        self.params = params  # [(name, c_type)]
        self.return_type = return_type
        self.cfunctype = ctypes.CFUNCTYPE(
            C_TYPES[return_type][0], *[C_TYPES[t][0] for _, t in params]
        )


def _ffi_error(pos_start, pos_end, code, params):
    return RunTimeError(pos_start, pos_end, code, params)


def to_c(value, c_type, where, fn_name):
    """B# value -> the Python value ctypes passes as `c_type`.

    Returns (converted, (code, params)) where the second item is None on
    success. Integers are range-checked: ctypes would truncate silently.
    """
    ctype, kind = C_TYPES[c_type]

    def wrong_type():
        return None, (
            "RUN159",
            {
                "index": where,
                "name": fn_name,
                "expected": _EXPECTED[kind],
                "type_name": type_spelling(value),
            },
        )

    if kind in ("int", "uint"):
        if not isinstance(value, Integer):
            return wrong_type()
        low, high = int_range(c_type)
        if not low <= value.value <= high:
            return None, (
                "RUN160",
                {"value": value.value, "c_type": c_type, "where": f"argument {where}", "name": fn_name},
            )
        return value.value, None
    if kind == "float":
        if not isinstance(value, Float):  # kind-strict, like annotations
            return wrong_type()
        return value.value, None
    if kind == "bool":
        if not isinstance(value, Boolean):
            return wrong_type()
        return value.value, None
    if kind == "string":
        if isinstance(value, Empty):
            return None, None  # NULL
        if not isinstance(value, String) or "\0" in value.value:
            return wrong_type()
        # Valid for the duration of the call only.
        return value.value.encode("utf-8"), None
    if kind == "pointer":
        if isinstance(value, Empty):
            return None, None
        if not isinstance(value, Pointer):
            return wrong_type()
        return value.value, None
    return wrong_type()


def from_c(raw, c_type, fn_name):
    """ctypes result -> B# value. Returns (value, (code, params) | None)."""
    kind = C_TYPES[c_type][1]
    if kind == "void":
        return Empty(), None
    if kind in ("int", "uint"):
        raw = int(raw)
        if not INTEGER_MIN <= raw <= INTEGER_MAX:  # c_uint64 / c_size above Integer
            return None, (
                "RUN160",
                {"value": raw, "c_type": "Integer", "where": "result", "name": fn_name},
            )
        return Integer(raw), None
    if kind == "float":
        return Float(raw), None
    if kind == "bool":
        return Boolean(bool(raw)), None
    if kind == "string":
        if raw is None:
            return Empty(), None
        return String(raw.decode("utf-8", errors="replace")), None
    if kind == "pointer":
        return (Empty() if not raw else Pointer(raw)), None
    return Empty(), None


# ------------------------------------------------------------ libraries

_LOADED = {}


def load_library(name, base_dir=None):
    """Loads a C library once (cached). Returns ctypes.CDLL or None.

    `"libm"` / `"m"`: found through the system's library search
    (libm.so.6, libm.dylib, m.dll). A file name such as "libgtk-4.so.1"
    is looked for in `base_dir` (the B# file's folder), then by the
    system loader. A name with a path separator is a path; a relative
    one is resolved from `base_dir`.
    """
    has_path = os.sep in name or "/" in name
    is_file_name = name.endswith((".so", ".dll", ".dylib")) or ".so." in name
    candidates = []
    if has_path:
        path = name
        if not os.path.isabs(path) and base_dir:
            path = os.path.join(base_dir, path)
        candidates.append(os.path.normpath(path))
    elif is_file_name:
        # "libgtk-4.so.1": next to the B# file if it is there, otherwise
        # the system loader's search (LD_LIBRARY_PATH, ldconfig, PATH).
        if base_dir and os.path.isfile(os.path.join(base_dir, name)):
            candidates.append(os.path.join(base_dir, name))
        candidates.append(name)
    else:
        short = name[3:] if name.startswith("lib") else name
        found = ctypes.util.find_library(short)
        if found:
            candidates.append(found)
        if sys.platform == "win32":
            candidates.append(f"{short}.dll")
        elif sys.platform == "darwin":
            candidates.append(f"lib{short}.dylib")
        else:
            candidates.append(f"lib{short}.so")
    for path in candidates:
        if path in _LOADED:
            return _LOADED[path]
        try:
            lib = ctypes.CDLL(path)
        except OSError:
            continue
        _LOADED[path] = lib
        return lib
    return None


# ------------------------------------------------------------ calls

# Errors raised inside B# callbacks while C is running. C cannot receive
# a B# error, so the callback returns a default value and the error is
# reported as soon as the outermost foreign call returns.
_PENDING_CALLBACK_ERRORS = []


class ForeignFunction(BuiltinFunction):
    """A C function bound by `extern`. Called like a builtin: positional
    arguments only, so visit_CallNode needs no special case."""

    def __init__(self, name, c_func, params, return_type, callbacks):
        self.c_func = c_func
        self.params = params  # [(name, c_type or callback name)]
        self.return_type = return_type
        self.callbacks = callbacks  # {name: CallbackType}
        self._interpreter = None
        # (id(B# function), callback name) -> (function, ctypes wrapper).
        # Keeps both alive while C may still call them.
        self._wrappers = {}
        c_func.argtypes = [
            callbacks[t].cfunctype if t in callbacks else C_TYPES[t][0]
            for _, t in params
        ]
        c_func.restype = C_TYPES[return_type][0]
        super().__init__(name, self._call)

    def execute(self, args, interpreter, call_pos_start=None, call_pos_end=None):
        self._interpreter = interpreter  # callbacks run B# through it
        return super().execute(args, interpreter, call_pos_start, call_pos_end)

    def _call(self, args, context, call_node):
        pos = (call_node.pos_start, call_node.pos_end)
        if len(args) != len(self.params):
            return None, _ffi_error(
                *pos,
                "RUN162",
                {"name": self.name, "expected": len(self.params), "actual": len(args)},
            )
        c_args = []
        for i, (value, (_, c_type)) in enumerate(zip(args, self.params), start=1):
            if c_type in self.callbacks:
                if not isinstance(value, Function):
                    return None, _ffi_error(
                        *pos,
                        "RUN159",
                        {
                            "index": i,
                            "name": self.name,
                            "expected": "Function",
                            "type_name": type_spelling(value),
                        },
                    )
                c_args.append(self._wrapper(value, self.callbacks[c_type], pos))
                continue
            converted, err = to_c(value, c_type, i, self.name)
            if err:
                return None, _ffi_error(*pos, *err)
            c_args.append(converted)

        mark = len(_PENDING_CALLBACK_ERRORS)
        raw = self.c_func(*c_args)
        if len(_PENDING_CALLBACK_ERRORS) > mark:
            error = _PENDING_CALLBACK_ERRORS[mark]
            del _PENDING_CALLBACK_ERRORS[mark:]
            return None, error

        value, err = from_c(raw, self.return_type, self.name)
        if err:
            return None, _ffi_error(*pos, *err)
        return value.set_context(context).set_pos(*pos), None

    def _wrapper(self, function, cb_type, pos):
        """A C function pointer that runs the B# `function`."""
        key = (id(function), cb_type.name)
        cached = self._wrappers.get(key)
        if cached is not None:
            return cached[1]

        owner_thread = threading.get_ident()
        interpreter = self._interpreter
        default = None if cb_type.return_type == "c_void" else 0

        def run(*raw_args):
            if _PENDING_CALLBACK_ERRORS:
                # An earlier callback in this C call already failed: stop
                # running B# code and let C finish with default results.
                return default
            try:
                if threading.get_ident() != owner_thread:
                    _PENDING_CALLBACK_ERRORS.append(
                        _ffi_error(*pos, "RUN165", {"name": cb_type.name})
                    )
                    return default
                b_args = []
                for raw, (_, c_type) in zip(raw_args, cb_type.params):
                    value, err = from_c(raw, c_type, cb_type.name)
                    if err:
                        _PENDING_CALLBACK_ERRORS.append(_ffi_error(*pos, *err))
                        return default
                    b_args.append(value)
                interpreter._self_stack.append(
                    getattr(function, "container_owner", None)
                )
                interpreter.current_call_depth += 1
                try:
                    result = function.execute(
                        b_args, interpreter, call_pos_start=pos[0], call_pos_end=pos[1]
                    )
                finally:
                    interpreter.current_call_depth -= 1
                    interpreter._self_stack.pop()
                if result.error:
                    _PENDING_CALLBACK_ERRORS.append(result.error)
                    return default
                if cb_type.return_type == "c_void":
                    return None
                converted, err = to_c(result.value, cb_type.return_type, "result", cb_type.name)
                if err:
                    _PENDING_CALLBACK_ERRORS.append(_ffi_error(*pos, *err))
                    return default
                return converted
            except BaseException as exc:  # never let a Python error unwind into C
                _PENDING_CALLBACK_ERRORS.append(
                    _ffi_error(
                        *pos,
                        "RUN130",
                        {"function_name": cb_type.name, "error_details": str(exc)},
                    )
                )
                return default

        wrapper = cb_type.cfunctype(run)
        self._wrappers[key] = (function, wrapper)
        return wrapper

    def __repr__(self):
        return f"<foreign function {self.name}>"
