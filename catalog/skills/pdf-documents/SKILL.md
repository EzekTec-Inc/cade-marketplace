---
name: pdf-documents
description: Reads, builds and reworks PDF files in Python, covering text and table extraction, merging, splitting, rotating, stamping, password protection, form filling and creating new PDFs, with pypdf, pdfplumber and ReportLab.
license: GPL-3.0-or-later
allowed-tools: read_file write_file list_files execute_shell_command analyze_image
metadata:
  version: "1.0.0"
  author: CADE AGNTS
  category: productivity
  icon: cube
---

# PDF Documents

Work with PDF files by running Python through `execute_shell_command`. Three libraries cover the work, and all three run on Windows, macOS and Linux:

| Library | Licence | Use it for |
|---|---|---|
| pypdf | BSD | pages (merge, split, rotate, stamp), metadata, passwords, form fields |
| pdfplumber | MIT | text with positions, tables |
| ReportLab | BSD | making new PDFs |

## Setup

```
python -m pip install pypdf pdfplumber reportlab
```

For AES password protection also install `cryptography` (`python -m pip install cryptography`). If an install fails, give the user the error and stop.

Rules for every task:

- Call `python`, build paths with `pathlib.Path`, open files in binary mode (`"rb"`, `"wb"`).
- Never overwrite the user's file. Write a new one.
- Read the output back before reporting (page count, a text sample, field values).
- Page numbers the user says are 1-based; library indexes are 0-based.

## Pick the tool

| Task | Use |
|---|---|
| What is in this PDF? | `scripts/pdf_pages.py info`, then `scripts/pdf_extract.py` |
| Text or tables out | `scripts/pdf_extract.py` (pdfplumber) |
| Merge, split, pull pages, rotate | `scripts/pdf_pages.py` (pypdf) |
| Fill a form | `scripts/pdf_forms.py` (pypdf) |
| Watermark, stamp, password, metadata | pypdf, examples below |
| New PDF from content | ReportLab, examples below |

The bundled scripts print their usage with `--help`:

```
python <path-to-this-skill>/scripts/pdf_pages.py info file.pdf
python <path-to-this-skill>/scripts/pdf_extract.py file.pdf --pages 1-3 --tables
python <path-to-this-skill>/scripts/pdf_extract.py file.pdf --tables --csv-dir tables
python <path-to-this-skill>/scripts/pdf_pages.py merge out.pdf a.pdf b.pdf
python <path-to-this-skill>/scripts/pdf_pages.py split file.pdf parts --every 10
python <path-to-this-skill>/scripts/pdf_pages.py extract file.pdf out.pdf --pages 2-4,9
python <path-to-this-skill>/scripts/pdf_pages.py rotate file.pdf out.pdf --angle 90 --pages 1
python <path-to-this-skill>/scripts/pdf_forms.py list form.pdf
python <path-to-this-skill>/scripts/pdf_forms.py fill form.pdf filled.pdf --data values.json
```

## Create a PDF

Use ReportLab's document layer (Platypus) for anything with running text: it wraps lines and breaks pages for you.

```python
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

out = Path("sales-report.pdf")
styles = getSampleStyleSheet()
body = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=10.5, leading=15)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


story = [
    Paragraph("Sales Report", styles["Title"]),
    Paragraph("Second quarter", styles["Heading2"]),
    Paragraph("Revenue rose in every region. <b>North</b> led with 134 units.", body),
    Spacer(1, 0.5 * cm),
]

data = [["Region", "Q1", "Q2"], ["North", "120", "134"], ["South", "98", "111"], ["West", "77", "81"]]
table = Table(data, colWidths=[6 * cm, 3 * cm, 3 * cm], repeatRows=1)
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#b8c2cc")),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5f8")]),
]))
story += [table, PageBreak(), Paragraph("Notes", styles["Heading2"]),
          Paragraph("Figures are unaudited.", body)]

doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                        topMargin=2 * cm, bottomMargin=2 * cm,
                        title="Sales Report", author="Finance Team")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("saved", out.resolve())
```

Notes:

- `Paragraph` text is a small markup: `<b>`, `<i>`, `<u>`, `<font color="...">`, `<br/>`, `<super>`, `<sub>`. Escape user text with `xml.sax.saxutils.escape` first, or a stray `<` or `&` raises an error.
- The built-in fonts (Helvetica, Times-Roman, Courier) cover Western European text only. For other scripts, register a TrueType font the user has: `pdfmetrics.registerFont(TTFont("Body", str(font_path)))` and use that name. Characters missing from the font print as boxes; check the output.
- For exact placement (labels, certificates, one-page designs) draw on `reportlab.pdfgen.canvas.Canvas` directly. Its origin is the bottom-left corner and units are points (72 per inch).

## Read text and tables

pdfplumber gives the best text and is the one to use for tables:

```python
import pdfplumber

with pdfplumber.open("sales-report.pdf") as pdf:
    print("pages:", len(pdf.pages))
    first = pdf.pages[0]
    print(first.extract_text())
    for table in first.extract_tables():
        for row in table:
            print(row)
```

- A page with no text layer returns `None` or an empty string. That page is an image (a scan). Report it; this skill has no OCR. Do not retype what you guess the page says.
- Tables without ruling lines often need `page.extract_tables({"vertical_strategy": "text", "horizontal_strategy": "text"})`. Check the rows you get against the page text before using the numbers.
- For multi-column pages, `page.extract_text(layout=True)` keeps columns apart, or crop first: `page.crop((x0, top, x1, bottom)).extract_text()`.
- Text order in a PDF is the order it was drawn, not always reading order. Quote extracted text as extracted, and say when the order looks scrambled.

