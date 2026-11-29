---
name: spreadsheets
description: Creates, reads, cleans and edits .xlsx and .csv files with openpyxl and pandas, covering formulas, number formats, styling, conditional formatting, data validation, tables, charts and data analysis.
license: GPL-3.0-or-later
allowed-tools: read_file write_file list_files execute_shell_command
metadata:
  version: "1.0.0"
  author: CADE AGNTS
  category: productivity
  icon: table
---

# Spreadsheets

Work with spreadsheets by running Python through `execute_shell_command`. Two libraries cover the work and both run on Windows, macOS and Linux:

| Library | Licence | Use it for |
|---|---|---|
| openpyxl | MIT | building and editing `.xlsx`: formulas, formats, styles, charts, everything a person will open in Excel |
| pandas | BSD | reading, cleaning, joining, grouping and summarising data; `.csv` in and out |

## Setup

```
python -m pip install openpyxl pandas
```

If the install fails, tell the user the error and stop.

Rules for every task:

- Call `python`, build paths with `pathlib.Path`.
- Never overwrite the user's file. Save under a new name.
- Look before you change: run `scripts/xlsx_inspect.py` on any workbook you were given.
- After saving, reopen the file and check it (see "Check the result").

## The one thing to know about formulas

**openpyxl stores formulas; it never calculates them.** A cell you set to `=SUM(B2:B9)` holds that text and no number until Excel, LibreOffice or a similar program opens the file and saves it. Three consequences:

1. A workbook you just wrote shows correct numbers when the user opens it in Excel, but reading it back in Python gives formulas (or `None` with `data_only=True`), not results. You cannot state a formula's result from the file. Work the figure out in Python as well if you need to quote it, and say which of the two you are quoting.
2. `load_workbook(path, data_only=True)` returns the results saved by the last program that calculated the file. **Saving a workbook opened that way replaces every formula with its last value, for good.** Open with `data_only=True` only to read.
3. Prefer a formula to a number you computed, wherever the user may change the inputs later: totals, percentages, growth, lookups. Put assumptions (rates, thresholds) in their own labelled cells and refer to them, so nothing is buried inside a formula.

Check formulas for mistakes with the bundled script; it flags references to sheets that do not exist, saved error results and formulas that have no saved result:

```
python <path-to-this-skill>/scripts/xlsx_inspect.py book.xlsx
python <path-to-this-skill>/scripts/xlsx_inspect.py book.xlsx --sheet Sales --rows 25
python <path-to-this-skill>/scripts/xlsx_inspect.py book.xlsx --json --out book.json
```

If LibreOffice is installed, it can calculate a workbook without anyone opening it, which lets you read real results back:

```
soffice --headless --convert-to xlsx --outdir recalculated book.xlsx
```

`soffice` is on PATH on most Linux systems. On macOS it is usually `/Applications/LibreOffice.app/Contents/MacOS/soffice` and on Windows `C:\Program Files\LibreOffice\program\soffice.exe`. The copy in `recalculated/` has saved results; inspect that copy and keep delivering your original. If LibreOffice is not there, do not install it unasked; tell the user the formulas were not calculated here.

## Create a workbook

```python
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

out = Path("sales.xlsx")
wb = Workbook()
ws = wb.active
ws.title = "Sales"

# An assumption lives in its own labelled cell
ws["A1"], ws["B1"] = "Tax rate", 0.2
ws["B1"].number_format = "0%"

header_row = 3
ws.append([])
ws.append(["Region", "Units", "Unit price", "Net", "Tax", "Gross", "Status"])
data = [("North", 134, 19.5, "Open"), ("South", 111, 21.0, "Closed"), ("West", 81, 18.25, "Open")]
for region, units, price, status in data:
    r = ws.max_row + 1
    ws.append([region, units, price, f"=B{r}*C{r}", f"=D{r}*$B$1", f"=D{r}+E{r}", status])
first, last = header_row + 1, ws.max_row
total = last + 1
ws.cell(row=total, column=1, value="Total")
for col in "BDEF":
    ws[f"{col}{total}"] = f"=SUM({col}{first}:{col}{last})"

# Styling
header_fill = PatternFill("solid", start_color="FF1F3A5F")
thin = Side(style="thin", color="FFB8C2CC")
for cell in ws[header_row]:
    cell.font = Font(bold=True, color="FFFFFFFF")
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center")
for row in ws.iter_rows(min_row=first, max_row=total, min_col=1, max_col=7):
    for cell in row:
        cell.border = Border(bottom=thin)
for cell in ws[total]:
    cell.font = Font(bold=True)
for row in ws.iter_rows(min_row=first, max_row=total, min_col=3, max_col=6):
    for cell in row:
        cell.number_format = "#,##0.00"
for index, width in enumerate((14, 10, 12, 12, 12, 12, 12), 1):
    ws.column_dimensions[get_column_letter(index)].width = width
ws.freeze_panes = ws.cell(row=first, column=1)

# Highlight large gross amounts; restrict Status to a list
ws.conditional_formatting.add(
    f"F{first}:F{last}",
    CellIsRule(operator="greaterThan", formula=["2500"], fill=PatternFill("solid", start_color="FFC6EFCE")),
)
status = DataValidation(type="list", formula1='"Open,Closed"', allow_blank=True)
ws.add_data_validation(status)
status.add(f"G{first}:G{last + 50}")

# A chart of units by region
chart = BarChart()
chart.title = "Units by region"
chart.y_axis.title = "Units"
chart.add_data(Reference(ws, min_col=2, min_row=header_row, max_row=last), titles_from_data=True)
chart.set_categories(Reference(ws, min_col=1, min_row=first, max_row=last))
chart.width, chart.height = 16, 8
ws.add_chart(chart, "I3")

wb.save(str(out))
print("saved", out.resolve())
```

