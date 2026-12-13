# CompanyAISkills — Agent Instructions

A private collection of reusable AI skills for POS merchant support work. Programs and scripts do not belong here; they live in the separate CompanyTools repository.

## Session handoff

`HANDOFF.md` carries the state of the work from one session to the next, for any agent.

- At the start of a session, read `HANDOFF.md` before anything else and continue from its
  "Next steps". Open other files only when a step points to them.
- When the user asks for a handoff ("handoff", "update the handoff", "wrap up", or `/handoff`),
  rewrite `HANDOFF.md` in place with the sections Goal right now, Where things stand, Next steps,
  Open questions and Gotchas. Keep it under about 80 lines, link to files rather than copying
  them, drop anything finished, update "Last updated", and never record secrets or one-time codes.

## Tech Stack
- **Content:** Markdown AI skills (`SKILL.md` with YAML frontmatter)
- **Tooling:** PowerShell (`install.ps1` links skills with directory junctions)

## Standard Commands
- **Link all skills into agents:** `.\install.ps1` (targets `%USERPROFILE%\.agents\skills` and `%USERPROFILE%\.claude\skills`)
- **Check skills:** `.venv\Scripts\pytest -q` (validates each `SKILL.md` frontmatter and README catalog entry; run before committing)

## Project Structure
- `skills/<skill-name>/` — One folder per skill: `SKILL.md` plus optional `scripts/`, `templates/`, `references/`
- `docs/` — Maintenance notes
- `.agents/rules/` — Workspace-level agent rules and conventions

## Guardrails & Conventions
1. **Skills only:** Put programs, scripts and packages in CompanyTools, not here. A skill may include small helper scripts in its own `scripts/` folder.
2. **Catalog in README:** When a skill is added, renamed or removed, update the AI Skills table in `README.md` with a 1–2 sentence description.
3. **Never commit secrets or customer data:** No `.env`, API tokens, merchant IDs, or real customer details in skills or examples.
4. **Versioning:** Keep a semantic version (`version: x.y.z`) in each skill's `SKILL.md` frontmatter and update `README.md` when bumping it.
5. **Linking:** After adding a skill, run `.\install.ps1` to link it into every agent.

## Version Control
- Default branch: `main`
- `origin` = personal dev repo (`ilsun-lee/CompanyAISkills`); `company` = company release repo (`cnb-ilee/CompanyAISkills`). Push to `company` only for vetted releases.
- Keep commits focused.
