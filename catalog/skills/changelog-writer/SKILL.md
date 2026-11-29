---
name: changelog-writer
description: Writes a user-facing changelog or release notes from a project's git history by collecting the commits in a range, sorting them by what users will notice, and rewriting them in plain language without inventing changes.
license: GPL-3.0-or-later
allowed-tools: read_file write_file edit_file list_files grep_files execute_shell_command
metadata:
  version: "1.0.0"
  author: CADE AGNTS
  category: development
  icon: clock
---

# Changelog Writer

Turn a range of git history into a changelog that the people who use the software can read. The commits are the evidence; the changelog is a rewrite of that evidence for a different reader. Nothing goes into it that the history does not support.

## Requirements

- `git` on PATH and a local clone of the repository.
- Python 3 for the bundled script. It uses the standard library only, so there is nothing to install with pip.
- Everything here only reads the repository. Do not commit, tag or push unless the user asks.

If `git` is missing or the folder is not a repository, say so and stop. Do not write a changelog from memory of what the project "probably" changed.

## Step 1: Fix the range

Ask, or work out from the request, which two points the changelog covers. Run commands with `execute_shell_command`:

```
python <path-to-this-skill>/scripts/git_changes.py --repo <repo> --list-tags
```

| The user wants | Range |
|---|---|
| "what's new since the last release" | default: latest tag to `HEAD` |
| notes for a release that is already tagged | `--from v1.4.0 --to v1.5.0` (with `--to v1.5.0` alone, the script takes the tag before it) |
| "this month" or a sprint | `--since 2025-03-01` |
| one component of a monorepo | add `--path packages/app` |

State the range you used at the top of your reply. If the repository has no tags and no range was given, say that the whole history was taken and ask whether that is what they meant.

## Step 2: Collect the commits

```
python <path-to-this-skill>/scripts/git_changes.py --repo <repo> --files
python <path-to-this-skill>/scripts/git_changes.py --repo <repo> --from v1.4.0 --to v1.5.0 --files --json --out changes.json
```

The script prints every non-merge commit in the range with its hash, date, author, subject, body, changed files and issue or pull-request numbers, and puts each into a provisional group. Commits written as `type(scope): text` (Conventional Commits) are grouped by type; the rest land in **Unsorted** and need you to read them.

Check the commit count against the range. A count of zero means the range is empty or the wrong way round; report that instead of producing an empty changelog.

## Step 3: Understand what changed

A commit subject tells you what the developer did, not what the user gets. For every commit that might matter to users and whose subject and body leave you unsure, look at the change itself:

```
git -C <repo> show --stat <hash>
git -C <repo> show <hash> -- <one file>
```

Read what you need, not every diff. Good places to look: user-visible strings, command-line options, configuration keys, public function signatures, migration files, documentation changed in the same commit.

If a commit still cannot be understood, do not guess what it does. List it under "Needs a human look" in your reply with its hash and subject.

## Step 4: Decide what goes in

Sort by what a user will notice, using the Keep a Changelog headings:

| Heading | What belongs |
|---|---|
| **Added** | new features, options, commands, supported platforms |
| **Changed** | behaviour that is different now, including speed-ups a user would feel |
| **Deprecated** | still works, will be removed |
| **Removed** | gone |
| **Fixed** | bugs that users could hit |
| **Security** | vulnerabilities fixed; say what to do (update, rotate keys) |

Rules:

- **Breaking changes come first**, in their own section, each with what the user has to do: "Rename `timeout` to `request_timeout` in your config."
- **Leave out** what users cannot observe: refactoring, tests, CI, formatting, dependency bumps with no effect, internal renames. If the audience is contributors, keep a short "Internal" list instead.
- **Merge** commits that are one change from the user's side: a feature, its follow-up fix in the same range, and its typo fix are one line. A bug introduced and fixed inside the range is not mentioned at all.
- **A revert** cancels the commit it reverts when both are in the range; mention neither.
- The script's groups are a first pass. A `fix:` to a test helper is internal; a `refactor:` that changes behaviour belongs under Changed. Trust what the diff shows over the label.

## Step 5: Write it

Write for someone who uses the software and has never seen the code.

- One line per change, starting with what the user can now do or what is different: "Export a report as CSV from the Reports page" rather than "Add CsvExporter class".
- Plain present or past tense, no ticket jargon, no internal names unless users type them. Put commands, options and file names in backticks.
- Keep numbers and claims to what the history shows. "Faster startup" is fine if a commit says so; "40% faster" needs a measurement in the commit or the pull request.
- Link the issue or pull request when the commit names one and the script printed a web URL for the repository: `([#128](https://example.com/org/repo/pull/128))`. Whether `#128` is an issue or a pull request cannot be told from the log; on hosts that redirect between the two either path works, otherwise leave it as plain `#128`.
- Credit authors only if the user asks.
- Match the language and tone of the project's existing changelog if there is one; read its last two entries first.

Format (Keep a Changelog, newest release first):

```markdown
## [1.5.0] - 2025-03-14

### Breaking changes
- The `timeout` setting is now `request_timeout`. Rename it in `config.toml`; the old name is ignored.

### Added
- Export any report as CSV from the Reports page. ([#128](https://example.com/org/repo/pull/128))

### Changed
- Search results load as you scroll instead of page by page.

### Fixed
- Dates no longer shift by one day for users west of UTC. ([#131](https://example.com/org/repo/issues/131))
```

Use the version and date the user gives. If the changes are not released yet, head the section `## [Unreleased]`. Do not choose a version number on the user's behalf; if they ask which number fits, explain the semantic-versioning rule (breaking change: major; new feature: minor; fixes only: patch) and what in this range triggers it.

## Step 6: Put it where it belongs

- If the project has a `CHANGELOG.md`, insert the new section above the previous release with `edit_file`, and leave older entries untouched. Follow the file's existing heading style even where it differs from the format above.
- If it has none, ask before creating one, or return the text in the reply.
- For release notes meant for a web page or an announcement, the same content can open with two or three sentences on the most important changes.

## Report honestly

End with:

- the range and the number of commits read;
- how many commits were left out as internal, so the user can ask for them;
- commits you could not classify, listed under "Needs a human look";
- anything you could not do: tags missing, a diff too large to read fully, links not added because the repository's web address is unknown.

Every line of the changelog must trace back to at least one commit in the range. If asked where a line came from, you should be able to give the hash.
