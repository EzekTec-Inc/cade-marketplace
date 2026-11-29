---
name: meeting-notes-analysis
description: Extracts decisions, action items with owners and due dates, open questions and risks from a meeting transcript or rough notes, citing the line each one comes from and never inventing attendees, owners, dates or commitments.
license: GPL-3.0-or-later
allowed-tools: read_file write_file list_files execute_shell_command
metadata:
  version: "1.0.0"
  author: CADE AGNTS
  category: productivity
  icon: users
---

# Meeting Notes Analysis

Turn a transcript or rough notes into a record people can act on: what was decided, who will do what by when, and what is still open. The transcript is the only source. A record that adds a decision nobody made or an owner nobody named is worse than no record, because people will act on it.

## The rule everything else follows

**Write down only what the transcript supports, and show where.** Every decision, action item and open question carries a pointer to the transcript: a line number, a time stamp, or a short quotation. If you cannot point to it, it does not go in the record. When something is unclear, the record says "unclear" and why.

This applies above all to:

- **Attendees.** The people who speak, plus people the transcript explicitly says are present. Someone who is mentioned ("I'll check with Priya") is not an attendee.
- **Owners.** A person owns an action only if they took it ("I'll do it") or it was given to them and they did not decline. Otherwise the owner is "Unassigned".
- **Due dates.** Only dates that were said. "Soon", "next sprint" and "ASAP" are recorded in those words, not turned into a date.
- **Decisions.** Only what the group settled. A proposal that nobody answered is a proposal.
- **Names.** Spelled as in the transcript. Do not complete a first name with a surname from elsewhere, and do not merge two labels ("Sam" and "Samira") unless the transcript shows they are one person.

## Step 1: Get the transcript and look at it

Read the file with `read_file`, or take the pasted text. If Python is available, the bundled script (standard library only, nothing to install) lists the speaker labels and writes a numbered copy to cite from. It reads plain text, Markdown, WebVTT (`.vtt`) and SubRip (`.srt`):

```
python <path-to-this-skill>/scripts/transcript_speakers.py meeting.txt --numbered meeting.numbered.txt
python <path-to-this-skill>/scripts/transcript_speakers.py meeting.vtt --json
```

It prints each label with its number of turns and words and its first and last time stamp, and marks labels that occur once, which may be a person who spoke once or a heading such as "Agenda:". Check those against the text. The script reports labels; it does not know who sat silent in the room.

Without Python, read the transcript directly and cite time stamps or short quotations instead of line numbers.

Before analysing, note what you are working with:

- Is it a full transcript, or someone's notes? Notes are already a selection; say so in the record.
- Are speakers labelled? If not, nothing can be attributed to a person. Record actions as "Unassigned (speaker not identified)" unless the text itself names the owner.
- Is the meeting date known? Without it, "by Friday" stays "by Friday".
- Does the transcript look cut off, or machine-made with obvious errors? Say so. Where a garbled word changes the meaning of a decision or a number, quote the passage and flag it rather than repairing it.

If the transcript is too long to hold at once, work through it in consecutive parts, collecting candidate items with their line numbers, then merge. Never summarise a part you did not read; if you had to stop early, say up to which line the record goes.

## Step 2: Pull out the candidates

Go through the transcript in order and mark:

| Look for | Typical wording | Becomes |
|---|---|---|
| Agreement after a discussion | "OK, let's go with...", "agreed", "so we're doing X" | Decision |
| A commitment | "I'll...", "I can take that", "leave it with me" | Action item with that owner |
| An assignment | "Ben, can you...?" followed by acceptance | Action item with that owner |
| A request nobody picked up | "Someone should..." | Action item, Unassigned |
| A question left hanging | "Do we know if...?" with no answer, "let's take that offline" | Open question |
| A stated worry or dependency | "that only works if...", "we're blocked on..." | Risk or blocker |
| A postponed topic | "park that", "next time" | Deferred |

Then test each candidate:

- **Was a decision later reversed in the same meeting?** Record the final state and note the change.
- **Did the person accept?** "Ben, can you do it?" followed by "I'm out next week" is not Ben's action.
- **Is this one action or two?** "I'll draft it and send it to legal" is one owner, two steps; keep it as one item unless different people own the steps.
- **Conditional commitments** stay conditional: "I'll do it if the budget is approved".

## Step 3: Write the record

Use this structure. Leave a section in with "None recorded" when it is empty, so the reader knows it was looked for.

```markdown
# <Meeting title or topic> — <date, if stated>

**Source:** <file name>; full transcript / notes; <N> lines; speakers labelled: yes / no
**Present (spoke or stated as present):** <names as written in the transcript>
**Mentioned, not present:** <names, if useful>

## Summary
<Three to five sentences: what the meeting was for and where it ended. No detail that is not below.>

## Decisions
1. <Decision, in one sentence.> — <who stated or confirmed it> (L<line> or time stamp)

## Action items
| # | Action | Owner | Due | Source |
|---|---|---|---|---|
| 1 | <verb first, specific> | <name, or Unassigned> | <as said, or "not stated"> | L<line>: "<short quotation>" |

## Open questions
- <Question> — raised by <name> (L<line>); <who might answer, only if said>

## Risks and blockers
- <Risk> — <name> (L<line>)

## Deferred
- <Topic> — <to when, if said> (L<line>)

## Unclear in the transcript
- <What could not be determined, and why: unlabelled speaker, garbled passage, two readings possible>
```

Writing rules:

- An action starts with a verb and can be done and checked: "Send the revised quote to Northwind", not "Quote".
- Keep quotations short and exact. Do not tidy them into something the person did not say.
- Convert a relative date ("Friday") to a calendar date only when the meeting date is known, and show both: "Fri 14 Mar (said: 'by Friday')".
- The summary adds nothing new. Every statement in it must appear in a section below it.
- Leave out your own advice unless asked. If the user wants recommendations, put them in a separate section headed "Suggestions (not from the meeting)".
- Do not describe mood, intent or who "seemed" unhappy. Record what was said.

## Step 4: Check before handing over

Go through the finished record once against the transcript:

1. Every name under "Present" is a speaker label or is stated as present. No one is there because they were mentioned.
2. Every owner said or accepted the commitment at the cited line.
3. Every date and number matches the transcript character for character.
4. Each decision is the final position, not an earlier one.
5. Nothing in the summary is missing from the sections.
6. Open the cited lines for a sample of items (all of them, for a short meeting) and confirm they say what the record claims.

## Variations

- **Follow-up email:** the same content, shorter: decisions, then actions grouped by owner, then open questions. Keep "Unassigned" items visible; they are the ones that get lost.
- **Several meetings:** analyse each on its own first, then compare. Mark an action as carried over only if both transcripts show it.
- **Tasks for a tracker:** one item per action with the fields above. Do not create tasks in any tool unless the user asks and the tool is connected.

## Report honestly

Say what the record is based on and what it is not: the file and how much of it was read, whether speakers were labelled, whether the date was known, how many items are unassigned or unclear, and anything you could not do (file could not be opened, audio or video given instead of text: this skill does not transcribe). If asked for something the transcript does not contain, such as a decision on a topic that was never settled, answer that it is not in the transcript.
