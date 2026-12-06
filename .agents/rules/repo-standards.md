# Repository Standards

- **Script Header Standard:** Every new or updated script under `src/` must have a detailed header comment/docstring at the very top explaining its purpose, dependencies, configuration, and usage examples.
- **Per-Project Isolation:** Place each distinct tool or script family in its own subfolder under `src/<project_name>/` and each AI skill in `skills/<skill-name>/SKILL.md`.
- **Keep README Synced:** Update the catalog tables in `README.md` with a 1–2 sentence description whenever projects, skills, or docs are added or moved.
- **No Artifacts in Git:** Never force-add build outputs (`dist/`, `build/`, `*.exe`, `*.spec`) or downloaded media (`*_Images/`).
- **Per-Project & Per-Skill Versioning:** Track each `src/<project_name>/` version in its own `version.py` (`__version__`) and each skill's version in `SKILL.md` YAML frontmatter (`version: x.y.z`).
