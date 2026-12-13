"""Checks that every skill under skills/ has a valid SKILL.md.

What it checks, for each folder in skills/:
- a SKILL.md file exists and starts with a YAML frontmatter block (--- ... ---)
- `name` matches the folder name
- `description` is present and non-empty
- `version` is a semantic version (MAJOR.MINOR.PATCH)
- the README.md skill catalog links to the skill
- no "$" followed by a digit (Claude Code would replace it with typed arguments)

Requirements: Python 3.10+ and pytest (no other dependencies).
Run from the repo root:  pytest -q
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")

SKILL_DIRS = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())


def read_frontmatter(skill_md: Path) -> dict[str, str]:
    """Return the simple `key: value` pairs from a SKILL.md frontmatter block."""
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0].strip() == "---", f"{skill_md} must start with '---'"
    try:
        end = lines.index("---", 1)
    except ValueError:
        pytest.fail(f"{skill_md} frontmatter has no closing '---'")
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" in line and not line.startswith((" ", "\t")):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields


def test_skills_exist() -> None:
    assert SKILL_DIRS, "skills/ should contain at least one skill folder"


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=lambda p: p.name)
def test_skill_frontmatter(skill_dir: Path) -> None:
    skill_md = skill_dir / "SKILL.md"
    assert skill_md.is_file(), f"{skill_dir.name} is missing SKILL.md"
    fm = read_frontmatter(skill_md)
    assert fm.get("name") == skill_dir.name, "name must match the folder name"
    assert fm.get("description"), "description must not be empty"
    assert SEMVER.match(fm.get("version", "")), "version must be MAJOR.MINOR.PATCH"


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=lambda p: p.name)
def test_no_argument_placeholders(skill_dir: Path) -> None:
    """Claude Code replaces $0, $1, ... in a skill with the words typed after the
    skill name, so "$1.50" turns into "<word>.50". Write amounts without the "$"."""
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    hits = sorted(set(re.findall(r"\$\d+", text)))
    assert not hits, f"remove the '$' before digits (Claude Code treats them as argument slots): {hits}"


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=lambda p: p.name)
def test_skill_listed_in_readme(skill_dir: Path) -> None:
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert f"./skills/{skill_dir.name}/SKILL.md" in readme, "add the skill to the README catalog"
