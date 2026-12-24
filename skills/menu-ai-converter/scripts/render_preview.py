#!/usr/bin/env python3
"""
Build a self-contained HTML preview of a menu tree JSON.

    python render_preview.py path/to/menu.json [-o out.html]

Writes <menu>.preview.html next to the JSON (or to -o), with the menu embedded in a
copy of ../viewer/menu-viewer.html, so it opens straight from disk in any browser:
no server, no install, no network. Prints the file path and its file:// URL.

If the JSON does not parse, the preview shows the line and column of the error and
the script exits with status 1. Standard library only.
"""
import argparse
import datetime
import json
import pathlib
import sys

TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "viewer" / "menu-viewer.html"
PLACEHOLDER = "__MENU_JSON__"


def main() -> int:
    ap = argparse.ArgumentParser(description="Render a menu tree JSON into a standalone HTML preview.")
    ap.add_argument("json", help="menu tree JSON file")
    ap.add_argument("-o", "--out", help="output .html (default: <json name>.preview.html next to the JSON)")
    args = ap.parse_args()

    src = pathlib.Path(args.json).resolve()
    out = pathlib.Path(args.out).resolve() if args.out else src.with_name(src.stem + ".preview.html")
    meta = {
        "source": src.name,
        "path": str(src),
        "generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
    }

    error = None
    try:
        menu = json.loads(src.read_text(encoding="utf-8-sig"))
        payload = {"__meta__": meta, "menu": menu}
    except FileNotFoundError:
        print(f"Menu JSON not found: {src}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        error = f"JSON error at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        payload = {"__meta__": meta, "__error__": error}

    # "<" only occurs inside JSON strings, where < is equivalent; this keeps
    # "</script>" or "<!--" in menu text from breaking out of the script tag.
    data = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
    template = TEMPLATE.read_text(encoding="utf-8")
    if PLACEHOLDER not in template:
        print(f"Viewer template is missing its data placeholder: {TEMPLATE}", file=sys.stderr)
        return 2
    out.write_text(template.replace(PLACEHOLDER, data, 1), encoding="utf-8")

    print(out)
    print(out.as_uri())
    if error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
