#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Collect the commits between two points of a git history, ready for a changelog.

Usage:
    python git_changes.py                         # last tag .. HEAD, in the current repository
    python git_changes.py --from v1.4.0 --to v1.5.0
    python git_changes.py --repo path/to/repo --since 2025-03-01
    python git_changes.py --files --json --out changes.json
    python git_changes.py --list-tags

Each commit is printed with its hash, date, author, subject, body, changed
files (with --files), issue and pull-request numbers, and, when the subject
follows the Conventional Commits form `type(scope)!: text`, its type, scope
and breaking marker. Commits are sorted into provisional groups; the groups are
a starting point for the writer, not a finished changelog.

Only reads the repository (git log, git describe, git tag, git remote). Needs
git on PATH. Works on Windows, macOS and Linux.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RECORD, FIELD = "\x1e", "\x1f"
CONVENTIONAL = re.compile(r"^(?P<type>[A-Za-z]+)(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?:\s+(?P<text>.+)$")
REFERENCE = re.compile(r"(?<![\w&])#(\d+)\b")
GROUPS = {
    "feat": "Added", "feature": "Added",
    "fix": "Fixed", "bugfix": "Fixed",
    "perf": "Changed", "revert": "Changed", "change": "Changed",
    "deprecate": "Deprecated", "remove": "Removed", "security": "Security",
    "docs": "Internal", "doc": "Internal", "test": "Internal", "tests": "Internal",
    "chore": "Internal", "ci": "Internal", "build": "Internal",
    "refactor": "Internal", "style": "Internal",
}
ORDER = ["Breaking", "Added", "Changed", "Deprecated", "Removed", "Fixed", "Security", "Unsorted", "Internal"]


