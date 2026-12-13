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
- **Regenerate web versions:** `.venv\Scripts\python build_web.py` (writes `web/<skill-name>.md` from each `SKILL.md`)
- **Check skills:** `.venv\Scripts\pytest -q` (validates each `SKILL.md` frontmatter, README catalog entries, and that `web/` is up to date; run before committing)

## Project Structure
- `skills/<skill-name>/` — One folder per skill: `SKILL.md` plus optional `scripts/`, `templates/`, `references/`
- `web/` — Generated single-file versions of each skill for web chat users (`build_web.py`)
- `docs/` — Maintenance notes
- `.agents/rules/` — Workspace-level agent rules and conventions

## Guardrails & Conventions
1. **Skills only:** Put programs, scripts and packages in CompanyTools, not here. A skill may include small helper scripts in its own `scripts/` folder.
2. **Catalog in README:** When a skill is added, renamed or removed, update the AI Skills table in `README.md` with a 1–2 sentence description.
3. **Never commit secrets or customer data:** No `.env`, API tokens, merchant IDs, or real customer details in skills or examples.
4. **Versioning:** Keep a semantic version (`version: x.y.z`) in each skill's `SKILL.md` frontmatter and update `README.md` when bumping it.
5. **Linking:** After adding a skill, run `.\install.ps1` to link it into every agent.
6. **Web versions:** `web/` is generated — never edit it by hand. After any `SKILL.md` change, run `python build_web.py` and commit the result. When adding or removing a skill, also update the tables in `README.md` and `web/README.md`. Write skills so they still work in a web chat: anything a `scripts/` file does should be described in plain words in the skill, so the web version can tell the AI to do it by hand.
7. **No `$` before digits in a skill:** Claude Code replaces `$0`, `$1`, … with the words typed after the skill name, so write prices as `1.50`, not `$1.50` (a test enforces this).

## Version Control
- Default branch: `main`
- `origin` = personal dev repo (`ilsun-lee/CompanyAISkills`); everyday commits use the personal identity (global `user.name`/`user.email`).
- `company` = company release repo (`cnb-ilee/CompanyAISkills`); it only receives release snapshot commits authored with the company identity, made by `promote.ps1` in the release-check skill. Never `git push company main` — the pre-push guard blocks personal commits there.
- Keep commits focused.
