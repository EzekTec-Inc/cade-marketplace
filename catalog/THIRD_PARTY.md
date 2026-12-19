# Third-party material in the catalogue

Items below were taken from other projects under licences that allow redistribution and
modification. Each item keeps its source's licence text (`LICENSE` or `LICENSE.txt`) and, for
skills, a `NOTICE` listing what was changed. Sources were fetched on 2026-11-16 at the commits
given. Items not listed here are this catalogue's own or were added before this file existed.

## Skills (`skills/<name>/`)

| Item | Source | Commit | Licence | Changed |
|---|---|---|---|---|
| frontend-design | https://github.com/anthropics/skills/tree/main/skills/frontend-design | e4bb5d960d87126ff3b3a8af1a104b7db67560ba | Apache-2.0 (Anthropic, PBC) | Frontmatter rewritten (one-sentence description, licence, metadata, `allowed-tools` in this app's tool names); one sentence names `analyze_image`; attribution footer. Modified file. |
| theme-factory | https://github.com/anthropics/skills/tree/main/skills/theme-factory | e4bb5d960d87126ff3b3a8af1a104b7db67560ba | Apache-2.0 (Anthropic, PBC) | Frontmatter rewritten; step 1 lists the themes and points to `theme-showcase.pdf` instead of displaying it; duplicated word removed; footer. `themes/` and the PDF unchanged. Modified file. |
| ux-copy | https://github.com/anthropics/knowledge-work-plugins/tree/main/design/skills/ux-copy | e91a134584eb798bac7fb0379358006a2b63b965 | Apache-2.0 (repository LICENSE; Anthropic) | Frontmatter rewritten, `argument-hint` dropped; slash-command usage and `CONNECTORS.md` pointer removed; `~~connector` placeholders rewritten as plain guidance; footer. Modified file. |
| design-critique | https://github.com/anthropics/knowledge-work-plugins/tree/main/design/skills/design-critique | e91a134584eb798bac7fb0379358006a2b63b965 | Apache-2.0 (repository LICENSE; Anthropic) | As ux-copy, and `$ARGUMENTS`/`@$1` replaced by a "Getting the Design" section (`analyze_image`, `read_file`, optional Figma tool). Modified file. |
| build-dashboard | https://github.com/anthropics/knowledge-work-plugins/tree/main/data/skills/build-dashboard | e91a134584eb798bac7fb0379358006a2b63b965 | Apache-2.0 (repository LICENSE; Anthropic) | Frontmatter rewritten; slash-command usage, `CONNECTORS.md` pointer and `/build-dashboard` prefixes removed; "data warehouse is connected" generalised; footer. Modified file. |
| web-accessibility | https://github.com/addyosmani/web-quality-skills/tree/main/skills/accessibility | afa8da942115f2961fdbfa80807ea0b232ff6c00 | MIT (Addy Osmani) | Renamed from `accessibility`; frontmatter rewritten; testing note names `execute_shell_command` and a Chrome DevTools MCP server; link to the unbundled web-quality-audit skill removed; footer. |
| core-web-vitals | https://github.com/addyosmani/web-quality-skills/tree/main/skills/core-web-vitals | afa8da942115f2961fdbfa80807ea0b232ff6c00 | MIT (Addy Osmani) | Frontmatter rewritten; `references/MEASUREMENT.md` and `references/RUM.md` copied unchanged from `skills/performance/references/` and links pointed at them; link to the unbundled performance skill removed; footer. |
| visual-design-foundations | https://github.com/wshobson/agents/tree/main/plugins/ui-design/skills/visual-design-foundations | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | Frontmatter rewritten; "Reference Files" section listing `references/`; footer. |
| design-system-patterns | https://github.com/wshobson/agents/tree/main/plugins/ui-design/skills/design-system-patterns | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | As visual-design-foundations. |
| interaction-design | https://github.com/wshobson/agents/tree/main/plugins/ui-design/skills/interaction-design | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | As visual-design-foundations. |
| responsive-design | https://github.com/wshobson/agents/tree/main/plugins/ui-design/skills/responsive-design | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | As visual-design-foundations. |
| frontend-slides | https://github.com/zarazhangrui/frontend-slides | 9906a34d640d2111f724544cbc50f7f130569ae1 | MIT (Zara Zhang) | Frontmatter rewritten; `bold-template-pack/` left out (drawn from a separate template library whose licence was not verified) and its instructions replaced by presets or a custom design; `scripts/deploy.sh` and `scripts/export-pdf.sh` (bash, Vercel CLI, Playwright) left out and Phase 6 rewritten as browser print-to-PDF and static hosting; file opening uses `open`/`start`/`xdg-open`; `scripts/extract-pptx.py`, `STYLE_PRESETS.md`, `html-template.md`, `animation-patterns.md`, `viewport-base.css` unchanged; footer. |
| web-interface-guidelines | https://github.com/vercel-labs/web-interface-guidelines/blob/main/command.md | 434b7f91364665f2f733b310ec54809bf8f37937 | MIT (Vercel Labs) | Made into a skill: `command.md` with new frontmatter and its `$ARGUMENTS` line replaced by instructions naming this app's file tools; rules and output format unchanged; footer. |
| systematic-debugging | https://github.com/obra/superpowers/tree/main/skills/systematic-debugging | 22f0b463e7a5e579904dd6211a520321035526f7 | MIT (Jesse Vincent) | Frontmatter rewritten; references to two unbundled superpowers skills replaced by the practice each stands for; `find-polluter.sh` (bash) left out and `root-cause-tracing.md` describes the bisection by hand; footer. |
| webapp-testing | https://github.com/anthropics/skills/tree/main/skills/webapp-testing | 3d59511518591fa82e6cfcf0438d68dd5dad3e76 | Apache-2.0 (Anthropic, PBC) | Frontmatter rewritten; Setup section (`python -m pip install playwright`, `python -m playwright install chromium`); commands on one line; `analyze_image` named; `/tmp` and `/mnt/user-data/outputs` paths in SKILL.md and the three examples replaced by pathlib paths, file URL built with `Path.as_uri()`; `scripts/with_server.py` stops each server's whole process tree (taskkill on Windows, killpg elsewhere) and no longer leaves server output in unread pipes; footer. Modified files. |
| mcp-builder | https://github.com/anthropics/skills/tree/main/skills/mcp-builder | 3d59511518591fa82e6cfcf0438d68dd5dad3e76 | Apache-2.0 (Anthropic, PBC) | Frontmatter rewritten; "WebFetch"/"web search" replaced by `web_scrape`/`web_search` (SKILL.md, `reference/python_mcp_server.md`); `reference/evaluation.md`: subagent wording generalised, the evaluation harness marked optional (it calls Anthropic's API on the user's own key) with a way to evaluate without it, `python -m pip`, a PowerShell line beside `export`, multi-line commands joined; `reference/mcp_best_practices.md`, `reference/node_mcp_server.md` and `scripts/` unchanged; footer. Modified files. |
| skill-creator | https://github.com/anthropics/skills/tree/main/skills/skill-creator | 3d59511518591fa82e6cfcf0438d68dd5dad3e76 | Apache-2.0 (Anthropic, PBC; LICENSE.txt in the skill folder) | Frontmatter rewritten; `scripts/run_eval.py`, `run_loop.py`, `improve_description.py`, `generate_report.py` and `utils.py` left out (they drive the `claude` CLI and Anthropic API; `select()` on a pipe is not available on Windows) and description optimisation rewritten as a manual train/test loop; Claude, Claude.ai and Cowork references replaced by the agent or CADE AGNTS, their two sections replaced by "Working without separate agents"; viewer generated with `--static` and opened with `open`/`start`/`xdg-open` instead of `nohup` and `kill`; `cp -r`, `/tmp` and `present_files` steps rewritten; commands use `python -X utf8`; two sentences in `eval-viewer/viewer.html`, one in `references/schemas.md` and one phrase in `agents/grader.md` reworded; remaining scripts, `agents/analyzer.md`, `agents/comparator.md` and `assets/` unchanged; footer. Modified files. |
| canvas-design | https://github.com/anthropics/skills/tree/main/skills/canvas-design | 3d59511518591fa82e6cfcf0438d68dd5dad3e76 | Apache-2.0 (Anthropic, PBC); fonts in `canvas-fonts/` SIL OFL 1.1 (each family's `*-OFL.txt` beside it) | Frontmatter rewritten; "the next Claude" reads "the next pass"; "MAKING THE FILES" section added (Pillow and ReportLab install line, cross-platform example, `analyze_image` review, font licence note); `InstrumentSerif-Regular.ttf` and `InstrumentSerif-Italic.ttf` left out (no licence file for that family in the source); other fonts and all OFL files unchanged, IBM Plex Serif covered by `IBMPlexMono-OFL.txt` (the same IBM Plex project and Reserved Font Name); footer. Modified file. |
| web-artifacts-builder | https://github.com/anthropics/skills/tree/main/skills/web-artifacts-builder | 3d59511518591fa82e6cfcf0438d68dd5dad3e76 | Apache-2.0 (Anthropic, PBC) | Frontmatter rewritten; `scripts/init-artifact.sh` and `scripts/bundle-artifact.sh` (bash) replaced by Python ports `init_artifact.py` and `bundle_artifact.py` (pnpm through npx when not usable instead of a global install; `tailwind.config.cjs`; no `baseUrl`; `react-resizable-panels@^2` with the resizable component; Parcel `packageExports` on; `--components`, `--no-components`, `--project`, `--output`); `scripts/shadcn-components.tar.gz` left out (shadcn/ui source, MIT, no licence file) and the same 42 components fetched from the shadcn/ui registry with `shadcn@2.1.8`; "claude.ai artifacts" described as one self-contained HTML file; footer. Modified files. |
| internal-comms | https://github.com/anthropics/skills/tree/main/skills/internal-comms | 3d59511518591fa82e6cfcf0438d68dd5dad3e76 | Apache-2.0 (Anthropic, PBC) | Frontmatter rewritten ("Claude should use this skill…" dropped); "Where the facts come from" section added (Slack, email, calendar and document sources exist only when a plugin or MCP server is connected; otherwise ask the user; never invent figures, names or links); `examples/` unchanged; footer. Modified file. |