def git(repo, *args, check=True):
    result = subprocess.run(
        ["git", "-c", "core.quotepath=off", "-C", str(repo), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if check and result.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout if result.returncode == 0 else None


def web_url(remote):
    """https URL of the repository page for common hosts, or None."""
    if not remote:
        return None
    remote = remote.strip()
    match = re.match(r"^(?:git@|ssh://git@)([^:/]+)[:/](.+?)(?:\.git)?/?$", remote)
    if match:
        return f"https://{match.group(1)}/{match.group(2)}"
    match = re.match(r"^https?://(?:[^@/]+@)?([^/]+)/(.+?)(?:\.git)?/?$", remote)
    if match:
        return f"https://{match.group(1)}/{match.group(2)}"
    return None


def parse_commit(fields, with_files):
    full, short, date, author, subject, body, files = (fields + [""] * 7)[:7]
    commit = {
        "hash": full.strip(), "short": short, "date": date, "author": author,
        "subject": subject.strip(), "body": body.strip(),
    }
    match = CONVENTIONAL.match(commit["subject"])
    breaking = False
    if match:
        commit["type"] = match.group("type").lower()
        commit["scope"] = match.group("scope")
        commit["text"] = match.group("text")
        breaking = bool(match.group("bang"))
    if re.search(r"^BREAKING[ -]CHANGE:", commit["body"], re.M):
        breaking = True
    commit["breaking"] = breaking
    commit["references"] = sorted({int(n) for n in REFERENCE.findall(commit["subject"] + "\n" + commit["body"])})
    if with_files:
        commit["files"] = [line for line in files.strip().splitlines() if line.strip()]
    if breaking:
        commit["group"] = "Breaking"
    elif match:
        commit["group"] = GROUPS.get(commit["type"], "Unsorted")
    else:
        commit["group"] = "Unsorted"
    return commit


def main():
    parser = argparse.ArgumentParser(description="Collect commits for a changelog.")
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Repository folder (default: current folder)")
    parser.add_argument("--from", dest="start", help="Older end, not included (tag, branch or hash). Default: the latest tag before --to")
    parser.add_argument("--to", dest="end", default="HEAD", help="Newer end, included (default: HEAD)")
    parser.add_argument("--since", help="Only commits after this date (YYYY-MM-DD); used with or without --from")
    parser.add_argument("--path", action="append", default=[], help="Only commits touching this path (repeatable)")
    parser.add_argument("--include-merges", action="store_true", help="Keep merge commits")
    parser.add_argument("--files", action="store_true", help="List the files each commit changed")
    parser.add_argument("--list-tags", action="store_true", help="Print the newest tags with their dates and stop")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out", type=Path, help="Write to this file (UTF-8) instead of the screen")
    args = parser.parse_args()

    if shutil.which("git") is None:
        sys.exit("git was not found on PATH.")
    if git(args.repo, "rev-parse", "--git-dir", check=False) is None:
        sys.exit(f"{args.repo} is not inside a git repository.")

    if args.list_tags:
        out = git(args.repo, "tag", "--sort=-creatordate", "--format=%(refname:short)\t%(creatordate:short)")
        lines = out.strip().splitlines()[:30]
        print("\n".join(lines) if lines else "No tags in this repository.")
        return

    start = args.start
    start_note = None
    if start is None and not args.since:
        found = git(args.repo, "describe", "--tags", "--abbrev=0", args.end, check=False)
        if found:
            start = found.strip()
            if git(args.repo, "rev-parse", f"{start}^{{commit}}").strip() == git(args.repo, "rev-parse", f"{args.end}^{{commit}}").strip():
                # --to is itself tagged: compare with the tag before it
                earlier = git(args.repo, "describe", "--tags", "--abbrev=0", f"{start}^", check=False)
                start = earlier.strip() if earlier else None
                if start is None:
                    start_note = f"{args.end} carries the first tag; all history up to it is included"
        else:
            start_note = "no tag found; all history is included"
    revision = f"{start}..{args.end}" if start else args.end

    pretty = RECORD + FIELD.join(["%H", "%h", "%ad", "%an", "%s", "%b"]) + FIELD
    command = ["log", "--date=short", f"--pretty=format:{pretty}"]
    if not args.include_merges:
        command.append("--no-merges")
    if args.since:
        command.append(f"--since={args.since}")
    if args.files:
        command.append("--name-only")
    command.append(revision)
    if args.path:
        command += ["--", *args.path]
    raw = git(args.repo, *command)

    commits = [
        parse_commit(record.split(FIELD), args.files)
        for record in raw.split(RECORD) if record.strip()
    ]
    remote = git(args.repo, "remote", "get-url", "origin", check=False)
    result = {
        "repository": str(Path(args.repo).resolve()),
        "web_url": web_url(remote),
        "from": start,
        "to": args.end,
        "since": args.since,
        "note": start_note,
        "commit_count": len(commits),
        "conventional_commits": sum(1 for c in commits if "type" in c),
        "groups": {name: [c for c in commits if c["group"] == name] for name in ORDER},
    }
    result["groups"] = {name: items for name, items in result["groups"].items() if items}

    if args.json:
        output = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    else:
        lines = [
            f"Repository: {result['repository']}",
            f"Range: {start or '(start of history)'} .. {args.end}" + (f", since {args.since}" if args.since else ""),
            f"Commits: {len(commits)} ({result['conventional_commits']} in Conventional Commits form)",
        ]
        if result["web_url"]:
            lines.append(f"Web: {result['web_url']}")
        if start_note:
            lines.append(f"Note: {start_note}")
        for name, items in result["groups"].items():
            lines += ["", f"## {name} ({len(items)})"]
            for c in items:
                extra = [f"#{n}" for n in c["references"] if f"#{n}" not in c["subject"]]
                refs = " (refs " + " ".join(extra) + ")" if extra else ""
                lines.append(f"- {c['short']} {c['date']} {c['author']}: {c['subject']}{refs}")
                for body_line in c["body"].splitlines():
                    if body_line.strip():
                        lines.append(f"      {body_line.rstrip()}")
                for name_ in c.get("files", []):
                    lines.append(f"      file: {name_}")
        output = "\n".join(lines) + "\n"

    if args.out:
        args.out.write_text(output, encoding="utf-8", newline="\n")
        print(f"Wrote {args.out} ({len(commits)} commits)")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(output)


if __name__ == "__main__":
    main()