Notes:

- Write formulas in English with comma separators (`=IF(A1>0,B1,0)`), whatever the user's Excel language; Excel translates when it opens the file.
- Functions newer than Excel 2010 (`XLOOKUP`, `FILTER`, `UNIQUE`, `LET`, `TEXTJOIN`) need a prefix when written by openpyxl or Excel shows `#NAME?`: write `=_xlfn.XLOOKUP(...)`. When the user's Excel version is unknown, `INDEX`/`MATCH` and `SUMIFS` are safe everywhere.
- Number formats change how a number looks, not its value: `"#,##0"`, `"#,##0.00"`, `"0.0%"`, `"yyyy-mm-dd"`, `'"$"#,##0.00'`. Store percentages as fractions (0.2, not 20) and dates as `datetime.date` objects, never as text.
- Colours are 8 hex digits, alpha first (`FF1F3A5F`).
- A named Excel table: `from openpyxl.worksheet.table import Table, TableStyleInfo`, then `t = Table(displayName="SalesTable", ref="A3:G6"); t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True); ws.add_table(t)`. The name must be unique and have no spaces, and the header cells must be text.
- Other charts: `LineChart`, `PieChart`, `ScatterChart`, `AreaChart` from `openpyxl.chart`.

## Read and inspect

Start with the inspection script. Then read what you need:

```python
from openpyxl import load_workbook

wb = load_workbook("sales.xlsx")                 # formulas as written
ws = wb["Sales"]
print(ws.dimensions, ws["D4"].value)            # '=B4*C4'
for row in ws.iter_rows(min_row=3, max_row=ws.max_row, values_only=True):
    print(row)

values = load_workbook("sales.xlsx", data_only=True)   # read-only use: saved results
print(values["Sales"]["D4"].value)              # None here: nothing has calculated this file yet
```

For very large files open with `load_workbook(path, read_only=True)` and go through `ws.iter_rows(values_only=True)`.

## Edit an existing workbook

Open it normally (not `data_only`), change only what was asked, and save to a new name. openpyxl keeps cell styles, formulas, column widths, merged cells, conditional formats and data validation. It does **not** keep everything: charts and images in the original, pivot tables, slicers and form controls can be lost or altered when the file is saved. Macros survive only if you open with `keep_vba=True` and save as `.xlsm`. If `xlsx_inspect.py` reports charts, or the user mentions pivot tables or macros, warn them before you save and let them decide.

```python
from openpyxl import load_workbook

wb = load_workbook("sales.xlsx")
ws = wb["Sales"]

# Add a row above the total and extend the totals to include it
total_row = next(c.row for c in ws["A"] if c.value == "Total")
ws.insert_rows(total_row)
r = total_row
# ws.append() would write below the total, so set the cells directly
for col, value in zip("ABCDEFG", ("East", 95, 20.0, f"=B{r}*C{r}", f"=D{r}*$B$1", f"=D{r}+E{r}", "Open")):
    ws[f"{col}{r}"] = value
    ws[f"{col}{r}"].number_format = ws[f"{col}{r - 1}"].number_format
total_row += 1
for col in "BDEF":
    ws[f"{col}{total_row}"] = f"=SUM({col}4:{col}{total_row - 1})"   # insert_rows does not adjust formulas

# A second sheet that refers to the first
summary = wb.create_sheet("Summary")
summary["A1"], summary["B1"] = "Gross total", f"=Sales!F{total_row}"
summary["A2"], summary["B2"] = "Average units", f"=AVERAGE(Sales!B4:B{total_row - 1})"

wb.save("sales-edited.xlsx")
```

