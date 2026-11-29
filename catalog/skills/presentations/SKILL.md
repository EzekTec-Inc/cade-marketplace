---
name: presentations
description: Creates, reads and edits PowerPoint .pptx decks with python-pptx, covering layouts and placeholders, bullets, text boxes, pictures, tables, native charts, speaker notes, text replacement and slide reordering.
license: GPL-3.0-or-later
allowed-tools: read_file write_file list_files execute_shell_command analyze_image
metadata:
  version: "1.0.0"
  author: CADE AGNTS
  category: productivity
  icon: chart-pie
---

# Presentations

Work with `.pptx` files by writing short Python scripts that use **python-pptx** (MIT licence) and running them with `execute_shell_command`. Everything here works on Windows, macOS and Linux.

## Setup

```
python -m pip install python-pptx
```

python-pptx brings Pillow with it for pictures. If the install fails, tell the user the error and stop.

Rules for every script:

- Call `python`, build paths with `pathlib.Path`, pass `str(path)` to python-pptx.
- Never overwrite the user's deck. Save under a new name.
- After saving, read the deck back with `scripts/pptx_outline.py` and compare with what was asked.

## What this can and cannot do

| Works | Does not work with python-pptx |
|---|---|
| New decks, or new slides in the user's template | Old `.ppt` files (ask for `.pptx`) |
| Titles, bullets with levels, text boxes, shapes | Seeing the slide: no rendering, no thumbnails |
| Pictures, tables, native editable charts | Animations, transitions, SmartArt, video |
| Speaker notes; reading all text, tables and chart data | Copying a slide between decks with its layout intact |
| Replacing text, deleting and reordering slides | Shrinking text to fit by itself (see "Text that fits") |

Because nothing here renders a slide, you cannot see overflow or overlap. Keep to the size limits below, state that the deck was not visually checked, and ask the user to open it when the look matters.

## Plan before writing

A deck is read at a glance. Before any code, write the outline: one message per slide, a title that states the message ("Churn fell 18% after onboarding changes", not "Churn"), and at most five short bullets or one visual. Put detail in speaker notes, not on the slide. Use the user's content only; a figure or quotation that is not in their material does not go on a slide.

## Create a deck

```python
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

out = Path("q2-review.pptx")
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)   # 16:9

TITLE, TITLE_AND_CONTENT, TITLE_ONLY, BLANK = 0, 1, 5, 6            # default template layouts
NAVY, GREY = RGBColor(0x1F, 0x3A, 0x5F), RGBColor(0x55, 0x5F, 0x6B)

# 1. Title slide
slide = prs.slides.add_slide(prs.slide_layouts[TITLE])
slide.shapes.title.text = "Q2 Review"
slide.placeholders[1].text = "Finance Team"

# 2. Bullets with levels
slide = prs.slides.add_slide(prs.slide_layouts[TITLE_AND_CONTENT])
slide.shapes.title.text = "Revenue grew in every region"
frame = slide.placeholders[1].text_frame
frame.text = "North led with 134 units"
for text, level in (("Up 12% on Q1", 1), ("South passed 110 units", 0), ("West grew least", 0)):
    paragraph = frame.add_paragraph()
    paragraph.text = text
    paragraph.level = level
slide.notes_slide.notes_text_frame.text = "Mention that the figures are unaudited."

# 3. Native chart (stays editable in PowerPoint)
slide = prs.slides.add_slide(prs.slide_layouts[TITLE_ONLY])
slide.shapes.title.text = "Units by region"
chart_data = CategoryChartData()
chart_data.categories = ["North", "South", "West"]
chart_data.add_series("Q1", (120, 98, 77))
chart_data.add_series("Q2", (134, 111, 81))
frame = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1), Inches(1.6), Inches(11.3), Inches(5.3), chart_data)
chart = frame.chart
chart.has_legend = True
chart.legend.position = XL_LEGEND_POSITION.BOTTOM
chart.legend.include_in_layout = False
chart.plots[0].has_data_labels = True

# 4. Table
slide = prs.slides.add_slide(prs.slide_layouts[TITLE_ONLY])
slide.shapes.title.text = "Figures"
rows = [("Region", "Q1", "Q2"), ("North", "120", "134"), ("South", "98", "111"), ("West", "77", "81")]
shape = slide.shapes.add_table(len(rows), 3, Inches(2), Inches(1.8), Inches(9.3), Inches(3))
table = shape.table
table.columns[0].width = Inches(4.3)
for r, row in enumerate(rows):
    for c, value in enumerate(row):
        cell = table.cell(r, c)
        cell.text = value
        paragraph = cell.text_frame.paragraphs[0]
        paragraph.font.size = Pt(18)
        if c > 0:
            paragraph.alignment = PP_ALIGN.RIGHT

# 5. Free layout: a shape and a text box
slide = prs.slides.add_slide(prs.slide_layouts[BLANK])
band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.4))
band.fill.solid()
band.fill.fore_color.rgb = NAVY
band.line.fill.background()                       # no outline
box = slide.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.7), Inches(3))
box.text_frame.word_wrap = True
paragraph = box.text_frame.paragraphs[0]
run = paragraph.add_run()
run.text = "Next quarter: hold growth above 10%"
run.font.size, run.font.bold, run.font.color.rgb = Pt(40), True, NAVY
paragraph = box.text_frame.add_paragraph()
run = paragraph.add_run()
run.text = "Decision needed on the West region plan by 15 July."
run.font.size, run.font.color.rgb = Pt(24), GREY

prs.save(str(out))
print("saved", out.resolve(), len(prs.slides), "slides")
```

