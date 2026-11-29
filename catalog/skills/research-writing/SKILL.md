---
name: research-writing
description: Researches a topic on the web and writes an article, report or briefing in which every factual claim is traceable to a source that was actually fetched and saved, with numbered citations and no invented references.
license: GPL-3.0-or-later
allowed-tools: web_search web_scrape read_file write_file edit_file list_files execute_shell_command
metadata:
  version: "1.0.0"
  author: CADE AGNTS
  category: general
  icon: flask
---

# Research Writing

Write about a topic from sources, so that a reader can check every claim. The method is simple and strict: **fetch, save, quote, then write**. A source counts only after its text has been fetched in this session and saved to a file. A claim counts only when it points to words in one of those files.

## What must never happen

- **No reference you did not open.** A title, author, URL, DOI, page number or date goes in the reference list only if it was read from the fetched page. Not from memory, and not from a search-result snippet.
- **No citation that does not support the sentence.** A number after a sentence means "the saved text of that source says this".
- **No quotation from memory.** Words inside quotation marks are copied from the saved text.
- **No silent gap-filling.** If the sources do not answer something, the text says so.

What you already know about the topic is for deciding what to search for and for judging sources. It is not a source. If you believe something that no fetched source confirms, leave it out, or mark it plainly as unverified background and tell the user.

## The working folder

Keep the research in one folder so it can be checked later:

```
research/
  sources.json        the source log
  sources/01.txt      the fetched text of source 1
  sources/02.txt
  draft.md
```

`sources.json` is a list with one entry per source:

```json
[
  {
    "id": 1,
    "url": "https://example.org/report-2024",
    "title": "Annual report 2024",
    "author": "Example Organisation",
    "published": "2024-11-02",
    "accessed": "2025-03-14",
    "saved_text": "sources/01.txt",
    "quotes": [
      "Exact words copied from sources/01.txt that support a claim in the draft."
    ]
  }
]
```

Leave `author` or `published` out when the page does not state them. Do not estimate them.

## Step 1: Pin down the task

Before searching, settle: the question the piece answers, the reader, the length and form (article, briefing, literature overview, comparison), how recent the sources must be, and any sources the user requires or rules out. Break the topic into three to seven concrete questions; they become your search plan and usually your outline. Ask the user only for what you cannot reasonably decide.

## Step 2: Search

Use `web_search` for each question, with more than one wording. Search results are leads, not sources: never cite a snippet.

Prefer, in this order:

1. Primary material: the study, dataset, law, standard, filing, or the organisation's own statement.
2. Reputable secondary reporting that names its primary sources. Then go and fetch those too.
3. Everything else, only when nothing better exists, and say so in the text.

Be wary of pages with no author or date, content farms, and pages that repeat a figure without saying where it comes from. For anything disputed or surprising, look for a second independent source; two pages copying the same press release are one source.

## Step 3: Fetch and save

For every page you intend to use:

1. Fetch it with `web_scrape`.
2. Save the text it returns, unchanged, with `write_file` to `sources/NN.txt`.
3. Add the entry to `sources.json`: URL as fetched, the title, author and date **as shown on the page**, today's date as `accessed`.
4. Copy into `quotes` the exact passages you expect to rely on.

If a fetch fails, returns a login or paywall page, or returns only a fragment, the page is not a source. Note it in a list of "could not access" for the final report and look for the material elsewhere. Do not cite it on the strength of its title. PDFs and other files count once their text has been extracted and saved the same way.

Read each saved text before using it. Check that it says what the search result suggested, note its date, and note who is speaking: a company describing its own product is evidence of what the company claims, not of what is true.

## Step 4: Build the evidence before the prose

Make a claims table first, in a scratch file or in your notes:

| Claim, in your words | Source | Supporting quote from the saved text |
|---|---|---|
| ... | [2] | "..." |

A claim with an empty quote cell is not ready to be written. Either find the passage, weaken the claim to what the source does say, or drop it. Where sources disagree, keep both rows; the disagreement is something to report, not to settle by picking one.

Watch for the usual ways a citation goes wrong:

- **Stretching:** the source says "in a survey of 200 firms", the draft says "most companies".
- **Laundering:** citing a news article for a study's result without opening the study.
- **Date drift:** presenting a 2019 figure as the current state.
- **Combining:** joining a number from one source and a cause from another into a single sentence that neither source supports.

## Step 5: Write

- Lead with the answer to the question, then the support.
- Put the citation right after the claim it supports, as `[1]`, or `[1][3]` for two sources. One citation at the end of a long paragraph does not show which sentence came from where.
- Paraphrase by default. Quote when the exact wording matters, briefly, in quotation marks, with its citation.
- Say how strong the evidence is in plain words: "one small study found", "the regulator's 2024 figures show", "the company states".
- Separate what the sources say from your own analysis. Analysis is welcome when it is marked as such ("Taken together, this suggests...") and rests on cited facts.
- Common knowledge that no reader would question needs no citation. Any figure, date, quotation, or claim someone could reasonably dispute does.
- End with a `## Sources` section: one numbered line per cited source with author (if stated), title, publication date (if stated), URL and access date. Generate it rather than typing it, so it cannot drift from the log:

```
python <path-to-this-skill>/scripts/check_citations.py research/draft.md research/sources.json --references
```

If the user asks for a named citation style (APA, Chicago, IEEE), format the same fields in that style. Fields the page did not give stay absent ("n.d." for no date in APA); they are not guessed.

## Step 6: Check

Run the checker (Python standard library only, nothing to install):

```
python <path-to-this-skill>/scripts/check_citations.py research/draft.md research/sources.json
```

It reports as errors: a citation number with no source entry; a source without URL, access date or saved text; a logged quote that is not in its saved text; a quotation in the draft that is not in the saved text of the source cited after it. It warns about sources never cited, paragraphs that contain figures or years but no citation, and a missing or incomplete reference list. Fix every error. Look at every warning and either fix it or be able to say why it is fine.

The checker proves that citations lead somewhere real. It cannot judge whether a paraphrase is fair. So also do this by hand: for each cited sentence, open the saved text at the supporting passage and ask whether the source's author would agree with your sentence. For a long piece, check at least every figure, every quotation, and every claim the argument depends on.

If Python is not available, do both checks by hand and say that the automatic check was not run.

## Step 7: Hand over

Give the user the piece, and with it a short research note:

- how many sources were fetched and cited, and where the working folder is;
- pages you could not access, and what you did instead;
- questions the sources did not answer, and claims left out for lack of support;
- points where sources disagree;
- anything in the text that is not from a fetched source (background marked as unverified, your own analysis);
- the date of the research, since web pages change.

## When the tools are not available

If `web_search` or `web_scrape` is missing or failing, you cannot do sourced research. Tell the user. You may then, if they want it, work only from documents they provide (treat each as a source: save its text, log it, cite it), or write an explicitly unsourced draft that carries no citations and no reference list and says at the top that it is unverified. Never produce a reference list for a piece written without fetching the references.