## Merge, split, rotate, stamp

```python
from pypdf import PdfReader, PdfWriter

reader = PdfReader("sales-report.pdf")

# Merge: append whole files (or page ranges) into one writer
writer = PdfWriter()
writer.append("sales-report.pdf")
writer.append("sales-report.pdf", pages=(0, 1))      # only the first page, a second time
writer.write("merged.pdf")

# Split: one file per page
for number, page in enumerate(reader.pages, 1):
    single = PdfWriter()
    single.add_page(page)
    single.write(f"page-{number}.pdf")

# Rotate page 1 by 90 degrees clockwise, keep the rest
writer = PdfWriter()
for index, page in enumerate(reader.pages):
    added = writer.add_page(page)
    if index == 0:
        added.rotate(90)
writer.add_metadata({"/Title": "Sales Report (rotated)"})
writer.write("rotated.pdf")

print(len(PdfReader("merged.pdf").pages), PdfReader("rotated.pdf").pages[0].rotation)
```

A watermark or stamp is a one-page PDF drawn with ReportLab and merged onto each page:

```python
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

c = canvas.Canvas("stamp.pdf", pagesize=A4)
c.setFont("Helvetica-Bold", 60)
c.setFillColorRGB(0.8, 0.1, 0.1, alpha=0.25)
c.translate(A4[0] / 2, A4[1] / 2)
c.rotate(45)
c.drawCentredString(0, 0, "DRAFT")
c.save()

stamp = PdfReader("stamp.pdf").pages[0]
writer = PdfWriter(clone_from="sales-report.pdf")
for page in writer.pages:
    page.merge_page(stamp)          # over=False puts it under the content
writer.write("stamped.pdf")
```

## Passwords

```python
from pypdf import PdfReader, PdfWriter

writer = PdfWriter(clone_from="sales-report.pdf")
writer.encrypt(user_password="open-me", algorithm="AES-256")   # needs the cryptography package
writer.write("protected.pdf")

reader = PdfReader("protected.pdf")
print("encrypted:", reader.is_encrypted)
if reader.is_encrypted and not reader.decrypt("open-me"):
    raise SystemExit("wrong password")
unlocked = PdfWriter(clone_from=reader)
unlocked.write("unlocked.pdf")
print(len(PdfReader("unlocked.pdf").pages))
```

Only open a protected file with a password the user gives you. Do not try to guess or remove a password you were not given.

## Forms

First list the fields; names in a PDF are often not the labels printed on the page:

```
python <path-to-this-skill>/scripts/pdf_forms.py list form.pdf
python <path-to-this-skill>/scripts/pdf_forms.py fill form.pdf filled.pdf --set full_name="Ada Lovelace" --set subscribe=/Yes
```

`fill` refuses unknown field names and values a checkbox does not accept, writes a new file, reads it back and reports any value that did not stick. The same in your own code, here with a small form made by ReportLab so the example is complete:

```python
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

c = canvas.Canvas("form.pdf", pagesize=A4)
c.setFont("Helvetica", 11)
c.drawString(72, 760, "Full name")
c.acroForm.textfield(name="full_name", x=160, y=750, width=250, height=22, borderWidth=1)
c.drawString(72, 720, "Subscribe")
c.acroForm.checkbox(name="subscribe", x=160, y=714, size=16, buttonStyle="check")
c.save()

reader = PdfReader("form.pdf")
print({name: field.get("/FT") for name, field in reader.get_fields().items()})

writer = PdfWriter(clone_from=reader)
writer.update_page_form_field_values(
    writer.pages[0], {"full_name": "Ada Lovelace", "subscribe": "/Yes"}, auto_regenerate=False
)
writer.set_need_appearances_writer(True)   # viewers redraw the fields from the new values
writer.write("form-filled.pdf")

check = PdfReader("form-filled.pdf").get_fields()
print(check["full_name"]["/V"], check["subscribe"]["/V"])
```

- A form with no fields (`get_fields()` returns nothing) is a flat page or a scan. It cannot be filled as a form. The honest options are to tell the user, or, if they agree, to overlay text at measured positions with the stamp method above and show them the result.
- Some viewers show a filled value only after the field is clicked. If the user reports that, the form needs its appearance regenerated by a PDF editor; say so rather than claiming it is fixed.
- Forms made only with XFA (some government and Adobe LiveCycle forms) are not supported by pypdf.

## What this cannot do

- OCR of scanned pages, and reading text that is part of an image.
- Editing existing text in place (PDF has no paragraphs to reflow). Offer to rebuild the page, stamp over it, or edit the source document instead.
- Converting a PDF to Word or Excel with its layout intact. Extracted text and tables can be written out with other tools; the layout will not survive.
- Seeing the page. To check a layout, ask the user to open the file, or, if a renderer such as `pypdfium2` is installed, render a page to PNG and look at it with `analyze_image`.

## Report honestly

Finish with the output path, what you verified by reading the output back (page count, a line of extracted text, form values), and every limit you hit: pages without text, tables that came out misaligned, fields that did not take a value, fonts missing characters. Never fill a gap with invented content.
