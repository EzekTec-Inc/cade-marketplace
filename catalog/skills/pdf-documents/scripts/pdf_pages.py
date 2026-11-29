#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Page-level PDF work with pypdf: info, merge, split, extract, rotate.

Usage:
    python pdf_pages.py info file.pdf
    python pdf_pages.py merge out.pdf a.pdf b.pdf c.pdf
    python pdf_pages.py split file.pdf out_folder              # one file per page
    python pdf_pages.py split file.pdf out_folder --every 10   # 10 pages per file
    python pdf_pages.py extract file.pdf out.pdf --pages 2-4,9
    python pdf_pages.py rotate file.pdf out.pdf --angle 90 --pages 1,3

Pages are 1-based. The input file is never changed. Add --password for an
encrypted input.
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    sys.exit("pypdf is not installed. Run: python -m pip install pypdf")


def parse_pages(spec, total):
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


def open_reader(path, password=None):
    path = Path(path)
    if not path.is_file():
        sys.exit(f"File not found: {path}")
    try:
        reader = PdfReader(str(path))
    except Exception as exc:
        sys.exit(f"Could not read {path}: {type(exc).__name__}: {exc}")
    if reader.is_encrypted:
        if password is None:
            sys.exit(f"{path} is encrypted; give --password")
        if not reader.decrypt(password):
            sys.exit(f"Wrong password for {path}")
    return reader


def refuse_overwrite(output, *inputs):
    for item in inputs:
        if Path(output).resolve() == Path(item).resolve():
            sys.exit("Refusing to overwrite an input file; write to a new name")


def save(writer, output):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as handle:
        writer.write(handle)
    print(f"Wrote {output} ({len(writer.pages)} pages)")


def cmd_info(args):
    if not Path(args.pdf).is_file():
        sys.exit(f"File not found: {args.pdf}")
    try:
        reader = PdfReader(str(args.pdf))
    except Exception as exc:
        sys.exit(f"Could not read {args.pdf}: {type(exc).__name__}: {exc}")
    info = {"file": str(args.pdf), "encrypted": reader.is_encrypted}
    if reader.is_encrypted:
        if args.password is None or not reader.decrypt(args.password):
            info["note"] = "encrypted; give the right --password to see more"
            print(json.dumps(info, indent=2))
            return
    meta = reader.metadata or {}
    sizes = {}
    for page in reader.pages:
        key = f"{float(page.mediabox.width):.0f} x {float(page.mediabox.height):.0f} pt, rotation {page.rotation}"
        sizes[key] = sizes.get(key, 0) + 1
    fields = reader.get_fields() or {}
    info.update({
        "pages": len(reader.pages),
        "metadata": {str(k).lstrip("/"): str(v) for k, v in meta.items()},
        "page_sizes": sizes,
        "form_fields": len(fields),
        "outline_entries": len(reader.outline),
    })
    print(json.dumps(info, indent=2, ensure_ascii=False))


def cmd_merge(args):
    refuse_overwrite(args.output, *args.inputs)
    writer = PdfWriter()
    for path in args.inputs:
        writer.append(open_reader(path, args.password))
    save(writer, args.output)


def cmd_split(args):
    reader = open_reader(args.pdf, args.password)
    total = len(reader.pages)
    if args.every < 1:
        sys.exit("--every must be 1 or more")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(args.pdf).stem
    for start in range(0, total, args.every):
        end = min(start + args.every, total)
        writer = PdfWriter()
        for index in range(start, end):
            writer.add_page(reader.pages[index])
        name = f"{stem}_p{start + 1:03d}.pdf" if args.every == 1 else f"{stem}_p{start + 1:03d}-{end:03d}.pdf"
        save(writer, args.out_dir / name)


def cmd_extract(args):
    refuse_overwrite(args.output, args.pdf)
    reader = open_reader(args.pdf, args.password)
    writer = PdfWriter()
    for index in parse_pages(args.pages, len(reader.pages)):
        writer.add_page(reader.pages[index])
    save(writer, args.output)


def cmd_rotate(args):
    refuse_overwrite(args.output, args.pdf)
    if args.angle % 90 != 0:
        sys.exit("--angle must be a multiple of 90")
    reader = open_reader(args.pdf, args.password)
    chosen = set(parse_pages(args.pages, len(reader.pages)))
    writer = PdfWriter()
    for index, page in enumerate(reader.pages):
        added = writer.add_page(page)
        if index in chosen:
            added.rotate(args.angle)
    save(writer, args.output)


def main():
    parser = argparse.ArgumentParser(description="Page-level PDF work with pypdf.")
    parser.add_argument("--password", default=None, help="Password for encrypted input files")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("info", help="Pages, sizes, metadata, form fields")
    p.add_argument("pdf", type=Path)
    p.set_defaults(func=cmd_info)

    p = sub.add_parser("merge", help="Join files in the order given")
    p.add_argument("output", type=Path)
    p.add_argument("inputs", type=Path, nargs="+")
    p.set_defaults(func=cmd_merge)

    p = sub.add_parser("split", help="Split into files of N pages")
    p.add_argument("pdf", type=Path)
    p.add_argument("out_dir", type=Path)
    p.add_argument("--every", type=int, default=1)
    p.set_defaults(func=cmd_split)

    p = sub.add_parser("extract", help="Copy chosen pages to a new file")
    p.add_argument("pdf", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--pages", required=True)
    p.set_defaults(func=cmd_extract)

    p = sub.add_parser("rotate", help="Rotate pages clockwise by a multiple of 90 degrees")
    p.add_argument("pdf", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--angle", type=int, required=True)
    p.add_argument("--pages", help="Pages to rotate (default: all)")
    p.set_defaults(func=cmd_rotate)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