`allowed-tools` in these skills uses this app's tool names (`read_file`, `write_file`,
`edit_file`, `list_files`, `grep_files`, `glob_files`, `execute_shell_command`,
`analyze_image`, `web_search`, `web_scrape`). None of the sources declared `allowed-tools`, so no
names were mapped from another client's; the app shows the field and does not enforce it.

The six skills taken on 2026-11-29 (webapp-testing to internal-comms) come from a local
checkout of the source at the commit given.

Seven skills are original to this catalogue, GPL-3.0-or-later (full text in each skill's
`LICENSE`): word-documents, pdf-documents, presentations, spreadsheets, changelog-writer,
meeting-notes-analysis and research-writing. They were written without reading the
source-available or unlicensed skills that cover the same ground, and their scripts use
python-docx (MIT), pypdf (BSD-3-Clause), pdfplumber (MIT), ReportLab (BSD), python-pptx (MIT),
openpyxl (MIT) and pandas (BSD-3-Clause), installed by the user with pip; none is bundled.

## Agents (`agents/*.cade-agent.json`)

All agents use the catalogue's existing field conventions (provider `gemini`, model
`gemini-4-argon`, status `ACTIVE`, credit limit 1000). Every agent's system prompt is the
source definition's body, unchanged except as noted, followed by a "Working in CADE AGNTS"
section (tools, skills to load with `activate_skill`, the batch's plugins, and a rule against
reporting results that were not obtained) and an attribution line. Descriptions were rewritten
as one sentence; the source frontmatter (`model`, `color`, `tools`) was dropped and tools were
assigned from this app's tool ids.

