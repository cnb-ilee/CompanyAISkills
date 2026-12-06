"""
KwickPOS Image Renamer (ID to Category_ItemName)
=================================================

Description:
    Renames downloaded KwickPOS menu item images (e.g., `15.jpg`, `57.jpg`) to
    `<Category>_<ItemName>.jpg` by reading the `KwickPOS-ID`, `Category Name`,
    and `Item Name` columns from a KwickPOS menu export file (`.csv` or `.xlsx`).

Key Features & Workflow:
    1. Multi-Section / Multi-Sheet Parsing:
       Scans the KwickPOS menu export (which contains separate sections for
       Categories, Items, and Modifiers) and locates the Items table header
       (`KwickPOS-ID`, `Category Name`, `Item Name`).
    2. Safe Filename Sanitization:
       Replaces or removes characters that are invalid in Windows/macOS/Linux
       filenames (such as `/`, `\\`, `:`, `*`, `?`, `"`, `<`, `>`, `|`).
    3. Collision & Missing-ID Protection:
       - Skips image files whose numeric ID is not found in the menu export.
       - Avoids overwriting existing files if two items share the same name
         by appending `_<ID>` when needed.
    4. Dry-Run Preview:
       Supports `--dry-run` to preview all renames before modifying any files.

Requirements:
    - Python 3.8+ (no extra packages required for `.csv` files)
    - `openpyxl` (`pip install openpyxl`) if reading `.xlsx` Excel files directly.

Usage:
    python RenameImages.py <image_folder> <menu_file> [--dry-run]

Examples:
    python RenameImages.py woodamkoreanbbq_Images woodam_menu.csv
    python RenameImages.py woodamkoreanbbq_Images woodam_menu.xlsx --dry-run
"""

import argparse
import csv
import os
import re
from typing import Dict, Iterable, List, Tuple


def sanitize_filename(text: str) -> str:
    """Sanitize a string so it is safe to use in Windows/POSIX filenames."""
    # Replace slashes with hyphens so names like "Coffee/Tea" stay readable
    cleaned = text.strip().replace("/", "-").replace("\\", "-")
    # Remove other illegal filename characters and control chars
    cleaned = re.sub(r'[<>:"|?*\x00-\x1f]', "", cleaned)
    # Collapse consecutive whitespace
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    # Strip trailing dots/spaces (disallowed on Windows)
    cleaned = cleaned.rstrip(". ")
    return cleaned


def load_items_from_rows(rows: Iterable[List[str]]) -> Dict[str, Tuple[str, str]]:
    """
    Scan rows from a KwickPOS export and extract {kwickpos_id: (category, item_name)}
    from the Items section (identified by KwickPOS-ID, Category Name, Item Name).
    """
    items: Dict[str, Tuple[str, str]] = {}
    in_items_section = False
    id_idx = cat_idx = item_idx = -1

    for row in rows:
        cells = [str(c).strip() if c is not None else "" for c in row]
        if not any(cells):
            continue

        # Detect the Items header row
        if "KwickPOS-ID" in cells and "Category Name" in cells and "Item Name" in cells:
            in_items_section = True
            id_idx = cells.index("KwickPOS-ID")
            cat_idx = cells.index("Category Name")
            item_idx = cells.index("Item Name")
            continue

        # Stop if another section header starts
        if in_items_section and "KwickPOS-ID" in cells:
            in_items_section = False
            continue

        if in_items_section:
            max_idx = max(id_idx, cat_idx, item_idx)
            if len(cells) <= max_idx:
                continue
            item_id = cells[id_idx]
            category = cells[cat_idx]
            item_name = cells[item_idx]

            if item_id.isdigit() and category and item_name:
                items[item_id] = (category, item_name)

    return items


def load_menu_items(menu_path: str) -> Dict[str, Tuple[str, str]]:
    """Load KwickPOS item mappings from a .csv or .xlsx file."""
    ext = os.path.splitext(menu_path)[1].lower()

    if ext == ".csv":
        with open(menu_path, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            return load_items_from_rows(reader)

    if ext in (".xlsx", ".xlsm"):
        try:
            import openpyxl
        except ImportError as exc:
            raise RuntimeError(
                "Reading .xlsx files requires openpyxl. Install it with: pip install openpyxl"
            ) from exc

        wb = openpyxl.load_workbook(menu_path, read_only=True, data_only=True)
        try:
            items: Dict[str, Tuple[str, str]] = {}
            for sheet in wb.worksheets:
                sheet_items = load_items_from_rows(sheet.iter_rows(values_only=True))
                items.update(sheet_items)
            return items
        finally:
            wb.close()

    raise ValueError(f"Unsupported menu file format '{ext}'. Use .csv or .xlsx.")


def rename_images(image_folder: str, menu_path: str, dry_run: bool = False) -> None:
    """Rename <ID>.<ext> images in image_folder to <Category>_<ItemName>.<ext>."""
    if not os.path.isdir(image_folder):
        raise FileNotFoundError(f"Image folder not found: {image_folder}")
    if not os.path.isfile(menu_path):
        raise FileNotFoundError(f"Menu file not found: {menu_path}")

    items = load_menu_items(menu_path)
    if not items:
        raise ValueError(
            "No items found in menu file. Ensure it contains 'KwickPOS-ID', 'Category Name', and 'Item Name' columns."
        )

    print(f"Loaded {len(items)} menu items from '{menu_path}'.")
    print(f"Scanning '{image_folder}'{' (DRY RUN)' if dry_run else ''}...\n")

    renamed = 0
    skipped = 0

    for filename in sorted(os.listdir(image_folder)):
        stem, ext = os.path.splitext(filename)
        if not stem.isdigit():
            continue

        if stem not in items:
            print(f"[SKIP] {filename}: ID {stem} not found in menu file")
            skipped += 1
            continue

        category, item_name = items[stem]
        safe_cat = sanitize_filename(category)
        safe_item = sanitize_filename(item_name)
        base_new_name = f"{safe_cat}_{safe_item}"
        target_name = f"{base_new_name}{ext.lower()}"

        src_path = os.path.join(image_folder, filename)
        dst_path = os.path.join(image_folder, target_name)

        # Avoid overwriting an existing file with a different ID
        if os.path.exists(dst_path) and os.path.abspath(src_path) != os.path.abspath(dst_path):
            target_name = f"{base_new_name}_{stem}{ext.lower()}"
            dst_path = os.path.join(image_folder, target_name)

        print(f"[RENAME] {filename} -> {target_name}")
        if not dry_run:
            os.rename(src_path, dst_path)
        renamed += 1

    print("\n========== SUMMARY ==========")
    print(f"Renamed: {renamed}")
    print(f"Skipped: {skipped}")
    print("=============================")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Rename downloaded KwickPOS <ID>.jpg images to <Category>_<ItemName>.jpg."
    )
    parser.add_argument("image_folder", help="Folder containing <ID>.jpg images.")
    parser.add_argument("menu_file", help="Path to KwickPOS menu export (.csv or .xlsx).")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview renames without modifying any files.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    rename_images(args.image_folder, args.menu_file, dry_run=args.dry_run)
