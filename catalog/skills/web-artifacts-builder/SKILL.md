---
name: web-artifacts-builder
description: Builds an elaborate, multi-component web app with React, TypeScript, Tailwind CSS and shadcn/ui and bundles it into one self-contained HTML file; for work that needs state, routing or shadcn/ui components rather than a simple single-file page.
license: Apache-2.0. Complete terms in LICENSE.txt; modified for CADE AGNTS, changes listed in NOTICE.
allowed-tools: read_file write_file edit_file list_files execute_shell_command analyze_image
metadata:
  version: "1.0.0"
  author: Anthropic, PBC (adapted for CADE AGNTS)
  category: development
  icon: cubes
  source: https://github.com/anthropics/skills/tree/3d59511518591fa82e6cfcf0438d68dd5dad3e76/skills/web-artifacts-builder
---

# Web Artifacts Builder

A web artifact here is one self-contained HTML file: the whole app, with its JavaScript and CSS inlined, that opens in any browser. To build one, follow these steps:
1. Initialize the frontend project using `scripts/init_artifact.py`
2. Develop the artifact by editing the generated code
3. Bundle all code into a single HTML file using `scripts/bundle_artifact.py`
4. Give the file to the user
5. (Optional) Test the artifact

**Stack**: React + TypeScript + Vite + Parcel (bundling) + Tailwind CSS + shadcn/ui

**Requirements**: Python 3, Node.js 18+ and network access (packages come from the npm registry, components from the shadcn/ui registry). The scripts use `pnpm` when it is installed and otherwise run it through `npx`; nothing is installed globally. Both scripts are Python and work the same on Windows, macOS and Linux. Run them with `execute_shell_command`.

If Node.js is missing, the network is unavailable, or a script exits with an error, report the error text to the user and stop. Do not hand over a file the bundler did not produce, and do not say the artifact works unless it was built.

## Design & Style Guidelines

VERY IMPORTANT: To avoid what is often referred to as "AI slop", avoid using excessive centered layouts, purple gradients, uniform rounded corners, and Inter font.

## Quick Start

### Step 1: Initialize Project

Run the initialization script in the folder where the project should be created:
```
python <path-to-this-skill>/scripts/init_artifact.py <project-name>
```

Later commands run inside the new `<project-name>` folder.

This creates a fully configured project with:
- ✅ React + TypeScript (via Vite)
- ✅ Tailwind CSS 3.4.1 with shadcn/ui theming system
- ✅ Path aliases (`@/`) configured
- ✅ shadcn/ui components added from the shadcn/ui registry with its CLI (pinned to `shadcn@2.1.8`), together with the Radix UI packages each one needs
- ✅ Node 18+ compatibility (pins the Vite version on Node 18)

By default all 42 components are added: accordion, alert, aspect-ratio, avatar, badge, breadcrumb, button, calendar, card, carousel, checkbox, collapsible, command, context-menu, dialog, drawer, dropdown-menu, form, hover-card, input, label, menubar, navigation-menu, popover, progress, radio-group, resizable, scroll-area, select, separator, sheet, skeleton, slider, sonner, switch, table, tabs, textarea, toast, toggle, toggle-group, tooltip. That takes a few minutes. To be quicker, name only what the artifact needs, or add none now:

```
python <path-to-this-skill>/scripts/init_artifact.py <project-name> --components button card dialog
python <path-to-this-skill>/scripts/init_artifact.py <project-name> --no-components
```

Add a component later, from inside the project (use `npx pnpm@10` in place of `pnpm` when pnpm is not installed):
```
pnpm dlx shadcn@2.1.8 add <name>
```

The components are shadcn/ui's code (MIT licence), downloaded into the user's project; they are not part of this skill.

### Step 2: Develop Your Artifact

To build the artifact, edit the generated files with `edit_file` and `write_file`. The entry points are `src/App.tsx` and `src/main.tsx`; components are imported like `import { Button } from '@/components/ui/button'`.

### Step 3: Bundle to Single HTML File

To bundle the React app into a single HTML artifact, run from the project root:
```
python <path-to-this-skill>/scripts/bundle_artifact.py
```

This creates `bundle.html` - a self-contained file with all JavaScript, CSS, and dependencies inlined.

**Requirements**: Your project must have an `index.html` in the root directory.

**What the script does**:
- Installs bundling dependencies (parcel, @parcel/config-default, parcel-resolver-tspaths, html-inline)
- Creates `.parcelrc` config with path alias support
- Builds with Parcel (no source maps)
- Inlines all assets into single HTML using html-inline

### Step 4: Share Artifact with User

Finally, tell the user the full path of `bundle.html` so they can open it in a browser, or open it for them with the platform's command (`open <file>` on macOS, `start "" "<file>"` on Windows, `xdg-open <file>` on Linux).

### Step 5: Testing/Visualizing the Artifact (Optional)

Note: This is a completely optional step. Only perform if necessary or requested.

To test/visualize the artifact, use available tools (a browser-automation skill or script such as Playwright, then `analyze_image` on a screenshot). In general, avoid testing the artifact upfront as it adds latency between the request and when the finished artifact can be seen. Test later, after presenting the artifact, if requested or if issues arise. If the artifact was not tested, say so.

## Reference

- **shadcn/ui components**: https://ui.shadcn.com/docs/components

---

_Adapted for CADE AGNTS from https://github.com/anthropics/skills/tree/3d59511518591fa82e6cfcf0438d68dd5dad3e76/skills/web-artifacts-builder (Apache-2). The changes are listed in NOTICE._
