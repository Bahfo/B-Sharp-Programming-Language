"""Standard library modules, loaded the way programs load them."""

import pytest

from utilities.harness import REPO_ROOT, run

STD = REPO_ROOT / "StdLib"
feature = pytest.mark.feature


def use(module, body):
    return run(f'using "{STD / module}"\n{body}')


@feature("STD.stdio")
@pytest.mark.parametrize(
    "call, out",
    [("print(1, 2, 3)", "123\n"), ('print("x")', "x\n"), ("print()", ""),
     ('print("a", 1, true)', "a1true\n"), ("print(5)", "5\n"),
     # print is variadic: a list argument is one value, printed whole
     ("print([1, 2])", "[1, 2]\n"),
     ('print(1, 2, 3, sep = ", ")', "1, 2, 3\n"), ('print("a", end = "")', "a"),
     ('print("a", "b", sep = "-", end = "!\\n")', "a-b!\n"),
     ('var xs = [1, 2]\nprint(xs..., sep = "+")', "1+2\n")],
)
def test_stdio_print(call, out):
    outcome = use("StdIO/stdi.bsharp", call)
    assert outcome.ok, outcome.describe()
    assert outcome.stdout == out


@feature("STD.math")
@pytest.mark.parametrize(
    "name, value",
    [("M_PIl", 3.141592653589793), ("M_Euler", 2.718281828459045),
     ("M_SQRT2l", 1.4142135623730951), ("M_TAU", 6.283185307179586),
     ("M_PHIl", 1.618033988749895), ("M_LN2l", 0.6931471805599453)],
)
def test_math_constants(name, value):
    outcome = use("StdMath/math.bsharp", name)
    assert outcome.ok, outcome.describe()
    assert float(outcome.value_repr) == value


@feature("STD.math")
def test_math_constants_are_const():
    assert use("StdMath/math.bsharp", "M_PIl = 3.0").error_code == "MOD002"


@feature("STD.math")
def test_math_module_is_type_enforced():
    outcome = use("StdMath/math.bsharp", "M_PIl.type")
    assert outcome.value_repr == '"Double"'


@feature("STD.f90")
def test_f90_module_loads_and_exports_nothing():
    outcome = use("StdFortran/f90.bsharp", "1")
    assert outcome.ok, outcome.describe()


@feature("STD.empty_modules")
@pytest.mark.parametrize(
    "rel", ["StdIO/istream.bsharp", "StdIO/ostream.bsharp", "StdIO/stdo.bsharp"]
)
def test_empty_modules_load_but_provide_nothing(rel):
    assert (STD / rel).read_text().strip() == ""
    assert use(rel, "7").value_repr == "7"


@feature("STD.empty_modules")
def test_non_bsharp_stdlib_parts_are_placeholders():
    assert (STD / "CPP_Core/CMakeLists.txt").read_text().strip() == ""
    net = (STD / "StdNet/stdnet.py").read_text()
    assert all(l.startswith("#") or not l.strip() for l in net.splitlines())
