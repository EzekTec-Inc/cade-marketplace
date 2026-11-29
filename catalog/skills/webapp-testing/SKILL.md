---
name: webapp-testing
description: Tests and inspects a local web application with Python Playwright scripts, covering page interaction, UI checks, screenshots and browser console logs, with a helper that starts and stops the app's servers.
license: Apache-2.0. Complete terms in LICENSE.txt; modified for CADE AGNTS, changes listed in NOTICE.
allowed-tools: read_file write_file edit_file list_files execute_shell_command analyze_image
metadata:
  version: "1.0.0"
  author: Anthropic, PBC (adapted for CADE AGNTS)
  category: development
  icon: globe
  source: https://github.com/anthropics/skills/tree/3d59511518591fa82e6cfcf0438d68dd5dad3e76/skills/webapp-testing
---

# Web Application Testing

To test local web applications, write native Python Playwright scripts and run them with `execute_shell_command`.

## Setup

Playwright and its browser are installed once per machine (Windows, macOS and Linux):

```
python -m pip install playwright
python -m playwright install chromium
```

If either command fails (no network, no permission, unsupported system), tell the user what failed and stop. Do not report a page as tested, or describe a screenshot, that no script produced.

**Helper Scripts Available**:
- `scripts/with_server.py` - Manages server lifecycle (supports multiple servers)

**Always run scripts with `--help` first** to see usage. DO NOT read the source until you try running the script first and find that a customized solution is absolutely necessary. These scripts can be very large and thus pollute your context window. They exist to be called directly as black-box scripts rather than ingested into your context window.

## Decision Tree: Choosing Your Approach

```
User task → Is it static HTML?
    ├─ Yes → Read HTML file directly to identify selectors
    │         ├─ Success → Write Playwright script using selectors
    │         └─ Fails/Incomplete → Treat as dynamic (below)
    │
    └─ No (dynamic webapp) → Is the server already running?
        ├─ No → Run: python scripts/with_server.py --help
        │        Then use the helper + write simplified Playwright script
        │
        └─ Yes → Reconnaissance-then-action:
            1. Navigate and wait for networkidle
            2. Take screenshot or inspect DOM
            3. Identify selectors from rendered state
            4. Execute actions with discovered selectors
```

## Example: Using with_server.py

To start a server, run `--help` first, then use the helper. Each command is one line, so it runs the same in every shell:

**Single server:**
```
python scripts/with_server.py --server "npm run dev" --port 5173 -- python your_automation.py
```

**Multiple servers (e.g., backend + frontend):**
```
python scripts/with_server.py --server "cd backend && python server.py" --port 3000 --server "cd frontend && npm run dev" --port 5173 -- python your_automation.py
```

The helper waits for each port, runs the command after `--`, then stops the servers together with any processes they started, and exits with that command's exit code.

To create an automation script, include only Playwright logic (servers are managed automatically):
```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True) # Always launch chromium in headless mode
    page = browser.new_page()
    page.goto('http://localhost:5173') # Server already running and ready
    page.wait_for_load_state('networkidle') # CRITICAL: Wait for JS to execute
    # ... your automation logic
    browser.close()
```

## Reconnaissance-Then-Action Pattern

1. **Inspect rendered DOM**:
   ```python
   page.screenshot(path='inspect.png', full_page=True)  # a path in the working folder works on every system
   content = page.content()
   page.locator('button').all()
   ```
   Look at the screenshot with `analyze_image`.

2. **Identify selectors** from inspection results

3. **Execute actions** using discovered selectors

## Common Pitfall

❌ **Don't** inspect the DOM before waiting for `networkidle` on dynamic apps
✅ **Do** wait for `page.wait_for_load_state('networkidle')` before inspection

## Best Practices

- **Use bundled scripts as black boxes** - To accomplish a task, consider whether one of the scripts available in `scripts/` can help. These scripts handle common, complex workflows reliably without cluttering the context window. Use `--help` to see usage, then invoke directly. 
- Use `sync_playwright()` for synchronous scripts
- Always close the browser when done
- Use descriptive selectors: `text=`, `role=`, CSS selectors, or IDs
- Add appropriate waits: `page.wait_for_selector()` or `page.wait_for_timeout()`
- Build file paths with `pathlib` and turn a local file into a URL with `Path(...).resolve().as_uri()`; a hand-built `file://` string breaks on Windows
- Report what the scripts actually printed and saved. When a step fails or cannot be run, say so and give the error

## Reference Files

- **examples/** - Examples showing common patterns:
  - `element_discovery.py` - Discovering buttons, links, and inputs on a page
  - `static_html_automation.py` - Using file:// URLs for local HTML
  - `console_logging.py` - Capturing console logs during automation

---

_Adapted for CADE AGNTS from https://github.com/anthropics/skills/tree/3d59511518591fa82e6cfcf0438d68dd5dad3e76/skills/webapp-testing (Apache-2). The changes are listed in NOTICE._
