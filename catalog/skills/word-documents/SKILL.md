---
name: word-documents
description: Creates, reads and edits Word .docx files with python-docx, covering headings, styled text, lists, tables, images, headers and footers, text extraction and find-and-replace that keeps formatting.
license: GPL-3.0-or-later
allowed-tools: read_file write_file list_files execute_shell_command
metadata:
  version: "1.0.0"
  author: CADE AGNTS
  category: productivity
  icon: sticky-note
---

# Word Documents

Work with `.docx` files by writing short Python scripts that use **python-docx** (MIT licence) and running them with `execute_shell_command`. Everything here works on Windows, macOS and Linux.

## Setup

```
python -m pip install python-docx
```

Add `pillow` only if you need to make or resize images yourself. If the install fails, tell the user the error and stop; do not describe a document you could not produce.

Rules for every script you write:

- Call `python`, build paths with `pathlib.Path`, and pass `str(path)` to python-docx.
- Never overwrite the user's original. Save to a new name unless they ask otherwise.
- After saving, open the result again and check it (see "Check the result").

## What this can and cannot do

| Works | Does not work with python-docx |
|---|---|
| New documents; text, headings, lists, tables, images, page breaks | Old `.doc` files (ask the user to save as `.docx`) |
| Page size, margins, orientation, headers and footers | Showing how the pages look, or counting pages |
| Reading text and tables in order; core properties | Footnotes, endnotes, text boxes, SmartArt, charts |
| Editing text, replacing placeholders, changing styles | Tracked changes (insertions and deletions are not marked or accepted) |
| Comments (python-docx 1.2 and later) | Updating a table of contents or other fields (Word does that when the file is opened) |

When a request needs something in the right-hand column, say so plainly and offer what is possible instead.

## Create a document

```python
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Cm, Pt, RGBColor

out = Path("quarterly-report.docx")
doc = Document()

# Page setup (A4, 2.5 cm margins)
section = doc.sections[0]
section.page_width, section.page_height = Cm(21.0), Cm(29.7)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(section, side, Cm(2.5))

# Default font for body text
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)

doc.core_properties.title = "Quarterly Report"
doc.core_properties.author = "Finance Team"

doc.add_heading("Quarterly Report", level=0)      # level 0 is the Title style
doc.add_heading("Summary", level=1)

p = doc.add_paragraph("Revenue grew ")
bold = p.add_run("12%")
bold.bold = True
bold.font.color.rgb = RGBColor(0x1F, 0x6F, 0x3D)
p.add_run(" against the previous quarter.")
p.paragraph_format.space_after = Pt(8)

doc.add_paragraph("Hardware sales recovered", style="List Bullet")
doc.add_paragraph("Services stayed flat", style="List Bullet")
doc.add_paragraph("Confirm figures with audit", style="List Number")
doc.add_paragraph("Publish the report", style="List Number")

doc.add_heading("Figures", level=1)
rows = [("Region", "Q1", "Q2"), ("North", "120", "134"), ("South", "98", "111")]
table = doc.add_table(rows=len(rows), cols=3)
table.style = "Light Grid Accent 1"
table.alignment = WD_TABLE_ALIGNMENT.CENTER
for r, row in enumerate(rows):
    for c, value in enumerate(row):
        cell = table.cell(r, c)
        cell.text = value
        if r == 0:
            cell.paragraphs[0].runs[0].bold = True
        elif c > 0:
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT

# Header and footer
section.header.paragraphs[0].text = "Finance Team"
footer = section.footer.paragraphs[0]
footer.text = "Confidential"
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER

# Page break
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
doc.add_heading("Appendix", level=1)
doc.add_paragraph("Detailed tables follow.")

doc.save(str(out))
print("saved", out.resolve())
```

Notes:

- Style names such as `"List Bullet"`, `"List Number"`, `"Heading 1"` and `"Light Grid Accent 1"` exist in python-docx's default template. A document made from the user's own template may not have them; list what is there with `[s.name for s in doc.styles]` and use those.
- An image goes in with `doc.add_picture(str(image_path), width=Cm(12))`; give only a width or only a height to keep the proportions. PNG and JPEG are safe choices.
- To follow a company template, start from it: `Document(str(template_path))`, delete or fill its placeholder text, and save under a new name. Do not rebuild a template's look by hand.
- A new section with other page settings: `new = doc.add_section(); new.orientation = WD_ORIENT.LANDSCAPE` (from `docx.enum.section`) and then swap `new.page_width` and `new.page_height`.