`insert_rows`, `delete_rows`, `insert_cols` and `delete_cols` move cells but do not rewrite formulas, charts, conditional formats or validation ranges that point at them. After using one, rewrite every range that should have moved, then run the inspection script.

## Analyse data with pandas

```python
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font

orders = pd.DataFrame({
    "order_id": ["00017", "00018", "00019", "00020"],
    "region": ["North", "South", "North", "West"],
    "date": ["2025-03-01", "2025-03-02", "2025-03-05", "2025-03-09"],
    "amount": [1200.5, 830.0, 415.25, 99.9],
})
orders.to_csv("orders.csv", index=False, encoding="utf-8-sig")   # the BOM lets Excel show accents correctly

df = pd.read_csv("orders.csv", dtype={"order_id": "string"}, parse_dates=["date"])
print(df.dtypes)
by_region = df.groupby("region", as_index=False).agg(orders=("order_id", "count"), amount=("amount", "sum"))
by_region = by_region.sort_values("amount", ascending=False)
print(by_region)

out = Path("orders-summary.xlsx")
with pd.ExcelWriter(str(out), engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Orders", index=False)
    by_region.to_excel(writer, sheet_name="By region", index=False)
    for sheet in writer.sheets.values():          # openpyxl worksheets: style them here
        sheet.freeze_panes = "A2"
        for cell in sheet[1]:
            cell.font = Font(bold=True)
    writer.sheets["Orders"].column_dimensions["C"].width = 20

back = pd.read_excel(str(out), sheet_name=None, dtype={"order_id": "string"})   # dict of sheet name to DataFrame
print({name: frame.shape for name, frame in back.items()})
```

- Identifiers are text, not numbers: read them with `dtype={"col": "string"}` or leading zeros vanish and long numbers lose digits.
- `pd.read_csv` guesses the separator only if you pass `sep=None, engine="python"`; European files often use `;` with decimal commas (`sep=";", decimal=","`). A `UnicodeDecodeError` usually means the file is Windows-1252: pass `encoding="cp1252"`.
- `pd.read_excel` returns saved results, never formulas, and `to_excel` writes plain values. Writing a DataFrame over a sheet that had formulas removes them. To add data to a workbook that has formulas or formatting, use openpyxl, or `pd.ExcelWriter(path, engine="openpyxl", mode="a", if_sheet_exists="replace")` to touch only one sheet.
- Before summarising, look at the data: `df.info()`, `df.isna().sum()`, `df.duplicated().sum()`. Say what you dropped, filled or converted and how many rows it affected.

To turn a CSV into a formatted sheet in one step, use `scripts/csv_to_xlsx.py`. It keeps codes with leading zeros and long digit strings as text and prints what it converted in each column:

```
python <path-to-this-skill>/scripts/csv_to_xlsx.py data.csv data.xlsx
python <path-to-this-skill>/scripts/csv_to_xlsx.py data.csv data.xlsx --sheet-name Orders --delimiter ";" --encoding cp1252
```

## Check the result

```python
from openpyxl import load_workbook

wb = load_workbook("sales-edited.xlsx")
ws = wb["Sales"]
total_row = next(c.row for c in ws["A"] if c.value == "Total")
print(ws.dimensions, "total row", total_row, ws[f"F{total_row}"].value)
assert ws[f"F{total_row}"].value == f"=SUM(F4:F{total_row - 1})"
assert wb["Summary"]["B1"].value == f"=Sales!F{total_row}"

# Work the expected figure out independently when you need to quote it
rows = [(r[1], r[2]) for r in ws.iter_rows(min_row=4, max_row=total_row - 1, values_only=True)]
gross = sum(units * price for units, price in rows) * (1 + ws["B1"].value)
print("expected gross total:", round(gross, 2))
```

Then run `xlsx_inspect.py` on the saved file and read its PROBLEM lines.

## What this cannot do

- Calculate formulas (see above), refresh pivot tables, or run macros.
- Read old `.xls` files with openpyxl. pandas can read them if the `xlrd` package is installed; otherwise ask for `.xlsx`.
- Open a password-protected workbook.
- Show how the sheet looks. Column widths and formats can be set and read back, not seen.

## Report honestly

Finish with the output path, what you checked by reopening the file, and what was not possible: formulas that were not calculated here, features of the original that may not survive saving, rows dropped or values converted while cleaning, columns you could not interpret. A number you report must come from data you read or a calculation you ran, and you should be able to say which.
