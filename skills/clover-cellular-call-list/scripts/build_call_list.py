"""Build the Clover cellular data call list (.xlsx) from a JSON file of rows.

Usage:  python build_call_list.py rows.json output.xlsx

rows.json is a list of objects whose keys are the column names in COLUMNS.
Missing keys are left blank. Requires openpyxl (pip install openpyxl).
"""

from __future__ import annotations

import json
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

COLUMNS = [
    ("MID", 9),
    ("Merchant (your list)", 28),
    ("Zoho Account Name", 38),
    ("Name Match", 22),
    ("Contact Phone (Zoho)", 18),
    ("Other Phones (tickets/comments)", 28),
    ("Source of Other Phones", 45),
    ("Cellular / Wireless Manager History", 60),
    ("Zoho Account Link", 16),
]
LINK_COL = "Zoho Account Link"


def build(rows: list[dict], out: str) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Clover Cellular Call List"
    ws.append([name for name, _ in COLUMNS])

    header_fill = PatternFill("solid", fgColor="1F4E78")
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for i, (_, width) in enumerate(COLUMNS, 1):
        ws.column_dimensions[get_column_letter(i)].width = width

    yellow = PatternFill("solid", fgColor="FFF2CC")
    link_idx = [name for name, _ in COLUMNS].index(LINK_COL)
    match_idx = [name for name, _ in COLUMNS].index("Name Match")

    for row in rows:
        ws.append([str(row.get(name, "") or "") for name, _ in COLUMNS])
        cells = ws[ws.max_row]
        for cell in cells:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        if not str(cells[match_idx].value).startswith("Yes"):
            for cell in cells:
                cell.fill = yellow
        link = cells[link_idx]
        if link.value:
            link.hyperlink = link.value
            link.value = "Open in Zoho"
            link.font = Font(color="0563C1", underline="single")

    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    wb.save(out)


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        rows = json.load(f)
    build(rows, sys.argv[2])
    print(f"Wrote {len(rows)} rows to {sys.argv[2]}")


if __name__ == "__main__":
    main()
