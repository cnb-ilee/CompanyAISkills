# HelpfulScript

A private monorepo of practical scripts, small desktop utilities, reusable AI skills, and technical reference notes for daily work.

> **Script Header Standard**: Every script in this repository must include a detailed header comment block at the very top explaining what the script does, its dependencies/requirements, and how to configure and run it.

## Tech Stack
- Python 3.14+ (`requests`, `openpyxl`, `tkinter`, `PyInstaller`)
- Markdown AI Skills & Documentation

## Getting Started

```powershell
# Install packages & console scripts in editable mode
python -m pip install --no-build-isolation -e .

# Run the KwickPOS Image Downloader GUI (or: kwickpos-gui)
python -m kwickpos_image_downloader

# Run unit tests
python -m unittest discover -s tests -v

# Or build the standalone Windows .exe (outputs to dist/KwickPOSImageDownloader.exe)
python -m PyInstaller --noconfirm --onefile --windowed --paths src/kwickpos_image_downloader --name KwickPOSImageDownloader src/kwickpos_image_downloader/kwickpos_gui.py
```

Console scripts installed by `pyproject.toml`:
- `kwickpos-gui`, `kwickpos-download`, `kwickpos-rename`
- `clover-export`, `clover-import`

## Available Projects (`src/`)

### KwickPOS Image Downloader ([`src/kwickpos_image_downloader/`](./src/kwickpos_image_downloader/)) — `v1.0.1`
| File | Description |
| :--- | :--- |
| [`kwickpos_gui.py`](./src/kwickpos_image_downloader/kwickpos_gui.py) | Desktop GUI (and `.exe` entrypoint) for downloading KwickPOS / KwickMenu images with customer name, range (default 1–200), and optional Excel/CSV menu file. Rejects placeholder images under 50 bytes and stops gracefully after 10 consecutive missing/invalid images. |
| [`kwickpos_downloader.py`](./src/kwickpos_image_downloader/kwickpos_downloader.py) | Reusable core downloader engine for KwickPOS images with `<50`-byte placeholder filtering, rate-limit protection, and progress/cancellation callbacks. |
| [`kwickpos_menu.py`](./src/kwickpos_image_downloader/kwickpos_menu.py) | Reusable parser for KwickPOS `.csv`/`.xlsx` menu exports that extracts `Category Name` and `Item Name` strictly from the Items table (`KwickPOS-ID`) and sanitizes filenames. |
| [`DownloadImage.py`](./src/kwickpos_image_downloader/DownloadImage.py) | CLI wrapper around `kwickpos_downloader` and `kwickpos_menu` for downloading KwickPOS images from the terminal. |
| [`RenameImages.py`](./src/kwickpos_image_downloader/RenameImages.py) | CLI utility to rename already-downloaded KwickPOS `<ID>.jpg` images to `<Category>_<ItemName>.jpg` using a KwickPOS `.csv` or `.xlsx` menu export. |

### Clover Customer Export ([`src/clover_customer_export/`](./src/clover_customer_export/)) — `v1.0.0`
| File | Description |
| :--- | :--- |
| [`clover_client.py`](./src/clover_customer_export/clover_client.py) | Dependency-free Clover REST API v3 client, `.env` loader, and exponential-backoff retry utilities. |
| [`export_customers.py`](./src/clover_customer_export/export_customers.py) | Resumable Clover customer exporter for 100k+ records with clean filtering and 80k-row CSV chunking. |
| [`import_customers.py`](./src/clover_customer_export/import_customers.py) | Resumable, rate-limited Clover customer importer with a mandatory 3-record test gate and bounded concurrency. |

## AI Skills (`skills/`)

| Skill | Version | Description |
| :--- | :--- | :--- |
| [`korean-pos-merchant-support`](./skills/korean-pos-merchant-support/SKILL.md) | `1.0.0` | AI skill prompt that turns rough POS ISO agent notes into polite, step-by-step Korean SMS/KakaoTalk and email messages for older Korean business owners. Includes a plain-language hardware glossary and automatically fills in missing troubleshooting steps. Linked globally via junction at `%USERPROFILE%\.agents\skills\korean-pos-merchant-support`. |

## Technical Notes & Docs (`docs/`)

| Document | Description |
| :--- | :--- |
| [`clover_customer_export_conversation_notes.md`](./docs/clover_customer_export_conversation_notes.md) | Technical reference and handoff checklist for exporting large (~110,000) Clover POS customer lists. Covers dashboard timeout limitations, REST API pagination (`limit`/`offset`), rate-limit handling, and admin token permissions. |
| [`TODO.md`](./docs/TODO.md) | Repository maintenance checklist and backlog items. |

## Project Structure

```text
HelpfulScript/
├── AGENTS.md                           # Cross-agent instructions, commands & guardrails
├── README.md                           # Master catalog & getting-started guide
├── pyproject.toml                      # Package metadata, dependencies & console scripts
├── .env.example                        # Template environment variables for Clover tools
├── .gitignore                          # Excludes build/, dist/, *.exe, *_Images/, secrets
├── .agents/
│   └── rules/                          # Workspace-level agent rules
├── docs/                               # Architecture notes & technical references
├── skills/                             # Reusable AI skills (one folder per skill)
│   └── korean-pos-merchant-support/
├── src/                                # Installable Python packages (one folder per project)
│   ├── clover_customer_export/
│   └── kwickpos_image_downloader/
└── tests/                              # Unit tests for core non-API logic
```
