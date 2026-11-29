#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract text and tables from a PDF with pdfplumber.

Usage:
    python pdf_extract.py file.pdf                      # text of every page
    python pdf_extract.py file.pdf --pages 1-3,7        # some pages (1-based)
    python pdf_extract.py file.pdf --tables             # tables too, as Markdown
    python pdf_extract.py file.pdf --tables --csv-dir tables   # one CSV per table
    python pdf_extract.py file.pdf --layout             # keep column positions
    python pdf_extract.py file.pdf --json --out file.json

Pages without a text layer (scans, photos) are listed at the end. This script
does not do OCR; it reports those pages instead of guessing their content.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    sys.exit("pdfplumber is not installed. Run: python -m pip install pdfplumber")


def parse_pages(spec, total):
    """'1-3,7' -> [0, 1, 2, 6]. Pages are 1-based in the spec."""
    if not spec:
        return list(range(total))
    pages = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            first, last = part.split("-", 1)
            first = int(first) if first else 1
            last = int(last) if last else total
        else:
            first = last = int(part)
        if first < 1 or last > total or first > last:
            sys.exit(f"Page range '{part}' is outside 1-{total}")
        pages.extend(range(first - 1, last))
    return pages


def clean(cell):
    return "" if cell is None else str(cell).replace("\n", " ").strip()


def markdown_table(rows):
    width = max(len(r) for r in rows)
    rows = [[clean(c).replace("|", "\\|") for c in r] + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(rows[0]) + " |", "|" + " --- |" * width]
    lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Extract text and tables from a PDF.")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--pages", help="Pages to read, e.g. 1-3,7 (default: all)")
    parser.add_argument("--tables", action="store_true", help="Also extract tables")
    parser.add_argument("--csv-dir", type=Path, help="With --tables: write each table to a CSV file in this folder")
    parser.add_argument("--layout", action="store_true", help="Keep the horizontal layout of the text (columns, forms)")
    parser.add_argument("--password", default=None, help="Password for an encrypted PDF")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of text")
    parser.add_argument("--out", type=Path, help="Write to this file (UTF-8) instead of the screen")
    args = parser.parse_args()

    if not args.pdf.is_file():
        sys.exit(f"File not found: {args.pdf}")
    try:
        pdf = pdfplumber.open(str(args.pdf), password=args.password)
    except Exception as exc:
        sys.exit(f"Could not open {args.pdf}: {type(exc).__name__}: {exc} (encrypted files need --password)")

    result = {"file": str(args.pdf), "page_count": len(pdf.pages), "pages": [], "pages_without_text": []}
    with pdf:
        for index in parse_pages(args.pages, len(pdf.pages)):
            page = pdf.pages[index]
            text = page.extract_text(layout=args.layout) or ""
            entry = {"page": index + 1, "text": text}
            if not text.strip():
                result["pages_without_text"].append(index + 1)
                entry["images"] = len(page.images)
            if args.tables:
                entry["tables"] = [
                    [[clean(c) for c in row] for row in table]
                    for table in page.extract_tables() if table
                ]
            result["pages"].append(entry)

    csv_files = []
    if args.tables and args.csv_dir:
        args.csv_dir.mkdir(parents=True, exist_ok=True)
        for entry in result["pages"]:
            for number, table in enumerate(entry["tables"], 1):
                path = args.csv_dir / f"page{entry['page']:03d}_table{number}.csv"
                with path.open("w", newline="", encoding="utf-8-sig") as handle:
                    csv.writer(handle).writerows(table)
                csv_files.append(str(path))
        result["csv_files"] = csv_files

    if args.json:
        output = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    else:
        parts = []
        for entry in result["pages"]:
            parts.append(f"===== page {entry['page']} of {result['page_count']} =====")
            parts.append(entry["text"] if entry["text"].strip() else "[no text layer on this page]")
            for number, table in enumerate(entry.get("tables", []), 1):
                parts.append(f"\n--- table {number} on page {entry['page']} ---")
                parts.append(markdown_table(table))
            parts.append("")
        if result["pages_without_text"]:
            parts.append(
                "Pages without a text layer (probably scanned; OCR would be needed): "
                + ", ".join(str(n) for n in result["pages_without_text"])
            )
        if csv_files:
            parts.append("CSV files: " + ", ".join(csv_files))
        output = "\n".join(parts) + "\n"

    if args.out:
        args.out.write_text(output, encoding="utf-8", newline="\n")
        print(f"Wrote {args.out}")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(output)


if __name__ == "__main__":
    main()
