"""SDK templates, the D SDK build, the project template and the VSCode plugin."""

import json
import re
import shutil
import subprocess

import pytest

from B_Sharp import tokens as T
from utilities.harness import REPO_ROOT, run

feature = pytest.mark.feature
SDK = REPO_ROOT / "SDK"
VSCODE = REPO_ROOT / "Plugins/VSCode/bsharp-language-support"


def sdk_templates():
    text = (SDK / "Utils/scan.d").read_text()
    return re.findall(r'q"BSHARP\n(.*?)\nBSHARP"', text, flags=re.S)


@feature("SDK.templates")
def test_sdk_has_two_bsharp_templates():
    assert len(sdk_templates()) == 2


@feature("SDK.templates")
@pytest.mark.parametrize("index", [0, 1])
def test_sdk_templates_are_valid_bsharp(index):
    outcome = run(sdk_templates()[index])
    assert outcome.ok, outcome.describe()


@feature("SDK.templates")
def test_main_template_prints_hello():
    outcome = run(sdk_templates()[0])
    assert outcome.stdout == "Hello, B# World!\n"


@feature("SDK.templates")
def test_project_init_template_is_valid():
    outcome = run((REPO_ROOT / ".bsharp/__init__.bsharp").read_text() + "\nInitializeComponents()")
    assert outcome.ok, outcome.describe()


@feature("SDK.templates")
def test_sdk_config_template_is_json():
    text = (SDK / "Utils/scan.d").read_text()
    config = re.search(r'q"JSON\n(.*?)\nJSON"', text, flags=re.S).group(1)
    assert json.loads(config)["entry"] == "main.bsharp"


@feature("SDK.build")
def test_sdk_builds_with_dub(tmp_path):
    dub = shutil.which("dub")
    if dub is None:
        pytest.skip("environment: D toolchain (dub) not installed; SDK build not testable")
    work = tmp_path / "SDK"
    shutil.copytree(SDK, work)
    proc = subprocess.run([dub, "build", "--quiet"], cwd=work, capture_output=True, text=True,
                          timeout=600)
    assert proc.returncode == 0, proc.stderr
    exe = work / "bsharp"
    help_out = subprocess.run([str(exe), "help"], capture_output=True, text=True, timeout=60)
    assert help_out.returncode == 0 and "bsharp init" in help_out.stdout


@feature("PLG.vscode")
def test_vscode_manifest():
    pkg = json.loads((VSCODE / "package.json").read_text())
    lang = pkg["contributes"]["languages"][0]
    assert ".bsharp" in lang["extensions"]
    grammar = pkg["contributes"]["grammars"][0]
    assert (VSCODE / grammar["path"]).exists()


@feature("PLG.vscode")
@pytest.mark.parametrize("name", ["syntaxes/bsharp.tmLanguage.json", "snippets/bsharp.json",
                                  "language-configuration.json"])
def test_vscode_files_are_valid_json(name):
    json.loads((VSCODE / name).read_text())


@feature("PLG.vscode")
def test_vscode_grammar_knows_every_keyword():
    text = (VSCODE / "syntaxes/bsharp.tmLanguage.json").read_text()
    missing = [k for k in T.KEYWORDS
               if not re.search(r"(?<![A-Za-z_])" + re.escape(k) + r"(?![A-Za-z_])", text)]
    assert not missing


@feature("PLG.vscode")
def test_vscode_snippet_bodies_lex():
    from utilities.harness import lex

    snippets = json.loads((VSCODE / "snippets/bsharp.json").read_text())
    bad = []
    for name, snip in snippets.items():
        body = snip["body"]
        body = "\n".join(body) if isinstance(body, list) else body
        # replace tab-stops with their text: `${1:x}` -> x, `${1|a,b|}` -> a, `$1` -> x
        body = re.sub(r"\$\{\d+\|([^,|]*)[^}]*\}", r"\1", body)
        body = re.sub(r"\$\{\d+:([^}]*)\}", r"\1", body)
        body = re.sub(r"\$\{?\d+\}?", "x", body)
        _, err = lex(body)
        if err is not None:
            bad.append(f"{name}: {err.error_code}")
    assert not bad, bad
