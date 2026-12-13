# Session handoff

Read this first in every new session; rewrite it at the end of a session when asked for a handoff.

Last updated: 2026-12-13

## Goal right now

Maintain the CompanyAISkills repo of reusable AI skills (`skills/`) and their generated web versions (`web/`).
Standing constraints: see [AGENTS.md](AGENTS.md) — skills only (programs go to CompanyTools), no secrets or customer data, regenerate `web/` after any skill change, update [README.md](README.md) when skills change.

## Where things stand

- Branch: `main`, starting from a single initial-release commit tagged `v1.0.0` (2026-12-13).
- Every skill is at version 1.0.0.

## Next steps

1. Start the next task from the user's request.

## Open questions

None.

## Gotchas

- `install.ps1` replaces existing junctions but skips real folders with the same name; remove those by hand first.
- After editing a `SKILL.md`, run `python build_web.py`, or the tests fail.
