"""Checks the single-file web versions of the skills (web/<skill-name>.md).

What it checks:
- every skill has an up-to-date web file and no web file is left over
  from a removed skill (same as `python build_web.py --check`)
- a skill's scripts/ are listed with "do it yourself" instructions and its
  references/ are inlined, using a temporary sample skill

Requirements: Python 3.10+ and pytest.
Run from the repo root:  pytest -q
If the first test fails, run `python build_web.py` and commit the web/ changes.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import build_web  # noqa: E402


def test_web_versions_up_to_date() -> None:
    assert build_web.main(["--check"]) == 0, "web/ is out of date: run `python build_web.py`"


def test_web_readme_lists_every_skill() -> None:
    web_readme = (REPO_ROOT / "web" / "README.md").read_text(encoding="utf-8")
    for skill_dir in build_web.skill_dirs():
        assert f"./{skill_dir.name}.md" in web_readme, f"add {skill_dir.name} to web/README.md"


def test_render_includes_scripts_and_references(tmp_path: Path) -> None:
    skill = tmp_path / "sample-skill"
    (skill / "scripts").mkdir(parents=True)
    (skill / "references").mkdir()
    (skill / "SKILL.md").write_text(
        "---\nname: sample-skill\nversion: 2.1.0\ndescription: Does a sample thing.\n---\n\n"
        "# Sample Skill\n\nRun `scripts/count.py` on the file.\n",
        encoding="utf-8",
    )
    (skill / "scripts" / "count.py").write_text(
        '"""Count the rows in a CSV file and print the total."""\nimport csv\n', encoding="utf-8"
    )
    (skill / "references" / "glossary.md").write_text("POS = point of sale\n", encoding="utf-8")

    text = build_web.render(skill)

    assert text.startswith("<!-- Generated from skills/sample-skill/SKILL.md")
    assert "# Sample Skill" in text and "· v2.1.0" in text
    assert "**What it does:** Does a sample thing." in text
    assert "---\nname:" not in text, "frontmatter must not leak into the web file"
    assert "## Steps that use scripts in the desktop version" in text
    assert "`scripts/count.py`: Count the rows in a CSV file and print the total." in text
    assert "## Appendix: `references/glossary.md`" in text and "POS = point of sale" in text
