"""Module system: lexer + parser path resolution + interpreter module loading."""

import pytest

from utilities.checks import expect_error, expect_value
from utilities.harness import run

pytestmark = pytest.mark.feature("RUN.imports", "PAR.using")


@pytest.fixture
def modules(tmp_path):
    files = {
        "lib.bsharp": "var a = 1\nfn g() { return 2 }\nconst K = 10\n",
        "dA.bsharp": 'using "lib.bsharp"\nvar da = 1\n',
        "dB.bsharp": 'using "lib.bsharp"\nvar db = 1\n',
        "circ1.bsharp": 'using "circ2.bsharp"\nvar c1 = 1\n',
        "circ2.bsharp": 'using "circ1.bsharp"\nvar c2 = 1\n',
        "self.bsharp": 'using "self.bsharp"\n',
        "bad.bsharp": "var x = 1 / 0\n",
        "syn.bsharp": "var y = (\n",
        "enf.bsharp": "!pragma enforce\nvar q = 1\n",
        "prec.bsharp": "!pragma precision 1\nfn third() { return 1.0 / 3.0 }\n",
        "cont.bsharp": "container K2 { var v = 1 }\n",
        "st.bsharp": "struct S { var a = 1 }\n",
        "counter.bsharp": '__writeln("loaded")\nvar n = 0\n',
        "sub/inner.bsharp": "var inner = 5\n",
        "sub/rel.bsharp": 'using "inner.bsharp"\nvar rel = inner + 1\n',
        "notbs.txt": "var txt = 3\n",
    }
    for name, text in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    return tmp_path


def main_in(modules, source, **kw):
    """Runs `source` as if it were modules/main.bsharp (relative imports)."""
    return run(source, file_name=str(modules / "main.bsharp"), **kw)


@pytest.mark.parametrize(
    "src, value",
    [
        ('using "lib.bsharp"\na + g() + K', "13"),
        ('using "lib"\na', "1"),                                  # extension optional
        ('using "lib.bsharp:a"\na', "1"),
        ('using "lib.bsharp:a,g"\na + g()', "3"),
        ('using "lib.bsharp:a"\nusing "lib.bsharp:g"\na + g()', "3"),
        ('using "lib.bsharp"\nusing "lib.bsharp"\na', "1"),        # idempotent
        ('using "lib.bsharp"\na = 7\nusing "lib.bsharp"\na', "7"),
        ('using "dA.bsharp"\nusing "dB.bsharp"\nda + db', "2"),    # diamond
        ('using "dA.bsharp"\nusing "lib.bsharp"\nda + a', "2"),
        ('using "sub/rel.bsharp"\nrel', "6"),                      # module-relative
        ('using "cont.bsharp"\nK2::v', "1"),
        ('using "st.bsharp"\nS().a', "1"),
        ('fn f() { using "lib.bsharp"\nreturn a }\nf()', "1"),
        ('using "notbs.txt"\ntxt', "3"),
        ('using "lib.bsharp:"\n1', "1"),
    ],
)
def test_successful_imports(modules, src, value):
    outcome = main_in(modules, src)
    assert outcome.ok, outcome.describe()
    assert outcome.value_repr == value


@pytest.mark.parametrize(
    "src, code",
    [
        ('using "lib.bsharp:zz"', "RUN020"),
        ('using "lib.bsharp:a:b"', "RUN020"),
        ('using "dA.bsharp:a"', "RUN020"),        # imported names are not re-exported
        ('using "dA.bsharp"\na', "ASN003"),
        ('using "circ1.bsharp"', "IMP001"),
        ('using "self.bsharp"', "IMP001"),
        ('using "missing.bsharp"', "RUN026"),
        ('using "bad.bsharp"', "RUN100"),
        ('using "syn.bsharp"', "SYN007"),
        ('using "enf.bsharp"', "SYN075"),         # importee keeps its own pragmas
        ('var a = 5\nusing "lib.bsharp"', "ASN001"),
        ('using "lib.bsharp"\ng = 5', "ASN005"),         # imported fn keeps its type
        ('using "lib.bsharp"\nK = 11', "MOD002"),
    ],
)
def test_import_errors(modules, src, code):
    outcome = main_in(modules, src)
    assert outcome.internal_error is None
    assert outcome.error_code == code, outcome.describe()


def test_module_body_runs_once(modules):
    outcome = main_in(modules, 'using "counter.bsharp"\nusing "counter.bsharp"\nn')
    assert outcome.ok and outcome.stdout == "loaded\n"


def test_imported_values_are_copies(modules):
    (modules / "listmod.bsharp").write_text("var L = [1, 2]\n")
    outcome = main_in(modules, 'using "listmod.bsharp"\nL[0] = 9\nusing "listmod.bsharp"\nL')
    assert outcome.ok and outcome.value_repr == "[9, 2]"


def test_importer_pragmas_do_not_leak_into_module(modules):
    # main enforces types; the module (no pragma) may still use untyped vars
    outcome = main_in(modules, '!pragma enforce\nusing "lib.bsharp"\nvar r : Integer = a\nr')
    assert outcome.ok and outcome.value_repr == "1"


def test_module_precision_applies_to_its_own_code(modules):
    outcome = main_in(modules, 'using "prec.bsharp"\n__writeln(third())')
    assert outcome.ok, outcome.describe()
    # returned values come to rest under the callee's precision (1 decimal)
    assert outcome.stdout == "0.3\n"


def test_import_error_reports_the_module_location(modules):
    outcome = main_in(modules, 'using "bad.bsharp"')
    assert outcome.error.pos_start.file_name.endswith("bad.bsharp")
    assert outcome.error_line == 1


def test_using_requires_a_resolvable_path_at_parse_time(modules):
    outcome = main_in(modules, '__writeln("x")\nusing "missing.bsharp"')
    assert outcome.error_code == "RUN026" and outcome.stdout == ""
