---
name: "senior-meeting-frame"
description: "Builds a one-slide, one-pager, read-ahead, or spoken meeting opener using the senior meeting frame. Use for pre-briefs, decision meetings, or \"how do I open this meeting.\""
---

# Senior meeting frame

Use this skill when the user wants to open a meeting, briefing, pre-brief, or decision discussion with a senior leader or political appointee. It produces a single slide, a one-pager, a read-ahead email, or a spoken opener.

The frame comes from Rob D. Willis's "senior meeting frame." In 30 seconds it tells the room what the meeting decides, why now, what information is coming, what you need back, and whether the agenda is right.

## The four parts

| Part | What it does | Rule |
| --- | --- | --- |
| The decision | Names the one decision, why it's needed now, and how long you need. | One sentence that starts with "We need to decide whether..." or "We need to decide which...", plus stakes or a deadline. Follow it with the time ask, such as "I need 10 minutes." |
| What I'll give you | Previews the information you bring. | Two or three items. State the count out loud. Each item must pass the so-what test. |
| What I need back | States the exact output you need and your recommendation. | One decision with named options, followed by "I recommend...". No open-ended "thoughts?" |
| Check the frame | Lets the leader reset the agenda before you start. | One question, such as "Is there anything else you'd like me to cover first?" Have a pivot ready. |

## Bad and good openers

**Bad:** "Thanks for the time. I wanted to walk you through where we are on 7 GHz and get your thoughts."

This opener has no decision, no deadline, no count, no ask, and no recommendation. The leader can't tell what the meeting is for.

**Good (illustrative facts):** "We need to decide whether to recommend Option B for the 7125–7400 MHz coordination zones, because the FCC comment window closes December 12. I need 10 minutes. I have two pieces of information: the auction revenue at stake and DoD's position on smaller zones. Then I need a go or no-go on Option B. I recommend go. Is there anything else you'd like me to cover first?" (67 words)

## Workflow

1. Get the inputs. Read any notes, memo, or analysis the user provides. If something is missing, ask only for what you need, in this order:
    1. "What's the one decision you need from this meeting?"
    1. "Why does it need to be decided now?"
    1. "What do you recommend?"
1. Ask which format to produce, unless the user already said:
    - One slide (.pptx or a Slides artifact)
    - One-pager (a doc)
    - Read-ahead email (sent the day before)
    - Spoken opener only (in chat)
1. Draft the four parts, then run these checks:
    - **Decision test:** The decision can be answered yes or no, or by picking from named options.
    - **Stakes test:** The decision line says what happens if no one decides, or names a deadline.
    - **So-what test:** For each information item, ask "Could this change the decision?" Cut any item that is context, history, or a description of effort, and move it to backup material. Keep each surviving item to one line with one number or fact.
    - **Match test:** What I need back matches the decision exactly. If they differ, fix the decision.
    - **Plain-language test:** No acronym appears without a plain-language gloss for a non-technical reader.
1. Write the spoken opener and count its words. It must be 75 words or fewer, about 30 seconds at 150 words per minute. If it runs long, cut words from the information items first. Report the word count to the user.
1. Write a reframe pivot: one line that says which information item you'll cut or shorten if the leader asks you to cover something else first.
1. Show the user the draft text, word count, and pivot in chat. Wait for approval before building the final file.
1. Build the output:
    - **One slide:** Make the decision the slide title. Use the four part names as row labels in a two-column layout. Put the spoken opener and the pivot in the speaker notes. If the `slide-design` or `ntia-talking-deck` skill is available, use the NTIA template and mark the slide DRAFT//PRE-DECISIONAL.
    - **One-pager:** Use the four parts as headings. Add an optional "Background" section of three bullets or fewer and an optional "Backup" section for items cut by the so-what test. Put the spoken opener and pivot at the bottom. Keep it to one printed page.
    - **Read-ahead email:** Write a subject line that names the decision and the deadline. Write the body as the four parts in short paragraphs, 150 words or fewer, ending with the check-the-frame question so the leader can reply before the meeting.
    - **Spoken opener:** Return the four parts, the script, the word count, and the pivot in chat.

## Guardrails

- Use only public or cleared material for NTIA work.
- Don't add a fifth section. Content that doesn't fit the four parts goes in backup material.
- Always include a recommendation. If the user has no recommendation, say so in the draft and ask whether to frame the meeting as "options only."
- Apply the `google-dev-docs-style` skill to all text when it's available.