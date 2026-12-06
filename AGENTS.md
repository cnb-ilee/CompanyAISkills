# HelpfulScript — Agent Instructions

A private monorepo of practical work scripts, small desktop utilities, reusable AI skills, and technical reference notes.

## Tech Stack
- **Primary Languages / Runtime:** Python 3.14+ (Tkinter GUI, CLI utilities), Markdown (AI skills & docs)
- **Package Manager:** `pip` (`python -m pip`)
- **Packaging:** `PyInstaller` (for standalone Windows `.exe` builds)

## Standard Commands
- **Install dependencies:** `python -m pip install requests openpyxl pyinstaller`
- **Run KwickPOS GUI:** `python src/kwickpos_image_downloader/kwickpos_gui.py`
- **Run KwickPOS CLI:** `python src/kwickpos_image_downloader/DownloadImage.py <store_name> [start] [end] [--menu <file>]`
- **Build Windows `.exe`:** `python -m PyInstaller --noconfirm --onefile --windowed --paths src/kwickpos_image_downloader --name KwickPOSImageDownloader src/kwickpos_image_downloader/kwickpos_gui.py`
- **Run Clover Exporter:** `python src/clover_customer_export/export_customers.py -m <MERCHANT_ID> --test`
- **Run Clover Importer:** `python src/clover_customer_export/import_customers.py -i <FILE> --dry-run`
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
