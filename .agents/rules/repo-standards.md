# Repository Standards

- **Skills Only:** Each AI skill lives in `skills/<skill-name>/SKILL.md`. Programs and scripts belong in the CompanyTools repository.
- **Keep README Synced:** Update the AI Skills table in `README.md` with a 1–2 sentence description whenever skills are added, renamed or removed.
- **No Secrets or Customer Data:** Never put `.env` values, tokens, merchant IDs or real customer details in skills or examples.
- **Per-Skill Versioning:** Track each skill's version in its `SKILL.md` YAML frontmatter (`version: x.y.z`).
