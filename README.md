# Helpful Scripts & Tools

A private repository of practical scripts, utilities, skills, and automation notes for daily work.

> **Script Header Standard**: Every script in this repository must include a detailed header comment block at the very top explaining what the script does, its dependencies/requirements, and how to configure and run it.

## Available Scripts

| Script | Description |
| :--- | :--- |
| [`kwickpos_gui.py`](./kwickpos_gui.py) | Desktop GUI (and `.exe` entrypoint) for downloading KwickPOS / KwickMenu images with customer name, range (default 1–200), and optional Excel/CSV menu file. Rejects placeholder images under 50 bytes and stops gracefully after 10 consecutive missing/invalid images. |
| [`kwickpos_downloader.py`](./kwickpos_downloader.py) | Reusable core downloader engine for KwickPOS images with `<50`-byte placeholder filtering, rate-limit protection, and progress/cancellation callbacks. |
| [`kwickpos_menu.py`](./kwickpos_menu.py) | Reusable parser for KwickPOS `.csv`/`.xlsx` menu exports that extracts `Category Name` and `Item Name` strictly from the Items table (`KwickPOS-ID`) and sanitizes filenames. |
| [`DownloadImage.py`](./DownloadImage.py) | CLI wrapper around `kwickpos_downloader` and `kwickpos_menu` for downloading KwickPOS images from the terminal. |
| [`RenameImages.py`](./RenameImages.py) | CLI utility to rename already-downloaded KwickPOS `<ID>.jpg` images to `<Category>_<ItemName>.jpg` using a KwickPOS `.csv` or `.xlsx` menu export. |

## Skills & Technical Notes

| File | Description |
| :--- | :--- |
| [`korean_pos_merchant_support_skill.md`](./korean_pos_merchant_support_skill.md) | AI skill prompt that turns rough POS ISO agent notes into polite, step-by-step Korean SMS/KakaoTalk and email messages for older Korean business owners. Includes a plain-language hardware glossary and automatically fills in missing troubleshooting steps. |
| [`clover_customer_export_conversation_notes.md`](./clover_customer_export_conversation_notes.md) | Technical reference and handoff checklist for exporting large (~110,000) Clover POS customer lists. Covers dashboard timeout limitations, REST API pagination (`limit`/`offset`), rate-limit handling, and admin token permissions. |

## Repository Guidelines

1. **Header Documentation**: Always maintain a detailed docstring at the top of every new or updated script.
2. **Catalog in README**: Keep the tables above updated with each script or markdown file's name and a 1–2 sentence description.
