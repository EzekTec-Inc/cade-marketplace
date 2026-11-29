#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Print what is on every slide of a .pptx file.

For each slide: layout, title, the text of every shape (with bullet levels),
tables, chart data, pictures and speaker notes.

Usage:
    python pptx_outline.py deck.pptx
    python pptx_outline.py deck.pptx --json --out deck.json
    python pptx_outline.py deck.pptx --slides 2-4

Not read: SmartArt text, embedded OLE objects, animations and transitions.
Shapes of those kinds are listed by name and type so nothing is silently skipped.
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    from pptx.util import Emu
except ImportError:
    sys.exit("python-pptx is not installed. Run: python -m pip install python-pptx")


def parse_slides(spec, total):
    if not spec:
        return list(range(total))
    chosen = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            first, last = part.split("-", 1)
            first, last = int(first or 1), int(last or total)
        else:
            first = last = int(part)
        if first < 1 or last > total or first > last:
            sys.exit(f"Slide range '{part}' is outside 1-{total}")
        chosen.extend(range(first - 1, last))
    return chosen


def text_of(text_frame):
    return [
        {"level": paragraph.level, "text": "".join(run.text for run in paragraph.runs) or paragraph.text}
        for paragraph in text_frame.paragraphs
        if paragraph.text.strip()
    ]


def describe_shape(shape):
    kind = str(shape.shape_type).split(".")[-1].split(" ")[0] if shape.shape_type is not None else "PLACEHOLDER"
    info = {"name": shape.name, "kind": kind}
    if shape.is_placeholder:
        info["placeholder"] = str(shape.placeholder_format.type).split(".")[-1].split(" ")[0]
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        info["shapes"] = [describe_shape(child) for child in shape.shapes]
        return info
    if getattr(shape, "has_text_frame", False) and shape.has_text_frame:
        paragraphs = text_of(shape.text_frame)
        if paragraphs:
            info["text"] = paragraphs
    if getattr(shape, "has_table", False) and shape.has_table:
        info["table"] = [[cell.text for cell in row.cells] for row in shape.table.rows]
    if getattr(shape, "has_chart", False) and shape.has_chart:
        chart = shape.chart
        data = {"chart_type": str(chart.chart_type).split(".")[-1].split(" ")[0], "series": []}
        try:
            plot = chart.plots[0]
            data["categories"] = [str(c) for c in plot.categories]
            for series in plot.series:
                data["series"].append({"name": series.name, "values": list(series.values)})
        except Exception as exc:  # chart kinds without category plots
            data["note"] = f"data not read: {exc}"
        info["chart"] = data
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        info["picture"] = {
            "file_type": shape.image.ext,
            "width_cm": round(Emu(shape.width).cm, 2),
            "height_cm": round(Emu(shape.height).cm, 2),
        }
    return info


def describe_slide(number, slide):
    title = slide.shapes.title
    entry = {
        "slide": number,
        "layout": slide.slide_layout.name,
        "title": title.text_frame.text if title is not None and title.has_text_frame else None,
        "shapes": [describe_shape(shape) for shape in slide.shapes],
        "notes": slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else "",
    }
    return entry


def render_shape(shape, lines, indent=""):
    label = f"{indent}- [{shape['kind']}{'/' + shape['placeholder'] if 'placeholder' in shape else ''}] {shape['name']}"
    lines.append(label)
    for paragraph in shape.get("text", []):
        lines.append(f"{indent}    {'  ' * paragraph['level']}{paragraph['text']}")
    for row in shape.get("table", []):
        lines.append(f"{indent}    | " + " | ".join(c.replace("\n", " ") for c in row) + " |")
    if "chart" in shape:
        chart = shape["chart"]
        lines.append(f"{indent}    chart {chart['chart_type']}; categories: {chart.get('categories')}")
        for series in chart["series"]:
            lines.append(f"{indent}    series {series['name']}: {series['values']}")
        if "note" in chart:
            lines.append(f"{indent}    {chart['note']}")
    if "picture" in shape:
        pic = shape["picture"]
        lines.append(f"{indent}    picture .{pic['file_type']} {pic['width_cm']} x {pic['height_cm']} cm")
    for child in shape.get("shapes", []):
        render_shape(child, lines, indent + "  ")


def main():
    parser = argparse.ArgumentParser(description="Print what is on every slide of a .pptx file.")
    parser.add_argument("pptx", type=Path)
    parser.add_argument("--slides", help="Slides to print, e.g. 1-3,7 (default: all)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out", type=Path, help="Write to this file (UTF-8) instead of the screen")
    args = parser.parse_args()

    if not args.pptx.is_file():
        sys.exit(f"File not found: {args.pptx}")
    try:
        prs = Presentation(str(args.pptx))
    except Exception as exc:
        sys.exit(f"Could not open {args.pptx} as a .pptx file: {exc}")

    slides = list(prs.slides)
    result = {
        "file": str(args.pptx),
        "slide_count": len(slides),
        "slide_size_cm": [round(Emu(prs.slide_width).cm, 2), round(Emu(prs.slide_height).cm, 2)],
        "layouts": [layout.name for layout in prs.slide_layouts],
        "slides": [describe_slide(i + 1, slides[i]) for i in parse_slides(args.slides, len(slides))],
    }

    if args.json:
        output = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    else:
        lines = [
            f"{result['file']}: {result['slide_count']} slides, "
            f"{result['slide_size_cm'][0]} x {result['slide_size_cm'][1]} cm",
            "layouts: " + ", ".join(result["layouts"]),
            "",
        ]
        for entry in result["slides"]:
            lines.append(f"## Slide {entry['slide']}: {entry['title'] or '(no title)'}   [layout: {entry['layout']}]")
            for shape in entry["shapes"]:
                render_shape(shape, lines)
            if entry["notes"].strip():
                lines.append("  notes: " + entry["notes"].replace("\n", " / "))
            lines.append("")
        output = "\n".join(lines)

    if args.out:
        args.out.write_text(output, encoding="utf-8", newline="\n")
        print(f"Wrote {args.out}")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(output)


if __name__ == "__main__":
    main()
