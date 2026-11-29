#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Find and replace text in a .docx file, keeping the formatting.

Looks in body paragraphs, tables (nested ones too) and every section's headers
and footers. A match may span several runs (Word often splits a word into
runs); the replacement takes the formatting of the run where the match starts.

Usage:
    python docx_replace.py in.docx out.docx --replace "{{name}}" "Ada Lovelace"
    python docx_replace.py in.docx out.docx --replace "2024" "2025" --replace "Draft" "Final"
    python docx_replace.py in.docx out.docx --map values.json     # {"old": "new", ...}
    python docx_replace.py in.docx --count --replace "Draft" ""   # count only, writes nothing

Prints how many times each text was replaced. A count of 0 means that text was
not found: report that, do not assume it worked. Text inside hyperlinks, text
boxes, footnotes and comments is not searched.
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from docx import Document
except ImportError:
    sys.exit("python-docx is not installed. Run: python -m pip install python-docx")


def replace_in_paragraph(paragraph, old, new):
    """Replace every occurrence of `old` in the paragraph's runs. Returns the count."""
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


def paragraphs_in(container):
    """All paragraphs of a document, header, footer or cell, including nested tables."""
    for paragraph in container.paragraphs:
        yield paragraph
    for table in container.tables:
        seen = set()
        for row in table.rows:
            for cell in row.cells:
                if id(cell._tc) in seen:  # merged cells repeat
                    continue
                seen.add(id(cell._tc))
                yield from paragraphs_in(cell)


def all_paragraphs(document):
    yield from paragraphs_in(document)
    for section in document.sections:
        parts = [
            section.header, section.footer,
            section.first_page_header, section.first_page_footer,
            section.even_page_header, section.even_page_footer,
        ]
        for part in parts:
            if not part.is_linked_to_previous:
                yield from paragraphs_in(part)


def main():
    parser = argparse.ArgumentParser(description="Find and replace text in a .docx file.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, nargs="?", help="File to write (required unless --count)")
    parser.add_argument("--replace", nargs=2, action="append", metavar=("OLD", "NEW"), default=[])
    parser.add_argument("--map", type=Path, help="JSON file with an object of old text to new text")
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
        document = Document(str(args.input))
    except Exception as exc:
        sys.exit(f"Could not open {args.input} as a .docx file: {exc}")

    totals = {}
    for old, new in pairs:
        total = 0
        for paragraph in all_paragraphs(document):
            if args.count:
                total += "".join(run.text for run in paragraph.runs).count(old)
            else:
                total += replace_in_paragraph(paragraph, old, new)
        totals[old] = total

    for old, total in totals.items():
        verb = "found" if args.count else "replaced"
        print(f"{total:4d} {verb}: {old!r}")
    if not args.count:
        document.save(str(args.output))
        print(f"Wrote {args.output}")
    missing = [old for old, total in totals.items() if total == 0]
    if missing:
        print("Not found: " + ", ".join(repr(m) for m in missing), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
