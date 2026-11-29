#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""List who speaks in a meeting transcript, and number its lines for citing.

Usage:
    python transcript_speakers.py meeting.txt
    python transcript_speakers.py meeting.vtt --numbered meeting.numbered.txt
    python transcript_speakers.py meeting.srt --json

Reads plain text, Markdown, WebVTT (.vtt) and SubRip (.srt). Recognises these
ways of marking a speaker:

    Ana Ruiz: text                  [00:01:02] Ana Ruiz: text
    Ana Ruiz (00:01:02): text       <v Ana Ruiz>text</v>          (WebVTT)
    Ana Ruiz   0:01:02              (name and time on one line, text below)

Prints each speaker label with its number of turns and words and the first and
last time stamp, marks labels seen only once (a person who spoke once, or a
heading such as "Agenda:"), and says how many lines have no speaker. A line
that directly follows a speaker's line without a label of its own is counted
as that speaker continuing. With --numbered it
also writes the transcript as "L<number> | [time] speaker: text" lines, so
that every finding can point at a line.

The list shows labels found in the file, nothing more. It does not know who
was in the room without speaking, and it cannot tell two people with the same
label apart. Standard library only.
"""

import argparse
import json
import re
import sys
from pathlib import Path

TIME = r"\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d{1,3})?"
NAME = r"[^\W\d_][\w.'’\-]*(?: [\w.'’\-]+){0,4}"
CUE = re.compile(rf"^\s*({TIME})\s*-->\s*({TIME})")
VOICE = re.compile(r"<v(?:\.[^ >]*)?\s+([^>]+)>(.*?)(?:</v>|$)")
LABELLED = re.compile(
    rf"^\s*(?:[\[(]?({TIME})[\])]?\s*[-–—]?\s*)?({NAME})\s*(?:[\[(]({TIME})[\])])?\s*:\s+(\S.*)$"
)
NAME_THEN_TIME = re.compile(rf"^\s*({NAME})\s{{2,}}({TIME})\s*$|^\s*({NAME})\s+[\[(]({TIME})[\])]\s*$")
TAGS = re.compile(r"</?[^>]+>")
NOT_NAMES = {"http", "https", "note", "notes", "re", "subject", "to", "from", "cc", "date", "time", "webvtt"}


def read_text(path):
    data = path.read_bytes()
    for encoding in ("utf-8-sig", "utf-16", "cp1252"):
        try:
            return data.decode(encoding)
        except UnicodeError:
            continue
    return data.decode("utf-8", errors="replace")


def parse(text):
    """Return a list of turns: {line, time, speaker, text}. speaker may be None."""
    turns = []
    cue_time = None
    pending = None            # speaker announced on its own line, text follows
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.upper().startswith("WEBVTT") or stripped.isdigit():
            if not stripped:
                pending = None
            continue
        if stripped.startswith(("NOTE", "STYLE", "REGION")) and len(stripped.split()) <= 1:
            continue
        cue = CUE.match(stripped)
        if cue:
            cue_time = cue.group(1)
            continue
        voice = VOICE.search(stripped)
        if voice:
            turns.append({"line": number, "time": cue_time, "speaker": voice.group(1).strip(),
                          "text": TAGS.sub("", voice.group(2)).strip()})
            continue
        alone = NAME_THEN_TIME.match(stripped)
        if alone:
            name = alone.group(1) or alone.group(3)
            pending = {"speaker": name.strip(), "time": alone.group(2) or alone.group(4), "used": False}
            continue
        labelled = LABELLED.match(stripped)
        if labelled and labelled.group(2).split()[0].lower() not in NOT_NAMES:
            turns.append({"line": number, "time": labelled.group(1) or labelled.group(3) or cue_time,
                          "speaker": labelled.group(2).strip(), "text": labelled.group(4).strip()})
            pending = None
            continue
        if pending:
            turn = {"line": number, "time": pending["time"], "speaker": pending["speaker"],
                    "text": TAGS.sub("", stripped)}
            if pending["used"]:
                turn["continued"] = True
            pending["used"] = True
            turns.append(turn)
            continue
        # continuation of the previous turn, or text with no speaker
        turns.append({"line": number, "time": cue_time, "speaker": None, "text": TAGS.sub("", stripped),
                      "continues": bool(turns) and turns[-1]["line"] == number - 1})
    # a line right after a speaker's line, without its own label, belongs to that speaker
    for index, turn in enumerate(turns):
        if turn["speaker"] is None and turn.pop("continues", False) and index > 0:
            turn["speaker"] = turns[index - 1]["speaker"]
            turn["continued"] = True
        turn.pop("continues", None)
    return turns


def main():
    parser = argparse.ArgumentParser(description="List who speaks in a meeting transcript.")
    parser.add_argument("transcript", type=Path)
    parser.add_argument("--numbered", type=Path, help="Also write the transcript with line numbers to this file")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not args.transcript.is_file():
        sys.exit(f"File not found: {args.transcript}")
    text = read_text(args.transcript)
    if not text.strip():
        sys.exit("The transcript file is empty.")
    turns = parse(text)

    speakers = {}
    for turn in turns:
        name = turn["speaker"]
        if name is None:
            continue
        entry = speakers.setdefault(name, {"label": name, "turns": 0, "words": 0, "first_time": None,
                                           "last_time": None, "first_line": turn["line"]})
        if not turn.get("continued"):
            entry["turns"] += 1
        entry["words"] += len(turn["text"].split())
        if turn["time"]:
            entry["first_time"] = entry["first_time"] or turn["time"]
            entry["last_time"] = turn["time"]
    labels = sorted(speakers.values(), key=lambda s: (-s["turns"], -s["words"]))
    unlabelled = [t for t in turns if t["speaker"] is None]
    result = {
        "file": str(args.transcript),
        "lines_with_content": len(turns),
        "speaker_labels": labels,
        "lines_without_speaker": len(unlabelled),
        "has_time_stamps": any(t["time"] for t in turns),
    }

    if args.numbered:
        lines = []
        for turn in turns:
            time = f"[{turn['time']}] " if turn["time"] else ""
            who = ""
            if turn["speaker"]:
                who = f"{turn['speaker']} (continued): " if turn.get("continued") else f"{turn['speaker']}: "
            lines.append(f"L{turn['line']} | {time}{who}{turn['text']}")
        args.numbered.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        result["numbered_file"] = str(args.numbered)

    if args.json:
        sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{result['file']}: {result['lines_with_content']} lines with content, "
          f"time stamps: {'yes' if result['has_time_stamps'] else 'no'}")
    if not speakers:
        print("No speaker labels found. Who said what cannot be told from this file.")
    if labels:
        print("\nSpeaker labels found:")
        for s in labels:
            span = f", {s['first_time']} to {s['last_time']}" if s["first_time"] else ""
            check = f"   <- one turn only, line {s['first_line']}: a person, or a heading?" if s["turns"] == 1 else ""
            print(f"  {s['label']}: {s['turns']} turn(s), {s['words']} words{span}{check}")
    print(f"\nLines without a speaker: {result['lines_without_speaker']}")
    if args.numbered:
        print(f"Numbered transcript: {args.numbered}")


if __name__ == "__main__":
    main()
