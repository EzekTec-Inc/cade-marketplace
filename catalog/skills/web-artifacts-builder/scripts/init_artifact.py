#!/usr/bin/env python3
"""
Create a React + TypeScript + Vite project set up for Tailwind CSS and shadcn/ui.

Works on Windows, macOS and Linux. Needs Node.js 18+ and network access.
Uses pnpm when it is installed, otherwise runs pnpm through npx.

Usage:
    python scripts/init_artifact.py <project-name>
    python scripts/init_artifact.py <project-name> --components button card dialog
    python scripts/init_artifact.py <project-name> --no-components

shadcn/ui components are not shipped with this skill. They are fetched from the
shadcn/ui registry with its own CLI (pinned below) while this script runs.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

TAILWIND_VERSION = "3.4.1"
VITE_VERSION_NODE_18 = "5.4.11"
SHADCN_CLI = "shadcn@2.1.8"

DEFAULT_COMPONENTS = [
    "accordion", "alert", "aspect-ratio", "avatar", "badge", "breadcrumb",
    "button", "calendar", "card", "carousel", "checkbox", "collapsible",
    "command", "context-menu", "dialog", "drawer", "dropdown-menu", "form",
    "hover-card", "input", "label", "menubar", "navigation-menu", "popover",
    "progress", "radio-group", "resizable", "scroll-area", "select",
    "separator", "sheet", "skeleton", "slider", "sonner", "switch", "table",
    "tabs", "textarea", "toast", "toggle", "toggle-group", "tooltip",
]

# Packages whose current major no longer matches the component code that the
# pinned CLI writes; they are set back to the major the component was written for.
COMPONENT_PINS = {
    "resizable": ["react-resizable-panels@^2"],
}

BASE_DEV_DEPS = [
    f"tailwindcss@{TAILWIND_VERSION}", "postcss", "autoprefixer", "@types/node",
    "tailwindcss-animate",
]
BASE_DEPS = [
    "class-variance-authority", "clsx", "tailwind-merge", "lucide-react", "next-themes",
]

POSTCSS_CONFIG = """export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
"""

TAILWIND_CONFIG = """/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: ["class"],
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        border: "hsl(var(--border))",
        input: "hsl(var(--input))",
        ring: "hsl(var(--ring))",
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        primary: {
          DEFAULT: "hsl(var(--primary))",
          foreground: "hsl(var(--primary-foreground))",
        },
        secondary: {
          DEFAULT: "hsl(var(--secondary))",
          foreground: "hsl(var(--secondary-foreground))",
        },
        destructive: {
          DEFAULT: "hsl(var(--destructive))",
          foreground: "hsl(var(--destructive-foreground))",
        },
        muted: {
          DEFAULT: "hsl(var(--muted))",
          foreground: "hsl(var(--muted-foreground))",
        },
        accent: {
          DEFAULT: "hsl(var(--accent))",
          foreground: "hsl(var(--accent-foreground))",
        },
        popover: {
          DEFAULT: "hsl(var(--popover))",
          foreground: "hsl(var(--popover-foreground))",
        },
        card: {
          DEFAULT: "hsl(var(--card))",
          foreground: "hsl(var(--card-foreground))",
        },
      },
      borderRadius: {
        lg: "var(--radius)",
        md: "calc(var(--radius) - 2px)",
        sm: "calc(var(--radius) - 4px)",
      },
      keyframes: {
        "accordion-down": {
          from: { height: "0" },
          to: { height: "var(--radix-accordion-content-height)" },
        },
        "accordion-up": {
          from: { height: "var(--radix-accordion-content-height)" },
          to: { height: "0" },
        },
      },
      animation: {
        "accordion-down": "accordion-down 0.2s ease-out",
        "accordion-up": "accordion-up 0.2s ease-out",
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
}
"""

INDEX_CSS = """@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root {
    --background: 0 0% 100%;
    --foreground: 0 0% 3.9%;
    --card: 0 0% 100%;
    --card-foreground: 0 0% 3.9%;
    --popover: 0 0% 100%;
    --popover-foreground: 0 0% 3.9%;
    --primary: 0 0% 9%;
    --primary-foreground: 0 0% 98%;
    --secondary: 0 0% 96.1%;
    --secondary-foreground: 0 0% 9%;
    --muted: 0 0% 96.1%;
    --muted-foreground: 0 0% 45.1%;
    --accent: 0 0% 96.1%;
    --accent-foreground: 0 0% 9%;
    --destructive: 0 84.2% 60.2%;
    --destructive-foreground: 0 0% 98%;
    --border: 0 0% 89.8%;
    --input: 0 0% 89.8%;
    --ring: 0 0% 3.9%;
    --radius: 0.5rem;
  }

  .dark {
    --background: 0 0% 3.9%;
    --foreground: 0 0% 98%;
    --card: 0 0% 3.9%;
    --card-foreground: 0 0% 98%;
    --popover: 0 0% 3.9%;
    --popover-foreground: 0 0% 98%;
    --primary: 0 0% 98%;
    --primary-foreground: 0 0% 9%;
    --secondary: 0 0% 14.9%;
    --secondary-foreground: 0 0% 98%;
    --muted: 0 0% 14.9%;
    --muted-foreground: 0 0% 63.9%;
    --accent: 0 0% 14.9%;
    --accent-foreground: 0 0% 98%;
    --destructive: 0 62.8% 30.6%;
    --destructive-foreground: 0 0% 98%;
    --border: 0 0% 14.9%;
    --input: 0 0% 14.9%;
    --ring: 0 0% 83.1%;
  }
}

