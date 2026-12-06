# Helpful Scripts & Tools

A private repository of practical scripts, utilities, skills, and automation notes for daily work.

> **Script Header Standard**: Every script in this repository must include a detailed header comment block at the very top explaining what the script does, its dependencies/requirements, and how to configure and run it.

## Available Scripts

| Script | Description |
| :--- | :--- |
| [`DownloadImage.py`](./DownloadImage.py) | Downloads menu and product images sequentially from KwickPOS / KwickMenu online ordering endpoints using CLI parameters for store name and start/end number range. Features rate limiting, image validation, and automatic skipping of already downloaded files. |
| [`RenameImages.py`](./RenameImages.py) | Renames downloaded KwickPOS `<ID>.jpg` images to `<Category>_<ItemName>.jpg` using a KwickPOS menu export (`.csv` or `.xlsx`). Safely sanitizes filenames, handles duplicate names, and supports `--dry-run` previews. |

## Skills & Technical Notes

| File | Description |
| :--- | :--- |
| [`korean_pos_merchant_support_skill.md`](./korean_pos_merchant_support_skill.md) | AI skill prompt that turns rough POS ISO agent notes into polite, step-by-step Korean SMS/KakaoTalk and email messages for older Korean business owners. Includes a plain-language hardware glossary and automatically fills in missing troubleshooting steps. |
| [`clover_customer_export_conversation_notes.md`](./clover_customer_export_conversation_notes.md) | Technical reference and handoff checklist for exporting large (~110,000) Clover POS customer lists. Covers dashboard timeout limitations, REST API pagination (`limit`/`offset`), rate-limit handling, and admin token permissions. |

## Repository Guidelines

1. **Header Documentation**: Always maintain a detailed docstring at the top of every new or updated script.
2. **Catalog in README**: Keep the tables above updated with each script or markdown file's name and a 1–2 sentence description.
