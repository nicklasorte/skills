---
name: "matlab"
description: "Single entry point for the MATLAB skills in this collection. Picks and loads the right ones for the task. Use when the user runs /matlab, or when a MATLAB request could fit more than one skill."
---

# MATLAB skill picker

Read the request, pick from the table, load the skills with the Skill tool, and do the work. This file only chooses. The skills it loads have the instructions.

## Pick

Find the row that matches what the user wants at the end, not the words they used.

| The user wants | Load |
|---|---|
| A function, a fix, a plot, a conversion, or any small code change | `matlab-builtin-first` |
| A new tool or analysis, from idea to pushed code, or to vectorize or resume one | `plan-to-code` |
| A new study's inputs, an Excel workbook for a run, an init script, or a run that other people can start | `study-run-workbook` |
| Bad inputs caught, or a function hardened | `matlab-argument-checks` |
| Comments or help text, with no change to the code | `matlab-code-comments` |
| Tests, a simulation, or a long job run on the user's Mac | `mac-matlab-runner` |
| Old and new results compared, or two methods compared | `matlab-results-compare` |
| Errors found in code, a plan, or an analysis | `red-team-review` |
| To know what code does, or a method section written from it | `matlab-code-to-report` |
| Results put in a paper, or a paper updated after a rerun | `matlab-results-to-paper` |
| Code pushed to a public repo, or a pin moved to new public code | `public-repo-release` |
| Work that continues in timed rounds, such as "keep going for an hour" | `timed-queue-runner` |
| A lesson or tutorial that teaches MATLAB | `oxford-tutorial-lessons` |

## Add the supporting skills

- **Any new or changed code:** also `matlab-builtin-first`. The exception is a comment-only change.
- **Anything that runs on the Mac for more than a minute:** also `mac-matlab-runner`.
- **Work in an existing repo:** read its `README.md` and `CLAUDE.md` or `AGENTS.md` first, for context and past decisions.
- **A push to a public repo at the end:** also `public-repo-release`, just before the push.
- **A chart or map as the product:** also `dataviz-resources`.

Load a supporting skill when its step starts, not all at once. Most requests need one to three skills.

## Settle close calls

- **`matlab-builtin-first` or `plan-to-code`:** One function or one fix is the first. Several functions, or a choice of method, is the second.
- **`red-team-review` or `matlab-results-compare`:** "Is this right?" is the first. "Is this the same as before, or as the other method?" is the second.
- **`matlab-code-to-report` or `matlab-results-to-paper`:** How it was calculated is the first. What came out is the second. A full paper needs both, method first.
- **`matlab-argument-checks` or `study-run-workbook`:** Checks inside a function are the first. Checks on workbook cells are the second.
- **`matlab-code-comments` or `matlab-code-to-report`:** Text in the `.m` file is the first. Text in a document is the second.

If two rows still fit and the choice changes what the user gets, ask one question that names both. Otherwise pick one and start.

## Chain skills for larger requests

| Request | Order |
|---|---|
| New study, start to finish | `plan-to-code`, `study-run-workbook`, `mac-matlab-runner`, `matlab-results-to-paper` |
| Change old code safely | `matlab-results-compare` (freeze a baseline), `matlab-builtin-first`, `matlab-results-compare` (compare) |
| Get old code ready to share | `matlab-code-comments`, `matlab-argument-checks`, `red-team-review`, `public-repo-release` |
| Rerun and update the paper | `mac-matlab-runner`, `matlab-results-compare`, `matlab-results-to-paper` |

`plan-to-code` already calls the red team, build, and push skills at its own stages. Don't load them again beside it.

## Start

Say in one line which skills you picked and why, and then start. For example: "Using `matlab-results-compare`, because you want to know whether rev 12 changed the zones." If the user names a different skill, use that one.

- **Called with no task:** Reply with the choices as a short list in plain words, and ask what they want to do.
- **A listed skill isn't available:** Say so, and do the step without it. Don't stop.
- **A MATLAB skill is available but isn't in this file:** Use it if its description fits better, and tell the user that this list needs an update.