@layer base {
  * {
    @apply border-border;
  }
  body {
    @apply bg-background text-foreground;
  }
}
"""

VITE_CONFIG = """import path from "path";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
});
"""

COMPONENTS_JSON = {
    "$schema": "https://ui.shadcn.com/schema.json",
    "style": "default",
    "rsc": False,
    "tsx": True,
    "tailwind": {
        "config": "tailwind.config.cjs",
        "css": "src/index.css",
        "baseColor": "slate",
        "cssVariables": True,
        "prefix": "",
    },
    "aliases": {
        "components": "@/components",
        "utils": "@/lib/utils",
        "ui": "@/components/ui",
        "lib": "@/lib",
        "hooks": "@/hooks",
    },
}

LIB_UTILS = """import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
"""


def fail(message):
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)


def run(cmd, cwd=None):
    print("> " + " ".join(str(c) for c in cmd), flush=True)
    result = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL)
    if result.returncode != 0:
        fail(f"command failed with exit code {result.returncode}: {' '.join(str(c) for c in cmd)}")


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


def node_major():
    node = shutil.which("node")
    if not node:
        fail("Node.js was not found. Install Node.js 18 or higher and run this again.")
    out = subprocess.run([node, "-v"], capture_output=True, text=True).stdout.strip()
    match = re.match(r"v?(\d+)", out)
    if not match:
        fail(f"could not read the Node.js version from {out!r}")
    return int(match.group(1)), out


def strip_json_comments(text):
    """Remove // and /* */ comments and trailing commas (tsconfig files allow them)."""
    out = []
    i, n = 0, len(text)
    in_string = False
    while i < n:
        ch = text[i]
        if in_string:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 1
            elif ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
            out.append(ch)
        elif text.startswith("//", i):
            while i < n and text[i] != "\n":
                i += 1
            continue
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            i = n if end == -1 else end + 2
            continue
        else:
            out.append(ch)
        i += 1
    return re.sub(r",(\s*[}\]])", r"\1", "".join(out))


