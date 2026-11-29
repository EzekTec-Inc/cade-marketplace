#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Turn a CSV file into a tidy .xlsx sheet.

Usage:
    python csv_to_xlsx.py data.csv data.xlsx
    python csv_to_xlsx.py data.csv data.xlsx --sheet-name Orders --delimiter ";" --encoding cp1252
    python csv_to_xlsx.py data.csv data.xlsx --all-text

The first row becomes a bold, frozen header with a filter. Columns get widths
that fit their content. Numbers and ISO dates (2025-03-31) become real numbers
and dates; values that would lose information stay text: anything with a
leading zero (00123), digit strings longer than 15 characters (card or account
numbers), and anything that does not parse cleanly. The summary printed at the
end says what was converted, so it can be checked.
"""

import argparse
import csv
import datetime as dt
import re
import sys
from pathlib import Path

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
except ImportError:
    sys.exit("openpyxl is not installed. Run: python -m pip install openpyxl")

INT = re.compile(r"-?(0|[1-9]\d*)")
FLOAT = re.compile(r"-?(0|[1-9]\d*)\.\d+([eE][-+]?\d+)?")
DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
DATETIME = re.compile(r"(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?")


def read_text(path, encoding):
    data = path.read_bytes()
    for candidate in ([encoding] if encoding else ["utf-8-sig", "cp1252"]):
        try:
            return data.decode(candidate), candidate
        except UnicodeDecodeError:
            continue
    sys.exit(f"Could not decode {path}; give --encoding (tried {encoding or 'utf-8-sig, cp1252'})")


def convert(text):
    """Return (value, kind) where kind is 'int', 'float', 'date', 'datetime', 'text' or 'empty'."""
    value = text.strip()
    if value == "":
        return None, "empty"
    if INT.fullmatch(value) and len(value.lstrip("-")) <= 15:
        return int(value), "int"
    if FLOAT.fullmatch(value) and len(value) <= 17:
        return float(value), "float"
    match = DATETIME.fullmatch(value)
    if match:
        try:
            parts = [int(p) if p else 0 for p in match.groups()]
            return dt.datetime(*parts), "datetime"
        except ValueError:
            return text, "text"
    match = DATE.fullmatch(value)
    if match:
        try:
            return dt.date(*(int(p) for p in match.groups())), "date"
        except ValueError:
            return text, "text"
    return text, "text"


def main():
    parser = argparse.ArgumentParser(description="Turn a CSV file into a tidy .xlsx sheet.")
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("xlsx_file", type=Path)
    parser.add_argument("--sheet-name", default="Data")
    parser.add_argument("--delimiter", help="Field separator (default: detected)")
    parser.add_argument("--encoding", help="Text encoding (default: UTF-8, then Windows-1252)")
    parser.add_argument("--all-text", action="store_true", help="Keep every value as text")
    args = parser.parse_args()

    if not args.csv_file.is_file():
        sys.exit(f"File not found: {args.csv_file}")
    if args.xlsx_file.suffix.lower() != ".xlsx":
        sys.exit("The output file name must end in .xlsx")
    text, encoding = read_text(args.csv_file, args.encoding)
    delimiter = args.delimiter
    if not delimiter:
        try:
            delimiter = csv.Sniffer().sniff(text[:20000], delimiters=",;\t|").delimiter
        except csv.Error:
            delimiter = ","
    rows = list(csv.reader(text.splitlines(keepends=True), delimiter=delimiter))
    rows = [row for row in rows if any(cell.strip() for cell in row)]
    if not rows:
        sys.exit("The CSV file has no rows")

    wb = Workbook()
    ws = wb.active
    ws.title = args.sheet_name[:31]
    width = max(len(row) for row in rows)
    kinds = {}
    widths = [0] * width
    for r, row in enumerate(rows, 1):
        for c in range(width):
            raw = row[c] if c < len(row) else ""
            if r == 1 or args.all_text:
                value, kind = (raw if raw != "" else None), "text"
            else:
                value, kind = convert(raw)
                if kind != "empty":
                    kinds.setdefault(c, {}).setdefault(kind, 0)
                    kinds[c][kind] += 1
            cell = ws.cell(row=r, column=c + 1, value=value)
            if kind == "date":
                cell.number_format = "yyyy-mm-dd"
            elif kind == "datetime":
                cell.number_format = "yyyy-mm-dd hh:mm"
            widths[c] = max(widths[c], len(raw))

    header_fill = PatternFill("solid", start_color="FF1F3A5F")
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for c, chars in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(c)].width = min(max(chars + 2, 8), 60)

    args.xlsx_file.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(args.xlsx_file))

    shown = repr(delimiter)
    print(f"Wrote {args.xlsx_file}: {len(rows) - 1} data rows, {width} columns "
          f"(read as {encoding}, delimiter {shown})")
    for c in range(width):
        name = rows[0][c] if c < len(rows[0]) else f"column {c + 1}"
        summary = ", ".join(f"{count} {kind}" for kind, count in sorted(kinds.get(c, {}).items())) or "no values"
        print(f"  {get_column_letter(c + 1)} {name!r}: {summary}")


if __name__ == "__main__":
    main()
