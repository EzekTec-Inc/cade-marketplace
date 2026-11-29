#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check that a draft's citations lead back to sources that were really fetched.

Usage:
    python check_citations.py draft.md sources.json
    python check_citations.py draft.md sources.json --references     # print a reference list
    python check_citations.py draft.md sources.json --json

sources.json is a list of objects, one per source:

    {
      "id": 1,
      "url": "https://example.org/report",
      "title": "Annual report 2024",
      "author": "Example Org",            (optional)
      "published": "2024-11-02",          (optional)
      "accessed": "2025-03-14",
      "saved_text": "sources/01.txt",     (the fetched page text, relative to sources.json)
      "quotes": ["exact words copied from the saved text", "..."]
    }

The draft cites sources as [1], [2][3], [1, 4] or [2-4].

Errors (exit code 1):
  - a citation number with no entry in sources.json
  - a source without url, accessed date or saved text file, or whose file is missing or empty
  - a quote in sources.json that is not in that source's saved text
  - a quotation in the draft ("..." of five words or more, followed by a citation)
    that is not in the cited source's saved text
Warnings:
  - a source that is never cited
  - a sentence with a figure (number, percentage, year) and no citation in its paragraph
  - the draft has no reference list, or a cited source's URL is missing from it

Comparison ignores differences in spacing, line breaks, straight or curly quote
marks and dash types; apart from that the words must match exactly.
Standard library only.
"""

import argparse
import json
import re
import sys
from pathlib import Path

CITATION = re.compile(r"(?<!\!)\[(\d+(?:\s*[,;–-]\s*\d+)*)\](?!\()")
QUOTED = re.compile(r"[\"“]([^\"“”]{20,}?)[\"”]\s*((?:\[\d+(?:\s*[,;–-]\s*\d+)*\]\s*)+)")
FIGURE = re.compile(r"\d+(?:[.,]\d+)?\s*(?:%|percent|per cent|million|billion|thousand)|\b(?:1[5-9]|20)\d{2}\b|\b\d{2,}(?:[.,]\d+)?\b")
REFERENCES_HEADING = re.compile(r"^#{1,6}\s*(sources|references|bibliography|works cited|citations)\b.*$", re.I | re.M)


def normalise(text):
    text = text.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    text = re.sub(r"[‐‑‒–—]", "-", text)
    text = text.replace(" ", " ")
    return re.sub(r"\s+", " ", text).strip()


def expand(group):
    """'1, 3-5' -> [1, 3, 4, 5]"""
    numbers = []
    for part in re.split(r"[,;]", group):
        part = part.strip()
        span = re.split(r"\s*[–-]\s*", part)
        if len(span) == 2 and span[0].isdigit() and span[1].isdigit():
            numbers.extend(range(int(span[0]), int(span[1]) + 1))
        elif part.isdigit():
            numbers.append(int(part))
    return numbers


def reference_line(source):
    parts = []
    if source.get("author"):
        parts.append(f"{source['author']}.")
    parts.append(f"{source.get('title') or source.get('url')}.")
    if source.get("published"):
        parts.append(f"Published {source['published']}.")
    parts.append(f"{source.get('url')}")
    parts.append(f"(accessed {source.get('accessed', 'date not recorded')})")
    return f"[{source['id']}] " + " ".join(parts)


def main():
    parser = argparse.ArgumentParser(description="Check a draft's citations against the fetched sources.")
    parser.add_argument("draft", type=Path)
    parser.add_argument("sources", type=Path)
    parser.add_argument("--references", action="store_true", help="Print a reference list built from sources.json and stop")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    for path in (args.draft, args.sources):
        if not path.is_file():
            sys.exit(f"File not found: {path}")
    try:
        sources = json.loads(args.sources.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        sys.exit(f"{args.sources} is not valid JSON: {exc}")
    if not isinstance(sources, list) or not all(isinstance(s, dict) and "id" in s for s in sources):
        sys.exit("sources.json must be a list of objects, each with an \"id\"")
    by_id = {}
    errors, warnings = [], []
    for source in sources:
        if source["id"] in by_id:
            errors.append(f"source id {source['id']} appears twice in sources.json")
        by_id[source["id"]] = source

    if args.references:
        sys.stdout.reconfigure(encoding="utf-8")
        print("## Sources\n")
        for source in sorted(sources, key=lambda s: s["id"]):
            print(reference_line(source))
        return

    draft = args.draft.read_text(encoding="utf-8-sig")
    heading = REFERENCES_HEADING.search(draft)
    body = draft[: heading.start()] if heading else draft
    reference_section = draft[heading.start():] if heading else ""

    # 1. sources: complete, saved, quotes present
    texts = {}
    for source in sources:
        sid = source["id"]
        for field in ("url", "accessed", "saved_text"):
            if not source.get(field):
                errors.append(f"source [{sid}] has no \"{field}\"")
        saved = source.get("saved_text")
        if saved:
            path = (args.sources.parent / saved)
            if not path.is_file():
                errors.append(f"source [{sid}]: saved text file not found: {saved}")
            else:
                content = path.read_text(encoding="utf-8-sig", errors="replace")
                if len(content.strip()) < 50:
                    errors.append(f"source [{sid}]: saved text file is empty or nearly empty: {saved}")
                texts[sid] = normalise(content)
        for quote in source.get("quotes", []):
            if sid in texts and normalise(quote) not in texts[sid]:
                errors.append(f"source [{sid}]: this quote is not in its saved text: \"{quote[:80]}\"")

    # 2. citations in the draft
    cited = []
    for match in CITATION.finditer(body):
        cited.extend(expand(match.group(1)))
    for number in sorted(set(cited)):
        if number not in by_id:
            errors.append(f"the draft cites [{number}], which is not in sources.json")
    for sid in sorted(by_id):
        if sid not in cited:
            warnings.append(f"source [{sid}] is in sources.json but never cited")
    if not cited:
        warnings.append("the draft contains no citations")

    # 3. quotations in the draft
    for match in QUOTED.finditer(body):
        quotation = match.group(1)
        if len(quotation.split()) < 5:
            continue
        numbers = [n for group in re.findall(r"\[([^\]]+)\]", match.group(2)) for n in expand(group)]
        wanted = normalise(quotation).rstrip(".,;:")
        known = [n for n in numbers if n in texts]
        if known and not any(wanted in texts[n] for n in known):
            errors.append(
                f"quotation not found in the saved text of {', '.join(f'[{n}]' for n in known)}: \"{quotation[:80]}\""
            )

    # 4. figures without a citation in the paragraph
    for paragraph in re.split(r"\n\s*\n", body):
        stripped = paragraph.strip()
        if not stripped or stripped.startswith(("#", "```")):
            continue
        if CITATION.search(stripped):
            continue
        without_links = re.sub(r"\(https?://[^)]+\)|https?://\S+", "", stripped)
        if FIGURE.search(without_links):
            first_line = stripped.splitlines()[0][:90]
            warnings.append(f"paragraph with a figure or year and no citation: \"{first_line}\"")

    # 5. reference list
    if not heading:
        warnings.append("the draft has no reference list (a heading such as '## Sources')")
    else:
        for number in sorted(set(cited)):
            source = by_id.get(number)
            if source and source.get("url") and source["url"] not in reference_section:
                warnings.append(f"the reference list does not show the URL of [{number}]: {source['url']}")

    result = {
        "draft": str(args.draft), "sources": len(sources), "citations": len(cited),
        "sources_cited": len(set(cited) & set(by_id)), "errors": errors, "warnings": warnings,
    }
    sys.stdout.reconfigure(encoding="utf-8")
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"{args.draft}: {len(cited)} citations to {result['sources_cited']} of {len(sources)} sources")
        for item in errors:
            print(f"ERROR   {item}")
        for item in warnings:
            print(f"WARNING {item}")
        if not errors and not warnings:
            print("No problems found.")
        print("This checks that citations and quotations lead to saved sources. "
              "It cannot tell whether a paraphrase is faithful: read each cited passage yourself.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
