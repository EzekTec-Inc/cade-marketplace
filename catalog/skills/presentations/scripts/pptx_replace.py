#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Find and replace text in a .pptx file, keeping the formatting.

Looks in every text shape, grouped shapes and table cells on every slide, and
in speaker notes with --notes. A match may span several runs; the replacement
takes the formatting of the run where the match starts.

Usage:
    python pptx_replace.py in.pptx out.pptx --replace "{{client}}" "Northwind Ltd"
    python pptx_replace.py in.pptx out.pptx --map values.json --notes
    python pptx_replace.py in.pptx --count --replace "2024" ""     # count only

Prints a count per text and exits with code 2 if any text was not found.
Text in charts, SmartArt and slide masters or layouts is not searched.
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE
except ImportError:
    sys.exit("python-pptx is not installed. Run: python -m pip install python-pptx")


def replace_in_paragraph(paragraph, old, new):
    count = 0
    start_at = 0
    while True:
        runs = paragraph.runs
        text = "".join(run.text for run in runs)
        pos = text.find(old, start_at)
        if pos < 0:
            return count
        end = pos + len(old)
        offset = 0
        first = True
        for run in runs:
            run_start, run_end = offset, offset + len(run.text)
            offset = run_end
            if run_end <= pos or run_start >= end:
                continue
            keep_before = run.text[: max(pos - run_start, 0)]
            keep_after = run.text[max(end - run_start, 0):] if run_end > end else ""
            if first:
                run.text = keep_before + new + keep_after
                first = False
            else:
                run.text = keep_before + keep_after
        count += 1
        start_at = pos + len(new)


def paragraphs_of_shapes(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from paragraphs_of_shapes(shape.shapes)
            continue
        if getattr(shape, "has_text_frame", False) and shape.has_text_frame:
            yield from shape.text_frame.paragraphs
        if getattr(shape, "has_table", False) and shape.has_table:
            for row in shape.table.rows:
                for cell in row.cells:
                    yield from cell.text_frame.paragraphs


def all_paragraphs(prs, notes):
    for slide in prs.slides:
        yield from paragraphs_of_shapes(slide.shapes)
        if notes and slide.has_notes_slide:
            yield from slide.notes_slide.notes_text_frame.paragraphs


def main():
    parser = argparse.ArgumentParser(description="Find and replace text in a .pptx file.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, nargs="?", help="File to write (required unless --count)")
    parser.add_argument("--replace", nargs=2, action="append", metavar=("OLD", "NEW"), default=[])
    parser.add_argument("--map", type=Path, help="JSON file with an object of old text to new text")
    parser.add_argument("--notes", action="store_true", help="Also search speaker notes")
    parser.add_argument("--count", action="store_true", help="Only count matches; write nothing")
    args = parser.parse_args()

    pairs = [(old, new) for old, new in args.replace]
    if args.map:
        mapping = json.loads(args.map.read_text(encoding="utf-8"))
        if not isinstance(mapping, dict):
            sys.exit("--map must be a JSON object of old text to new text")
        pairs += [(str(k), str(v)) for k, v in mapping.items()]
    if not pairs:
        sys.exit("Nothing to do: give --replace OLD NEW or --map FILE")
    if any(old == "" for old, _ in pairs):
        sys.exit("The text to find must not be empty")
    if not args.count and args.output is None:
        sys.exit("Give an output file, or use --count")
    if args.output is not None and args.output.resolve() == args.input.resolve():
        sys.exit("Refusing to overwrite the input file; write to a new name")
    if not args.input.is_file():
        sys.exit(f"File not found: {args.input}")
    try:
        prs = Presentation(str(args.input))
    except Exception as exc:
        sys.exit(f"Could not open {args.input} as a .pptx file: {exc}")

    totals = {}
    for old, new in pairs:
        total = 0
        for paragraph in all_paragraphs(prs, args.notes):
            if args.count:
                total += "".join(run.text for run in paragraph.runs).count(old)
            else:
                total += replace_in_paragraph(paragraph, old, new)
        totals[old] = total

    for old, total in totals.items():
        print(f"{total:4d} {'found' if args.count else 'replaced'}: {old!r}")
    if not args.count:
        prs.save(str(args.output))
        print(f"Wrote {args.output}")
    missing = [old for old, total in totals.items() if total == 0]
    if missing:
        print("Not found: " + ", ".join(repr(m) for m in missing), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
