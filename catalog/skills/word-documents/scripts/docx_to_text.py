#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Print the content of a .docx file as Markdown-like text or JSON.

Body paragraphs and tables are printed in document order. Headings become
'#' lines, list paragraphs become '-' or '1.' lines, tables become pipe tables.

Usage:
    python docx_to_text.py report.docx
    python docx_to_text.py report.docx --headers --out report.md
    python docx_to_text.py report.docx --json --out report.json

Not included (python-docx does not expose them): footnotes, endnotes, text
boxes, tracked-change markup, and images (which are counted, not exported).
"""

import argparse
import json
import re
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.table import Table
except ImportError:
    sys.exit("python-docx is not installed. Run: python -m pip install python-docx")


def paragraph_kind(paragraph):
    """Return ('heading', level) | ('bullet', 0) | ('number', 0) | ('text', 0)."""
    style = paragraph.style.name if paragraph.style is not None else ""
    if style == "Title":
        return "heading", 1
    match = re.fullmatch(r"Heading (\d)", style or "")
    if match:
        return "heading", int(match.group(1))
    if style.startswith("List Bullet"):
        return "bullet", 0
    if style.startswith("List Number"):
        return "number", 0
    return "text", 0


def table_rows(table):
    rows = []
    for row in table.rows:
        cells = []
        seen = set()
        for cell in row.cells:
            # A merged cell is returned once per grid column; keep it once.
            if id(cell._tc) in seen:
                continue
            seen.add(id(cell._tc))
            cells.append(" ".join(p.text for p in cell.paragraphs).strip())
        rows.append(cells)
    return rows


def blocks_of(container):
    """Yield dicts for the paragraphs and tables of a document, header or footer."""
    for item in container.iter_inner_content():
        if isinstance(item, Table):
            yield {"type": "table", "rows": table_rows(item)}
        else:
            kind, level = paragraph_kind(item)
            block = {"type": kind, "text": item.text, "style": item.style.name if item.style is not None else None}
            if kind == "heading":
                block["level"] = level
            yield block


def part_blocks(part, section_index):
    """Blocks of a header or footer, or a note when it has no content of its own."""
    if part.is_linked_to_previous:
        return "(none)" if section_index == 1 else "(same as previous section)"
    return list(blocks_of(part))


def to_markdown(blocks):
    lines = []
    for block in blocks:
        in_list = bool(lines) and lines[-1].startswith(("- ", "1. "))
        if in_list and block["type"] not in ("bullet", "number"):
            lines.append("")
        if block["type"] == "table":
            rows = block["rows"]
            if not rows:
                continue
            width = max(len(r) for r in rows)
            rows = [r + [""] * (width - len(r)) for r in rows]
            esc = lambda s: s.replace("|", "\\|").replace("\n", " ")
            lines.append("| " + " | ".join(esc(c) for c in rows[0]) + " |")
            lines.append("|" + " --- |" * width)
            for r in rows[1:]:
                lines.append("| " + " | ".join(esc(c) for c in r) + " |")
            lines.append("")
        elif block["type"] == "heading":
            lines.append("#" * block["level"] + " " + block["text"])
            lines.append("")
        elif block["type"] == "bullet":
            lines.append("- " + block["text"])
        elif block["type"] == "number":
            lines.append("1. " + block["text"])
        elif block["text"].strip():
            lines.append(block["text"])
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main():
    parser = argparse.ArgumentParser(description="Print a .docx file as text or JSON.")
    parser.add_argument("docx", type=Path)
    parser.add_argument("--headers", action="store_true", help="Also print each section's header and footer")
    parser.add_argument("--json", action="store_true", help="Print structured JSON instead of Markdown-like text")
    parser.add_argument("--out", type=Path, help="Write to this file (UTF-8) instead of the screen")
    args = parser.parse_args()

    if not args.docx.is_file():
        sys.exit(f"File not found: {args.docx}")
    try:
        document = Document(str(args.docx))
    except Exception as exc:  # not a .docx, encrypted, damaged
        sys.exit(f"Could not open {args.docx} as a .docx file: {exc}")

    body = list(blocks_of(document))
    result = {
        "file": str(args.docx),
        "core_properties": {
            "title": document.core_properties.title,
            "author": document.core_properties.author,
        },
        "sections": len(document.sections),
        "inline_images": len(document.inline_shapes),
        "body": body,
    }
    if args.headers:
        result["headers_footers"] = []
        for index, section in enumerate(document.sections, 1):
            result["headers_footers"].append({
                "section": index,
                "header": part_blocks(section.header, index),
                "footer": part_blocks(section.footer, index),
            })

    if args.json:
        text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    else:
        text = to_markdown(body)
        if args.headers:
            for entry in result["headers_footers"]:
                for part in ("header", "footer"):
                    value = entry[part]
                    rendered = value if isinstance(value, str) else to_markdown(value).strip()
                    text += f"\n[section {entry['section']} {part}] {rendered}\n"

    if args.out:
        args.out.write_text(text, encoding="utf-8", newline="\n")
        print(f"Wrote {args.out} ({len(body)} blocks)")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
