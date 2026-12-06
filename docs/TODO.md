# HelpfulScript — TODO & Maintenance Notes

## Completed
- [x] Standardized Python packaging with `pyproject.toml` (`src/` layout + console script entrypoints).
- [x] Added `__main__.py` entrypoints for both `clover_customer_export` and `kwickpos_image_downloader`.
- [x] Added root `.env.example` and unit tests under `tests/` (`unittest`) for core non-API logic.
- [x] Verified `korean-pos-merchant-support` skill and global junction at `%USERPROFILE%\.agents\skills\korean-pos-merchant-support`.

## Backlog
- [ ] Add optional `.xlsx` workbook fixture test for `load_menu_items` using `openpyxl`.
- [ ] Add GitHub Actions test job to run `python -m unittest discover -s tests -v` on pull requests and pushes to `main`.
