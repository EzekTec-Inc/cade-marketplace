---
name: internal-comms
description: Writes internal company communications (3P updates, company newsletters, FAQ answers, status reports, leadership and project updates, incident reports) in set formats, from facts the user or connected tools supply.
license: Apache-2.0. Complete terms in LICENSE.txt; modified for CADE AGNTS, changes listed in NOTICE.
allowed-tools: read_file write_file list_files
metadata:
  version: "1.0.0"
  author: Anthropic, PBC (adapted for CADE AGNTS)
  category: communication
  icon: envelope
  source: https://github.com/anthropics/skills/tree/3d59511518591fa82e6cfcf0438d68dd5dad3e76/skills/internal-comms
---

## When to use this skill
To write internal communications, use this skill for:
- 3P updates (Progress, Plans, Problems)
- Company newsletters
- FAQ responses
- Status reports
- Leadership updates
- Project updates
- Incident reports

## How to use this skill

To write any internal communication:

1. **Identify the communication type** from the request
2. **Load the appropriate guideline file** from the `examples/` directory:
    - `examples/3p-updates.md` - For Progress/Plans/Problems team updates
    - `examples/company-newsletter.md` - For company-wide newsletters
    - `examples/faq-answers.md` - For answering frequently asked questions
    - `examples/general-comms.md` - For anything else that doesn't explicitly match one of the above
3. **Follow the specific instructions** in that file for formatting, tone, and content gathering

If the communication type doesn't match any existing guideline, ask for clarification or more context about the desired format.

## Where the facts come from

The guideline files name sources such as Slack, email, calendar and shared documents. In CADE AGNTS these are available only when the user has installed and connected a plugin or MCP server for them. Check which tools you actually have before relying on one:

- If a connected tool covers the source, use it for the period being written about.
- If none does, ask the user for the material (pasted notes, exported threads, files to open with `read_file`) and work from that.

Every figure, name, date, link and quotation in the communication must come from one of those sources. Do not fill a gap with a plausible-sounding metric, announcement or link. When something a format calls for is missing, leave a clearly marked placeholder or ask, and tell the user which parts could not be sourced.

## Keywords
3P updates, company newsletter, company comms, weekly update, faqs, common questions, updates, internal comms

---

_Adapted for CADE AGNTS from https://github.com/anthropics/skills/tree/3d59511518591fa82e6cfcf0438d68dd5dad3e76/skills/internal-comms (Apache-2). The changes are listed in NOTICE._
