#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""List and fill the form fields of a PDF (AcroForm) with pypdf.

Usage:
    python pdf_forms.py list form.pdf                    # names, types, values, choices
    python pdf_forms.py fill form.pdf filled.pdf --data values.json
    python pdf_forms.py fill form.pdf filled.pdf --set name="Ada Lovelace" --set agree=/Yes

values.json is an object of field name to value. For a checkbox or radio group
give one of the states that `list` prints (for example "/Yes" and "/Off").

After writing, the output is read back and each value compared. A PDF with no
AcroForm fields (a flat or scanned form, or an XFA-only form) cannot be filled
this way; the script says so and writes nothing.
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    sys.exit("pypdf is not installed. Run: python -m pip install pypdf")

FIELD_TYPES = {"/Tx": "text", "/Btn": "button (checkbox or radio)", "/Ch": "choice", "/Sig": "signature"}


def open_reader(path, password):
    if not Path(path).is_file():
        sys.exit(f"File not found: {path}")
    try:
        reader = PdfReader(str(path))
    except Exception as exc:
        sys.exit(f"Could not read {path}: {type(exc).__name__}: {exc}")
    if reader.is_encrypted and not reader.decrypt(password or ""):
        sys.exit(f"{path} is encrypted; give the right --password")
    return reader


def describe(reader):
    fields = reader.get_fields() or {}
    out = []
    for name, field in fields.items():
        entry = {
            "name": name,
            "type": FIELD_TYPES.get(str(field.get("/FT")), str(field.get("/FT"))),
            "value": None if field.get("/V") is None else str(field.get("/V")),
        }
        if field.get("/_States_"):
            entry["states"] = [str(s) for s in field["/_States_"]]
        if field.get("/Opt"):
            entry["options"] = [str(o) for o in field["/Opt"]]
        if field.get("/TU"):
            entry["label"] = str(field["/TU"])
        out.append(entry)
    return out


def cmd_list(args):
    reader = open_reader(args.pdf, args.password)
    fields = describe(reader)
    if not fields:
        print("No AcroForm fields in this PDF. It cannot be filled as a form.", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(fields, indent=2, ensure_ascii=False))


def cmd_fill(args):
    if Path(args.output).resolve() == Path(args.pdf).resolve():
        sys.exit("Refusing to overwrite the input file; write to a new name")
    values = {}
    if args.data:
        values = json.loads(Path(args.data).read_text(encoding="utf-8"))
        if not isinstance(values, dict):
            sys.exit("--data must be a JSON object of field name to value")
    for item in args.set or []:
        if "=" not in item:
            sys.exit(f"--set needs NAME=VALUE, got {item!r}")
        name, value = item.split("=", 1)
        values[name] = value
    if not values:
        sys.exit("Nothing to fill: give --data FILE or --set NAME=VALUE")

    reader = open_reader(args.pdf, args.password)
    known = {f["name"]: f for f in describe(reader)}
    if not known:
        sys.exit("No AcroForm fields in this PDF. It cannot be filled as a form. Nothing written.")
    unknown = sorted(set(values) - set(known))
    if unknown:
        sys.exit("Unknown field name(s): " + ", ".join(unknown) + ". Run `list` to see the names. Nothing written.")
    for name, value in values.items():
        states = known[name].get("states")
        if states and str(value) not in states:
            sys.exit(f"Field {name!r} accepts only {states}, got {value!r}. Nothing written.")

    writer = PdfWriter(clone_from=reader)
    for page in writer.pages:
        on_page = {
            str(annot.get_object().get("/T")) for annot in page.get("/Annots", [])
            if annot.get_object().get("/T") is not None
        }
        # A field's short name is the last part of its full dotted name.
        subset = {k: v for k, v in values.items() if k in on_page or k.split(".")[-1] in on_page}
        if subset:
            writer.update_page_form_field_values(page, subset, auto_regenerate=False)
    # Ask viewers to draw the field contents from the new values.
    writer.set_need_appearances_writer(True)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "wb") as handle:
        writer.write(handle)

    after = {f["name"]: f["value"] for f in describe(PdfReader(str(args.output)))}
    failed = {k: (str(v), after.get(k)) for k, v in values.items() if after.get(k) != str(v)}
    print(f"Wrote {args.output}; {len(values) - len(failed)} of {len(values)} field(s) confirmed by reading the file back")
    if failed:
        for name, (wanted, got) in failed.items():
            print(f"  NOT SET {name!r}: wanted {wanted!r}, file has {got!r}", file=sys.stderr)
        sys.exit(3)


def main():
    parser = argparse.ArgumentParser(description="List and fill PDF form fields.")
    parser.add_argument("--password", default=None)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("list", help="Show the form's fields")
    p.add_argument("pdf", type=Path)
    p.set_defaults(func=cmd_list)
    p = sub.add_parser("fill", help="Fill fields and write a new file")
    p.add_argument("pdf", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--data", type=Path, help="JSON file: {field name: value}")
    p.add_argument("--set", action="append", metavar="NAME=VALUE")
    p.set_defaults(func=cmd_fill)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