def add_path_alias(path):
    if not path.exists():
        return
    config = json.loads(strip_json_comments(path.read_text(encoding="utf-8")))
    options = config.setdefault("compilerOptions", {})
    # No baseUrl: TypeScript 6+ rejects it, and "paths" resolves from the tsconfig folder.
    options["paths"] = {"@/*": ["./src/*"]}
    path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(
        description="Create a React + TypeScript + Vite project with Tailwind CSS and shadcn/ui."
    )
    parser.add_argument("project_name", help="Folder to create in the current directory")
    parser.add_argument(
        "--components", nargs="+", metavar="NAME", default=None,
        help=f"shadcn/ui components to add (default: the full set of {len(DEFAULT_COMPONENTS)})",
    )
    parser.add_argument(
        "--no-components", action="store_true",
        help="Do not add any shadcn/ui components now; add them later with the shadcn CLI",
    )
    args = parser.parse_args()

    name = args.project_name
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
        fail("the project name may contain only letters, digits, '.', '_' and '-'.")
    project = Path.cwd() / name
    if project.exists():
        fail(f"{project} already exists.")

    major, version_text = node_major()
    print(f"Detected Node.js {version_text}")
    if major < 18:
        fail(f"Node.js 18 or higher is required (found {version_text}).")
    pnpm = pnpm_command()

    print(f"Creating React + Vite project: {name}")
    run([*pnpm, "create", "vite", name, "--template", "react-ts", "--no-interactive"])
    if not (project / "package.json").exists():
        fail("the Vite template was not created.")

    # Tidy the template's index.html
    index_html = project / "index.html"
    html = index_html.read_text(encoding="utf-8")
    html = re.sub(r'[ \t]*<link rel="icon"[^>]*>\r?\n?', "", html)
    html = re.sub(r"<title>.*?</title>", f"<title>{name}</title>", html, flags=re.S)
    write(index_html, html)

    print("Installing base dependencies...")
    run([*pnpm, "install"], cwd=project)
    if major < 20:
        print(f"Pinning Vite to {VITE_VERSION_NODE_18} for Node 18...")
        run([*pnpm, "add", "-D", f"vite@{VITE_VERSION_NODE_18}"], cwd=project)

    print("Installing Tailwind CSS and dependencies...")
    run([*pnpm, "add", "-D", *BASE_DEV_DEPS], cwd=project)
    run([*pnpm, "add", *BASE_DEPS], cwd=project)

    print("Writing configuration...")
    write(project / "postcss.config.js", POSTCSS_CONFIG)
    # .cjs so that require() works in a package with "type": "module"
    write(project / "tailwind.config.cjs", TAILWIND_CONFIG)
    write(project / "src" / "index.css", INDEX_CSS)
    write(project / "vite.config.ts", VITE_CONFIG)
    write(project / "src" / "lib" / "utils.ts", LIB_UTILS)
    add_path_alias(project / "tsconfig.json")
    add_path_alias(project / "tsconfig.app.json")
    write(project / "components.json", json.dumps(COMPONENTS_JSON, indent=2) + "\n")

    components = [] if args.no_components else (args.components or DEFAULT_COMPONENTS)
    if components:
        print(f"Adding {len(components)} shadcn/ui component(s) from the shadcn/ui registry...")
        run([*pnpm, "dlx", SHADCN_CLI, "add", *components, "--yes", "--overwrite"], cwd=project)
        pins = [pkg for name_ in components for pkg in COMPONENT_PINS.get(name_, [])]
        if pins:
            run([*pnpm, "add", *pins], cwd=project)

    print()
    print("Setup complete.")
    print(f"  Project: {project}")
    if components:
        print(f"  Components: {', '.join(components)}")
    pnpm_text = "pnpm" if len(pnpm) == 1 else "npx pnpm@10"
    print(f"  Add a component later:  {pnpm_text} dlx {SHADCN_CLI} add <name>   (run inside the project)")
    print(f"  Start developing:       {pnpm_text} dev   (run inside the project)")
    print("  Import components like: import { Button } from '@/components/ui/button'")


if __name__ == "__main__":
    main()
