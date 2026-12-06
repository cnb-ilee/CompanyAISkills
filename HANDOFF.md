# Session handoff

Read this first in every new session; rewrite it at the end of a session when asked for a handoff.

Last updated: 2026-12-06

## Goal right now

Maintain the HelpfulScript monorepo of Python utilities, reusable AI skills, and docs, now retrofitted with the cross-agent `handoff` workflow.
Standing constraints: see [AGENTS.md](AGENTS.md) — never commit `.env`, API tokens, `dist/`, `build/`, `*.exe`, or `*_Images/`; update [README.md](README.md) when adding projects under `src/`, skills under `skills/`, or docs under `docs/`.

## Where things stand

- Branch: `main` (remote `origin/main`, up to date at `f772713`).
- Done: Standardized packaging, `__main__` entrypoints, unit tests, and docs (`git log -n 5 --oneline`); added `## Session handoff` to [AGENTS.md](AGENTS.md) and bootstrapped `HANDOFF.md`.
- Checks: `python -m unittest discover -s tests -v` passed (12 tests in 0.051s, OK).

## Next steps

1. Start the next task from the user's request, or inspect `src/`, `skills/`, and `docs/` as needed.

## Open questions

None.

## Gotchas

- PowerShell syntax check: pass explicit paths to `python -m py_compile` (for example `src/kwickpos_image_downloader/*.py`).
- Bumping `src/kwickpos_image_downloader/version.py` on `main` triggers `.github/workflows/release-kwickpos-image-downloader.yml` to build and publish `KwickPOSImageDownloader.exe` to GitHub Releases.
- Run tests from the repo root with `python -m unittest discover -s tests -v` (editable install via `python -m pip install --no-build-isolation -e .` if imports fail).
