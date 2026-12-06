# HelpfulScript — Agent Instructions

A private monorepo of practical work scripts, small desktop utilities, reusable AI skills, and technical reference notes.

## Session handoff

`HANDOFF.md` carries the state of the work from one session to the next, for any agent.

- At the start of a session, read `HANDOFF.md` before anything else and continue from its
  "Next steps". Open other files only when a step points to them.
- When the user asks for a handoff ("handoff", "update the handoff", "wrap up", or `/handoff`),
  rewrite `HANDOFF.md` in place with the sections Goal right now, Where things stand, Next steps,
  Open questions and Gotchas. Keep it under about 80 lines, link to files rather than copying
  them, drop anything finished, update "Last updated", and never record secrets or one-time codes.

## Tech Stack
- **Primary Languages / Runtime:** Python 3.14+ (Tkinter GUI, CLI utilities), Markdown (AI skills & docs)
- **Package Manager:** `pip` (`python -m pip`)
- **Packaging:** `PyInstaller` (for standalone Windows `.exe` builds)

## Standard Commands
- **Install editable package & deps:** `python -m pip install --no-build-isolation -e .`
- **Run unit tests:** `python -m unittest discover -s tests -v`
- **Run KwickPOS GUI:** `kwickpos-gui` (or `python -m kwickpos_image_downloader`)
- **Run KwickPOS CLI:** `kwickpos-download <store_name> [start] [end] [--menu <file>]`
- **Build Windows `.exe`:** `python -m PyInstaller --noconfirm --onefile --windowed --paths src/kwickpos_image_downloader --name KwickPOSImageDownloader src/kwickpos_image_downloader/kwickpos_gui.py`
- **Run Clover Exporter:** `clover-export -m <MERCHANT_ID> --test`
- **Run Clover Importer:** `clover-import -i <FILE> --dry-run`
- **Syntax check:** `python -m py_compile src/kwickpos_image_downloader/*.py` (pass explicit paths in PowerShell)

## Project Structure
- `src/<project_name>/` — Self-contained subfolder per small tool or script project
- `skills/<skill-name>/` — Reusable AI skills (`SKILL.md` + optional `scripts/`, `templates/`)
- `docs/` — Architecture notes, specs, and conversation handoff logs
- `.agents/rules/` — Workspace-level agent rules and conventions

## Guardrails & Conventions
1. **Script Header Standard:** Every script must include a detailed header docstring at the top explaining what it does, its requirements, and how to configure/run it.
2. **Modular Design:** Keep reusable logic (parsers, downloaders, API clients) in separate modules from GUI/CLI entrypoints.
3. **Catalog in README:** Whenever a new project under `src/`, skill under `skills/`, or doc under `docs/` is added, update `README.md` with a 1–2 sentence description.
4. **Never Commit Secrets or Build Artifacts:** Keep `.env`, API tokens, `dist/`, `build/`, `*.exe`, and `*_Images/` untracked via `.gitignore`.
5. **Skill Linking:** When adding a new skill under `skills/<skill-name>/`, link it with `new-project-setup/scripts/link_skill.ps1` if live cross-agent testing is needed.
6. **Independent Versioning:** Keep semantic versions (`MAJOR.MINOR.PATCH`) per project (`src/<project_name>/version.py`) and per skill (`version:` in `skills/<skill-name>/SKILL.md` frontmatter), and update `README.md` when bumping versions. Bumping `src/kwickpos_image_downloader/version.py` on `main` automatically triggers `.github/workflows/release-kwickpos-image-downloader.yml` to build and publish `KwickPOSImageDownloader.exe` to GitHub Releases.

## Version Control
- Default branch: `main` (private GitHub repository)
- Keep commits focused and verify syntax/CLI checks before committing.