| Item | Source | Commit | Licence | Changed |
|---|---|---|---|---|
| UI Designer | https://github.com/wshobson/agents/blob/main/plugins/ui-design/agents/ui-designer.md | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | As above. |
| Design System Architect | https://github.com/wshobson/agents/blob/main/plugins/ui-design/agents/design-system-architect.md | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | As above. |
| Accessibility Expert | https://github.com/wshobson/agents/blob/main/plugins/ui-design/agents/accessibility-expert.md | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | As above. |
| Frontend Developer | https://github.com/wshobson/agents/blob/main/plugins/frontend-mobile-development/agents/frontend-developer.md | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | As above. |
| UI Visual Validator | https://github.com/wshobson/agents/blob/main/plugins/accessibility-compliance/agents/ui-visual-validator.md | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | As above. |
| Code Reviewer | https://github.com/wshobson/agents/blob/main/plugins/comprehensive-review/agents/code-reviewer.md | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | As above. |
| Debugger | https://github.com/wshobson/agents/blob/main/plugins/debugging-toolkit/agents/debugger.md | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | As above. |
| Performance Engineer | https://github.com/wshobson/agents/blob/main/plugins/application-performance/agents/performance-engineer.md | 9c61ab243def98f72da12abd41cfcf5bcd91af9d | MIT (Seth Hobson) | As above. |
| UX Microcopy Reviewer | https://github.com/VoltAgent/awesome-claude-code-subagents/blob/main/categories/08-business-product/ux-microcopy-reviewer.md | ed74d115b7fb7026a22a4f816a8e3250f425e3b4 | MIT (VoltAgent; the file says it comes from the MIT plugin Clagoss/claude-code-para-disenadores) | As above; "subagent" in its disclosure line reads "reviewer". |
| UX Researcher | https://github.com/VoltAgent/awesome-claude-code-subagents/blob/main/categories/08-business-product/ux-researcher.md | ed74d115b7fb7026a22a4f816a8e3250f425e3b4 | MIT (VoltAgent) | As above; the context-manager JSON protocol, the progress-tracking JSON, the sample "delivery notification" with made-up figures and the list of other agents removed; a paragraph added on what it can and cannot do and on never inventing participants or metrics. |
| Security Auditor | https://github.com/wshobson/agents/blob/main/plugins/security-scanning/agents/security-auditor.md | c96b5f6552dba32e4492307493ee613581430715 | MIT (Seth Hobson) | As above; the first "Working in CADE AGNTS" bullet names a scan in place of a contrast ratio. |
| Test Automator | https://github.com/wshobson/agents/blob/main/plugins/unit-testing/agents/test-automator.md | c96b5f6552dba32e4492307493ee613581430715 | MIT (Seth Hobson) | As above; the first "Working in CADE AGNTS" bullet names a scan in place of a contrast ratio. |
| Docs Architect | https://github.com/wshobson/agents/blob/main/plugins/code-documentation/agents/docs-architect.md | c96b5f6552dba32e4492307493ee613581430715 | MIT (Seth Hobson) | As above; the first "Working in CADE AGNTS" bullet names a scan in place of a contrast ratio, and its last bullet is the role's own (cite the file read, or mark hypotheses). |
| Data Engineer | https://github.com/wshobson/agents/blob/main/plugins/data-engineering/agents/data-engineer.md | c96b5f6552dba32e4492307493ee613581430715 | MIT (Seth Hobson) | As above; the first "Working in CADE AGNTS" bullet names a scan in place of a contrast ratio. |
| Deployment Engineer | https://github.com/wshobson/agents/blob/main/plugins/cicd-automation/agents/deployment-engineer.md | c96b5f6552dba32e4492307493ee613581430715 | MIT (Seth Hobson) | As above; the first "Working in CADE AGNTS" bullet names a scan in place of a contrast ratio. |
| Database Optimizer | https://github.com/wshobson/agents/blob/main/plugins/database-cloud-optimization/agents/database-optimizer.md | c96b5f6552dba32e4492307493ee613581430715 | MIT (Seth Hobson) | As above; the first "Working in CADE AGNTS" bullet names a scan in place of a contrast ratio. |
| API Documenter | https://github.com/wshobson/agents/blob/main/plugins/api-testing-observability/agents/api-documenter.md | c96b5f6552dba32e4492307493ee613581430715 | MIT (Seth Hobson) | As above; the first "Working in CADE AGNTS" bullet names a scan in place of a contrast ratio, and its last bullet is the role's own (cite the file read, or mark hypotheses). |
| Incident Responder | https://github.com/wshobson/agents/blob/main/plugins/incident-response/agents/incident-responder.md | c96b5f6552dba32e4492307493ee613581430715 | MIT (Seth Hobson) | As above; the first "Working in CADE AGNTS" bullet names a scan in place of a contrast ratio, and its last bullet is the role's own (cite the file read, or mark hypotheses). |

