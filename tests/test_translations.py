"""Translated method texts: laid over the English entry, never ahead of it."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from methodos import mcp_tools
from methodos.guide import parse_guide
from methodos.models import Method
from methodos.translations import Translation, source_hash, translation_problems
from tests.test_audit_catalog import audit_catalog

REPO = Path(__file__).parent.parent
METHODS = REPO / "methods"
SHIPPED = sorted(METHODS.glob("translations/*/*.json"))


@pytest.fixture
def swot(tmp_path):
    """A catalog of one translated and one untranslated method."""
    d = tmp_path / "methods"
    (d / "translations" / "de").mkdir(parents=True)
    for name in ("SWOT.json", "SWOT.md", "RACI_Matrix.json", "RACI_Matrix.md"):
        shutil.copy(METHODS / name, d / name)
    shutil.copy(METHODS / "translations/de/SWOT.json", d / "translations/de/SWOT.json")
    return d


def _run(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(REPO / "scripts" / script), *args], capture_output=True, text=True
    )


def _add_a_pitfall(methods_dir: Path) -> None:
    md = methods_dir / "SWOT.md"
    text = md.read_text(encoding="utf-8")
    md.write_text(text.replace("## Common pitfalls\n\n", "## Common pitfalls\n\n- New\n"), "utf-8")


@pytest.mark.parametrize("path", SHIPPED, ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_shipped_translations_line_up(path):
    method = Method.model_validate_json((METHODS / path.name).read_text(encoding="utf-8"))
    guide = parse_guide((METHODS / f"{path.stem}.md").read_text(encoding="utf-8"))
    tr = Translation.model_validate_json(path.read_text(encoding="utf-8"))
    assert translation_problems(tr, method, guide) == []


def test_get_method_in_german(swot):
    en = mcp_tools.get_method(method_id="SWOT", methods_dir=swot)
    de = mcp_tools.get_method(method_id="SWOT", methods_dir=swot, lang="de")
    assert (en.language, en.name) == ("en", "SWOT Analysis")
    assert (de.language, de.name) == ("de", "SWOT-Analyse (SWOT Analysis)")
    assert de.guide.steps[0].text != en.guide.steps[0].text
    assert de.documentation == en.documentation
    assert [s.url for s in de.guide.see_also] == [s.url for s in en.guide.see_also]


def test_untranslated_method_stays_english(swot):
    de = mcp_tools.get_method(method_id="RACI_Matrix", methods_dir=swot, lang="de")
    assert de == mcp_tools.get_method(method_id="RACI_Matrix", methods_dir=swot)


def test_list_methods_says_which_names_are_translated(swot):
    listed = mcp_tools.list_methods(methods_dir=swot, lang="de").methods
    assert {m.id: m.language for m in listed} == {"SWOT": "de", "RACI_Matrix": "en"}


def test_translation_that_no_longer_lines_up_is_not_served(swot):
    assert _run("validate_methods.py", "--methods-dir", str(swot)).returncode == 0
    _add_a_pitfall(swot)
    assert mcp_tools.get_method(method_id="SWOT", methods_dir=swot, lang="de").language == "en"
    failed = _run("validate_methods.py", "--methods-dir", str(swot))
    assert failed.returncode == 1
    assert "pitfalls: 4 entries, the English text has 5" in failed.stderr
    stamped = _run("stamp_translation.py", "de", "SWOT", "--methods-dir", str(swot))
    assert stamped.returncode == 1


def test_reworded_source_is_reported_until_stamped(swot):
    def stale() -> bool:
        found = audit_catalog.audit(methods_dir=swot, feedback_path=None, today=date(2026, 12, 26))
        return "stale-translation" in {f.kind for f in found}

    assert not stale()
    path = swot / "SWOT.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["strengths"][0] = "known everywhere"
    path.write_text(json.dumps(data), encoding="utf-8")
    assert stale()
    # Still better than no German text at all.
    assert mcp_tools.get_method(method_id="SWOT", methods_dir=swot, lang="de").language == "de"
    assert _run("stamp_translation.py", "de", "SWOT", "--methods-dir", str(swot)).returncode == 0
    assert not stale()


def test_hash_ignores_what_is_not_translated():
    method = Method.model_validate_json((METHODS / "SWOT.json").read_text(encoding="utf-8"))
    guide = parse_guide((METHODS / "SWOT.md").read_text(encoding="utf-8"))
    later = method.model_copy(update={"last_reviewed": date(2030, 1, 1)})
    assert source_hash(method, guide) == source_hash(later, guide)