Notes:

- A picture goes in with `slide.shapes.add_picture(str(image_path), Inches(1), Inches(1.5), width=Inches(6))`. Give a width or a height, not both, to keep its proportions.
- Layout numbers (0 title, 1 title and content, 5 title only, 6 blank) belong to python-pptx's default template. In a user's template they differ: print `[(i, l.name) for i, l in enumerate(prs.slide_layouts)]` and, for a layout, `[(p.placeholder_format.idx, p.name) for p in layout.placeholders]`, then pick by name.
- To follow a company template, open it with `Presentation(str(template_path))`, add slides from its layouts, and remove the sample slides it came with (see "Delete and reorder slides"). Do not imitate a template by drawing shapes.
- Positions and sizes are in EMU; always go through `Inches()`, `Cm()` or `Pt()`.
- Charts made with `add_chart` hold their data inside the deck, so the user can edit them. Other chart types are in `XL_CHART_TYPE` (`LINE_MARKERS`, `BAR_CLUSTERED`, `PIE`, ...). An XY scatter chart uses `XyChartData` instead of `CategoryChartData`.

### Text that fits

Nothing here measures rendered text, so stay inside safe limits on a 13.333 x 7.5 inch slide: titles up to about 60 characters at the layout's size; at most five or six bullets of one line each at 24 to 28 pt; body text never under 18 pt; tables up to about six rows and five columns at 16 to 18 pt. When content is over the limit, split it across slides or move detail to the notes. Do not reduce the font to make it fit.

## Read a deck

```
python <path-to-this-skill>/scripts/pptx_outline.py deck.pptx
python <path-to-this-skill>/scripts/pptx_outline.py deck.pptx --slides 2-4 --json --out deck.json
```

It prints each slide's layout, title, every shape with its text and bullet levels, table cells, chart categories and series values, pictures and notes. In your own code:

```python
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def walk(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(shape.shapes)       # grouped shapes hold more shapes
        else:
            yield shape


prs = Presentation("q2-review.pptx")
for number, slide in enumerate(prs.slides, 1):
    print(f"--- slide {number} [{slide.slide_layout.name}]")
    for shape in walk(slide.shapes):
        if shape.has_text_frame and shape.text_frame.text.strip():
            print(f"{shape.name}: {shape.text_frame.text!r}")
        if getattr(shape, "has_table", False) and shape.has_table:
            for row in shape.table.rows:
                print([cell.text for cell in row.cells])
    if slide.has_notes_slide:
        print("notes:", slide.notes_slide.notes_text_frame.text)
```

## Edit a deck

Text sits in runs inside paragraphs. Assigning `shape.text_frame.text = "..."` replaces every paragraph and drops their formatting; changing `run.text` keeps it. The bundled script replaces text even when a placeholder is split across runs, in text shapes, groups and tables:

```
python <path-to-this-skill>/scripts/pptx_replace.py in.pptx out.pptx --replace "{{client}}" "Northwind Ltd" --replace "{{year}}" "2025"
python <path-to-this-skill>/scripts/pptx_replace.py in.pptx out.pptx --map values.json --notes
python <path-to-this-skill>/scripts/pptx_replace.py in.pptx --count --replace "2024" ""
```

It prints a count for each text and exits with code 2 when one was not found; report every zero.

### Delete and reorder slides

python-pptx has no public call for these; both work on the slide id list:

```python
from pptx import Presentation

prs = Presentation("q2-review.pptx")
id_list = prs.slides._sldIdLst


def delete_slide(index):
    slide_id = id_list[index]
    prs.part.drop_rel(slide_id.rId)
    id_list.remove(slide_id)


def move_slide(old_index, new_index):
    slide_id = id_list[old_index]
    id_list.remove(slide_id)
    id_list.insert(new_index, slide_id)


# Update chart data in place (slide 3)
from pptx.chart.data import CategoryChartData

chart = next(s for s in prs.slides[2].shapes if s.has_chart).chart
new_data = CategoryChartData()
new_data.categories = ["North", "South", "West"]
new_data.add_series("Q1", (120, 98, 77))
new_data.add_series("Q2", (140, 111, 81))
chart.replace_data(new_data)

move_slide(3, 2)      # table now before the chart
delete_slide(4)       # drop the last slide
prs.save("q2-review-edited.pptx")
```

## Check the result

```python
from pptx import Presentation

prs = Presentation("q2-review-edited.pptx")
titles = [s.shapes.title.text if s.shapes.title is not None else None for s in prs.slides]
print(titles)
assert titles == ["Q2 Review", "Revenue grew in every region", "Figures", "Units by region"]
chart = next(s for s in prs.slides[3].shapes if s.has_chart).chart
assert list(chart.plots[0].series[1].values) == [140, 111, 81]
```

Reading the deck back proves the content and structure. It does not prove the look.

## Report honestly

Finish with the output path, the slide count and titles as read back, and anything you could not do or check: no visual check was possible, a layout the template lacks, an image that failed to load, text that was not found for replacement, content that had to be cut to fit. Never describe how a slide looks; describe what you put on it.