## Read a document

For a quick look, use the bundled script. It prints headings, paragraphs, lists and tables in document order:

```
python <path-to-this-skill>/scripts/docx_to_text.py report.docx
python <path-to-this-skill>/scripts/docx_to_text.py report.docx --headers --out report.md
python <path-to-this-skill>/scripts/docx_to_text.py report.docx --json --out report.json
```

In your own script, walk the body in order with `iter_inner_content()` (python-docx 1.1 and later), which yields paragraphs and tables as they appear:

```python
from docx import Document
from docx.table import Table

doc = Document("quarterly-report.docx")
for block in doc.iter_inner_content():
    if isinstance(block, Table):
        for row in block.rows:
            print(" | ".join(cell.text for cell in row.cells))
    elif block.text.strip():
        print(f"[{block.style.name}] {block.text}")
```

`doc.paragraphs` alone skips every table, and `doc.tables` alone loses where each table sits. A merged cell appears once for every grid column it covers, so the same text can repeat within a row.

## Edit a document

Text in Word lives in *runs*: pieces of a paragraph that share one format. Setting `paragraph.text = "..."` throws away the runs and with them all bold, colour and font changes inside that paragraph. To change words and keep the formatting, change `run.text`.

A word or placeholder is often split across several runs, so a search inside single runs misses it. The bundled script handles that case and also looks in tables, headers and footers:

```
python <path-to-this-skill>/scripts/docx_replace.py in.docx out.docx --replace "{{client}}" "Northwind Ltd" --replace "{{date}}" "3 March 2025"
python <path-to-this-skill>/scripts/docx_replace.py in.docx out.docx --map values.json
python <path-to-this-skill>/scripts/docx_replace.py in.docx --count --replace "Draft" ""
```

It prints a count for each text and exits with code 2 when a text was not found. Tell the user about every zero count.

Other common edits:

```python
from docx import Document
from docx.shared import Pt

doc = Document("quarterly-report.docx")

# Change a heading without losing its style
for paragraph in doc.paragraphs:
    if paragraph.style.name == "Heading 1" and paragraph.text == "Summary":
        paragraph.runs[0].text = "Executive summary"

# Insert a paragraph before another one
target = next(p for p in doc.paragraphs if p.text == "Detailed tables follow.")
note = target.insert_paragraph_before("Figures are unaudited.")
note.runs[0].italic = True

# Add a row to the first table
table = doc.tables[0]
cells = table.add_row().cells
for cell, value in zip(cells, ("West", "77", "81")):
    cell.text = value

# Delete a paragraph (there is no public method; remove its XML element)
doomed = next(p for p in doc.paragraphs if p.text == "Services stayed flat")
doomed._element.getparent().remove(doomed._element)

# Make every body paragraph a little larger
for paragraph in doc.paragraphs:
    for run in paragraph.runs:
        if run.font.size is not None:
            run.font.size = Pt(run.font.size.pt + 1)

doc.save("quarterly-report-edited.docx")
```

## Check the result

Always reopen what you saved and compare it with what was asked:

```python
from docx import Document

doc = Document("quarterly-report-edited.docx")
headings = [p.text for p in doc.paragraphs if p.style.name.startswith("Heading")]
print("headings:", headings)
print("tables:", len(doc.tables), "rows in first:", len(doc.tables[0].rows))
assert "Executive summary" in headings
assert not any(p.text == "Services stayed flat" for p in doc.paragraphs)
```

python-docx cannot show the page. You can confirm the content, the styles applied and the structure; you cannot confirm line breaks, page count or how a table wraps. Say that the layout was not visually checked, and ask the user to open the file if the layout matters.

## Report honestly

End with what was made (full path), what was checked by reopening the file, and anything that could not be done: a feature python-docx lacks, a style missing from the template, a placeholder that was not found, an image that failed to load. Never state that a document contains something you did not write into it and read back.
