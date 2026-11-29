#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Describe an .xlsx workbook: sheets, sizes, first rows, formulas and problems.

Usage:
    python xlsx_inspect.py book.xlsx
    python xlsx_inspect.py book.xlsx --rows 20 --sheet Sales
    python xlsx_inspect.py book.xlsx --json --out book.json

For every sheet it reports the used range, frozen panes, merged ranges, tables,
charts, the first rows (formulas shown as written), how many formulas there
are, and three kinds of problem:

  - formulas that refer to a sheet that does not exist
  - formulas whose saved result is an error (#REF!, #DIV/0!, #NAME?, ...)
  - formulas with no saved result at all

openpyxl never calculates. Saved results exist only if Excel, LibreOffice or a
similar program last saved the file; a file written by openpyxl has none until
it is opened and saved in such a program.
"""

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

try:
    from openpyxl import load_workbook
except ImportError:
    sys.exit("openpyxl is not installed. Run: python -m pip install openpyxl")

ERRORS = {"#REF!", "#DIV/0!", "#NAME?", "#VALUE!", "#N/A", "#NUM!", "#NULL!"}
SHEET_REF = re.compile(r"(?:'((?:[^']|'')+)'|([A-Za-z_][A-Za-z0-9_.]*))!")


def show(value):
    if value is None:
        return ""
    if isinstance(value, (dt.datetime, dt.date, dt.time)):
        return value.isoformat()
    return value


def strip_strings(formula):
    """Remove double-quoted string literals so their content is not read as references."""
    return re.sub(r'"(?:[^"]|"")*"', '""', formula)


def inspect_sheet(ws, ws_values, sheet_names, max_rows):
    info = {
        "name": ws.title,
        "state": ws.sheet_state,
        "used_range": ws.dimensions,
        "rows": ws.max_row,
        "columns": ws.max_column,
        "frozen_panes": ws.freeze_panes,
        "merged_ranges": [str(r) for r in ws.merged_cells.ranges][:20],
        "tables": [f"{t.name} {t.ref}" for t in ws.tables.values()],
        "charts": len(getattr(ws, "_charts", [])),
        "auto_filter": ws.auto_filter.ref or None,
    }
    formulas = 0
    missing_sheet, error_results, no_result = [], [], []
    lowered = {name.lower() for name in sheet_names}
    for row in ws.iter_rows():
        for cell in row:
            value = cell.value
            if cell.data_type != "f" and not (isinstance(value, str) and value.startswith("=")):
                continue
            formulas += 1
            text = value if isinstance(value, str) else getattr(value, "text", str(value))
            for quoted, plain in SHEET_REF.findall(strip_strings(text)):
                ref = (quoted or plain).replace("''", "'")
                if "]" in ref:           # reference to another workbook
                    continue
                if ref.lower() not in lowered:
                    missing_sheet.append(f"{cell.coordinate}: {text} (no sheet named {ref!r})")
            cached = ws_values[cell.coordinate].value
            if cached is None:
                no_result.append(cell.coordinate)
            elif isinstance(cached, str) and cached in ERRORS:
                error_results.append(f"{cell.coordinate}: {text} -> {cached}")
    info["formulas"] = formulas
    info["formulas_referring_to_missing_sheets"] = missing_sheet[:50]
    info["formulas_with_error_results"] = error_results[:50]
    info["formulas_without_saved_result"] = len(no_result)
    info["first_rows"] = [
        [show(cell.value if not hasattr(cell.value, "text") else cell.value.text) for cell in row]
        for row in ws.iter_rows(min_row=1, max_row=min(ws.max_row, max_rows))
    ]
    return info


def main():
    parser = argparse.ArgumentParser(description="Describe an .xlsx workbook.")
    parser.add_argument("xlsx", type=Path)
    parser.add_argument("--sheet", help="Only this sheet")
    parser.add_argument("--rows", type=int, default=10, help="Rows to show from the top of each sheet (default 10)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out", type=Path, help="Write to this file (UTF-8) instead of the screen")
    args = parser.parse_args()

    if not args.xlsx.is_file():
        sys.exit(f"File not found: {args.xlsx}")
    if args.xlsx.suffix.lower() == ".xls":
        sys.exit("Old .xls files are not supported by openpyxl. Ask for .xlsx, or read it with pandas and the xlrd package.")
    try:
        wb = load_workbook(str(args.xlsx))                    # formulas as written
        wb_values = load_workbook(str(args.xlsx), data_only=True)   # last saved results
    except Exception as exc:
        sys.exit(f"Could not open {args.xlsx}: {type(exc).__name__}: {exc}")

    names = wb.sheetnames
    if args.sheet and args.sheet not in names:
        sys.exit(f"No sheet named {args.sheet!r}. Sheets: {names}")
    result = {
        "file": str(args.xlsx),
        "sheets": names,
        "defined_names": sorted(wb.defined_names.keys()),
        "details": [
            inspect_sheet(wb[name], wb_values[name], names, args.rows)
            for name in names if not args.sheet or name == args.sheet
        ],
    }

    if args.json:
        output = json.dumps(result, indent=2, ensure_ascii=False, default=str) + "\n"
    else:
        lines = [f"{result['file']}: sheets {names}"]
        if result["defined_names"]:
            lines.append(f"defined names: {result['defined_names']}")
        for info in result["details"]:
            lines.append("")
            lines.append(f"## {info['name']} ({info['state']}): {info['used_range']}, "
                         f"{info['rows']} rows x {info['columns']} columns")
            for key in ("frozen_panes", "auto_filter"):
                if info[key]:
                    lines.append(f"{key.replace('_', ' ')}: {info[key]}")
            if info["merged_ranges"]:
                lines.append(f"merged: {info['merged_ranges']}")
            if info["tables"]:
                lines.append(f"tables: {info['tables']}")
            if info["charts"]:
                lines.append(f"charts: {info['charts']}")
            lines.append(f"formulas: {info['formulas']}; without a saved result: {info['formulas_without_saved_result']}")
            for label, key in (("PROBLEM, missing sheet", "formulas_referring_to_missing_sheets"),
                               ("PROBLEM, error result", "formulas_with_error_results")):
                for item in info[key]:
                    lines.append(f"{label}: {item}")
            for number, row in enumerate(info["first_rows"], 1):
                lines.append(f"{number:>4} | " + " | ".join(str(v) for v in row))
        output = "\n".join(lines) + "\n"

    if args.out:
        args.out.write_text(output, encoding="utf-8", newline="\n")
        print(f"Wrote {args.out}")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(output)


if __name__ == "__main__":
    main()