Six agents added on 2026-11-29 are original to this catalogue: Call Summariser, Follow-up
Drafter, Call Quality Reviewer, Knowledge Base Answerer, Meeting Notes Agent and Document
Builder. The four contact-centre agents work on a transcript, summary or documents given to
them in the chat or as files; the app has no chat tool that reads its call log.

Ten agents added on 2026-12-19 are original to this catalogue too: Inbox Triage, Support
First Responder, Research Analyst, Competitor Watch, Pull Request Describer, Release Notes
Writer, Dependency Watch, Wiki Maintainer, Data Analyst and Report Writer.

The MIT licence texts for these agents: wshobson/agents, Copyright (c) 2024 Seth Hobson;
VoltAgent/awesome-claude-code-subagents, Copyright (c) 2025 VoltAgent. Both are the standard
MIT licence ("Permission is hereby granted, free of charge, … The above copyright notice and
this permission notice shall be included in all copies or substantial portions of the
Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND …"); the full texts
are at the sources' `LICENSE` files and in `licenses/` below.

## Plugins (`plugins/*.agnt`)

| Item | Source | Version | Licence | Changed |
|---|---|---|---|---|
| svg-optimizer: `node_modules/svgo/dist/svgo.browser.js` | https://www.npmjs.com/package/svgo (tarball https://registry.npmjs.org/svgo/-/svgo-3.3.2.tgz) | svgo 3.3.2, sha512-OoohrmuUlBs8B8o6MB2Aevn+pRIH9zDALSR+6hhqVfa6fRwG/Qw9VUMSMW9VNg2CFc/MTIfabtdOVl9ODIJjpw== | MIT (Kir Belevich); bundled dependencies MIT, ISC, BSD-2-Clause, BSD-3-Clause, CC0-1.0 | Unchanged file. `package.json` trimmed to name, version, licence and the `./browser` export; `LICENSE`, `README.md` and `THIRD_PARTY_LICENSES.txt` (the bundled dependencies' licence texts) included. svgo 4.x was not used because its parser dependency `sax` 1.6.1 is BlueOak-1.0.0. |
| data-format-converter: `node_modules/js-yaml/dist/js-yaml.mjs` | https://www.npmjs.com/package/js-yaml (tarball https://registry.npmjs.org/js-yaml/-/js-yaml-5.6.1.tgz) | js-yaml 5.6.1, sha512-4JvNA7WykflevZVCbqF7eXF6rlAf6MJnjaHtglP4ZL5IILblKtqDvlrQPoGZ9UayRXn+C8SRMCMj7YV7YJlPrw== | MIT (Vitaly Puzrin) | Unchanged file. `package.json` trimmed to name, version, licence and the export; `LICENSE` included. |
| markdown-to-html: `node_modules/marked/lib/marked.esm.js` | https://www.npmjs.com/package/marked (tarball https://registry.npmjs.org/marked/-/marked-18.4.2.tgz) | marked 18.4.2, sha512-EHujIgGWudiac7qfNcbxZNaxyQej0dGsZhcxGzbnO4HeqaAntrvOnVE5RGrDRMMLjnmooblSINei/xD05Ma0wQ== | MIT (MarkedJS, Christopher Jeffrey); the Markdown name and syntax BSD-3-Clause (John Gruber) | Unchanged file. `package.json` trimmed as above; `LICENSE` (both texts) included. |
| qr-code-generator: `node_modules/qrcode-generator/dist/qrcode.mjs` | https://www.npmjs.com/package/qrcode-generator (tarball https://registry.npmjs.org/qrcode-generator/-/qrcode-generator-2.0.4.tgz) | qrcode-generator 2.0.4, sha512-mZSiP6RnbHl4xL2Ap5HfkjLnmxfKcPWpWe/c+5XxCuetEenqmNFf1FH/ftXPCtFG5/TDobjsjz6sSNL0Sr8Z9g== | MIT (Kazuhiko Arase) | Unchanged file. `package.json` trimmed as above. The package ships no licence file: `LICENSE` here is the standard MIT text with the copyright line from the file's own header. "QR Code" is a registered trademark of DENSO WAVE INCORPORATED. |

The other five plugins (color-contrast-checker, color-palette-generator,
type-scale-calculator, design-token-converter, iconify-icon-search) and svg-optimizer's own
code are original to this catalogue, GPL-3.0-or-later (full text in each package's
`LICENSE`). They implement published formulas and formats: WCAG 2.2 relative luminance and
contrast ratio (W3C), Björn Ottosson's OKLab matrices, the modular-scale/fluid-clamp method
known from Utopia, and the Design Tokens Community Group format. iconify-icon-search calls the
public Iconify API (https://api.iconify.design, no key) and reports each icon set's own licence
as the API returns it; icons themselves are not bundled.

folder-watcher is original to this catalogue too, GPL-3.0-or-later (`LICENSE` in the package).
It uses only Node's own `fs.watch` and has no dependencies.

Fourteen plugins added on 2026-12-19 are original to this catalogue, GPL-3.0-or-later
(`LICENSE` in each package): calculator, date-time-tools, data-format-converter, text-diff,
qr-code-generator, hash-and-encode, markdown-to-html, rss-reader, wikipedia-lookup,
weather-forecast, currency-rates, github, obsidian-vault and calendar-events. Three of them
bundle one library file each, listed in the table above; the rest use only Node's own modules.
Four call public services with no key and bundle none of their content: Wikipedia's REST and
Action APIs (article text is CC BY-SA 4.0; the tools return each article's address for credit),
Open-Meteo (free service for non-commercial use, https://open-meteo.com/en/terms), Frankfurter
(https://frankfurter.dev, reference rates) and GitHub's REST API (a token is optional).
calendar-events reads iCalendar files (RFC 5545) with its own reader; text-diff uses Myers'
difference algorithm; obsidian-vault reads and writes plain Markdown files and uses no Obsidian
code.

Every plugin in this catalogue is either original to it or listed in the table above.

research-pack, support-desk-pack and release-pack (2026-12-19) are packs of this catalogue's
own agents and workflows, GPL-3.0-or-later (`LICENSE` in each package). They carry no tool
code.

contact-centre-pack is a pack made with the app's Pack Studio from this catalogue's own
items (four contact-centre agents and two of the Twilio starter workflows), GPL-3.0-or-later
(`LICENSE` in the package). It carries no tool code.

## Widgets (`widgets/*.cade-widget.json`) and workflows (`workflows/*.cade-workflow.json`)

The eight widgets (spend-today, run-queue, recent-runs, goal-progress, agent-roster,
active-workflows, clock-and-next-schedule, notes-scratchpad) are original to this catalogue,
GPL-3.0-or-later. Each is one HTML page with no outside scripts, fonts or requests; it reads
the app's own local API through the widget SDK.

Five widgets added on 2026-12-19 (failed-runs, waiting-for-your-answer, upcoming-schedules,
run-a-workflow, ask-an-agent) are original to this catalogue too, GPL-3.0-or-later, and are
built the same way.

Six workflows added on 2026-12-19 are original to this catalogue, GPL-3.0-or-later, and use
only the app's built-in nodes: Daily news digest by email, Website-change monitor, Email
summary and draft reply, Form intake to database, S3 CSV clean-up and Workflow error alert.

The five Twilio workflows are the starter workflows CADE AGNTS itself ships
(`assets/templates/twilio/` in the app's repository), GPL-3.0-or-later.

## Licence texts

`licenses/` holds the full licence texts referred to above for the agents (which, being single
JSON files, cannot carry a licence file of their own).
