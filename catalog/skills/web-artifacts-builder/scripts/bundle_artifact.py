#!/usr/bin/env python3
"""
Bundle a React app into one self-contained HTML file (bundle.html).

Works on Windows, macOS and Linux. Run it from the project root (the folder
with package.json and index.html):

    python <path-to-skill>/scripts/bundle_artifact.py
"""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

BUNDLE_DEPS = ["parcel", "@parcel/config-default", "parcel-resolver-tspaths", "html-inline"]

PARCELRC = """{
  "extends": "@parcel/config-default",
  "resolvers": ["parcel-resolver-tspaths", "..."]
}
"""


def fail(message):
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)


def run(cmd, cwd, capture=False):
    print("> " + " ".join(str(c) for c in cmd), flush=True)
    result = subprocess.run(
        cmd, cwd=cwd, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE if capture else None,
    )
    if result.returncode != 0:
        fail(f"command failed with exit code {result.returncode}: {' '.join(str(c) for c in cmd)}")
    return result.stdout


def pnpm_command():
    """How to call pnpm here: the installed pnpm when it works, else `npx pnpm`."""
    pnpm = shutil.which("pnpm")
    if pnpm:
        check = subprocess.run([pnpm, "--version"], capture_output=True, stdin=subprocess.DEVNULL)
        if check.returncode == 0:
            return [pnpm]
    npx = shutil.which("npx")
    if npx:
        print("pnpm is not usable on PATH; running it through npx (nothing is installed globally).")
        return [npx, "--yes", "pnpm@10"]
    fail("neither a working pnpm nor npx was found on PATH. Install Node.js 18+ (with npm) and run this again.")


def main():
    parser = argparse.ArgumentParser(description="Bundle a React app into a single HTML file.")
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="Project root (default: current folder)")
    parser.add_argument("--output", default="bundle.html", help="Output file name inside the project (default: bundle.html)")
    args = parser.parse_args()

    project = args.project.resolve()
    if not (project / "package.json").exists():
        fail(f"no package.json in {project}. Run this from the project root or pass --project.")
    if not (project / "index.html").exists():
        fail(f"no index.html in {project}. The bundler needs an index.html entry point.")
    pnpm = pnpm_command()

    print("Installing bundling dependencies...")
    run([*pnpm, "add", "-D", *BUNDLE_DEPS], cwd=project)

    parcelrc = project / ".parcelrc"
    if not parcelrc.exists():
        print("Creating Parcel configuration with path alias support...")
        parcelrc.write_text(PARCELRC, encoding="utf-8", newline="\n")

    # Current Radix UI packages are resolved through package.json "exports",
    # which Parcel's resolver follows only when this setting is on.
    package_json = project / "package.json"
    package = json.loads(package_json.read_text(encoding="utf-8"))
    resolver = package.setdefault("@parcel/resolver-default", {})
    if resolver.get("packageExports") is not True:
        print("Enabling package exports for Parcel in package.json...")
        resolver["packageExports"] = True
        package_json.write_text(json.dumps(package, indent=2) + "\n", encoding="utf-8")

    print("Cleaning previous build...")
    dist = project / "dist"
    if dist.is_dir():
        shutil.rmtree(dist)
    output = project / args.output
    if output.exists():
        output.unlink()

    print("Building with Parcel...")
    run([*pnpm, "exec", "parcel", "build", "index.html", "--dist-dir", "dist", "--no-source-maps"], cwd=project)

    print("Inlining all assets into a single HTML file...")
    html = run([*pnpm, "exec", "html-inline", "dist/index.html"], cwd=project, capture=True)
    if not html or not html.strip():
        fail("html-inline produced no output.")
    output.write_bytes(html)

    size_kb = output.stat().st_size / 1024
    print()
    print(f"Bundle complete: {output} ({size_kb:.0f} KB)")
    print("Open it in a browser to check it.")


if __name__ == "__main__":
    main()
