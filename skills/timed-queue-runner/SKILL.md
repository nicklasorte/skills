---
name: "timed-queue-runner"
description: "Use to set up or run a long task as small timed rounds in one chat, with a repo queue, one step per round, a stop rule, and results held for review. For \"keep going for an hour\" or \"run this all week.\""
---

# Timed queue runner

A long task runs as many small rounds. The queue lives in a repo, so any round can resume from the file instead of from chat history.

## Decide whether it fits

Use this skill when the steps are independent, small, and easy to check. Don't use it when each step needs a judgment call from the user, or for steps that send messages, spend money, or delete data.

If the repo already has a queue script and runbook, follow them exactly and skip to [Run a round](#run-a-round).

## Set up

Ask only for what's missing: the task, the repo, and the stop time. Then create the following:

1. **Queue file:** One row per step, with an ID, instruction, status, result, note, and a flag for steps that need the user.
1. **Queue script:** Commands for `next`, `done`, `status`, and `close`. The script, not the model, enforces the limits.
1. **Runbook:** One page that a smaller model can follow without other context.

Build these guards into the script:

- A daily step limit and an end condition
- A pause for any source that gives two steps in a row without a usable answer, whether the result is `blocked` or `not_examined`
- A limit on tries for each step, after which the script parks the step
- A lock on the open step, so that two rounds can't work on it at once
- Required evidence for each result: a quote and URL for a hit, and a control search that proves the search works for a no-hit
- A `not_examined` result, so that an incomplete check never counts as a no-hit
- Hits held for review, never merged into the main data

### Pilot each source

Before you write many steps for a source, run one step on it by hand, in the browser or tool that the rounds will use. Confirm the following:

- The source covers the place, period, or data that the steps need. Run a broad control search that should return rows.
- The controls work, such as dropdowns, checkboxes, and the **Search** button.
- A typical search returns few enough results to read in one round.
- No sign-in or human check appears.

If a check fails, fix the steps or drop the source. One control search can show that a whole group of steps would end as `not_examined`.

### Test the script

Test one full round, including a rejected result, before scheduling anything. Show the user the number of steps, the pace, the end date, and the steps that need them. Start after they approve.

## Run a round

1. Run `next`. Do only the step that it prints.
1. Record the result with `done`.
1. Push when the script says to, through the repo's push gate if it has one. A lost workspace loses every result since the last push, so in a new queue, push at least every five steps.
1. After the first 10 steps, and at the end of each day, check the yield: the share of steps that ended in a hit or a proven no-hit. If it's under half, stop scheduling. Tell the user which sources fail and why, and propose fixed steps.
1. If the script says to stop for the day, run `close`, push, and schedule the next day's round.
1. If the queue is finished, or every remaining step needs the user, tell them and schedule nothing.
1. Otherwise, schedule one message back to this chat for the next round. Include the repo path, the commands, the stop rule, and the last step done.

Keep each reply to two sentences, and don't ask questions between rounds. Never have two rounds scheduled at once.

## Handle problems

- **Sign-in, CAPTCHA, or block:** Record the step as blocked and continue. Don't work around it.
- **Lost workspace:** Clone the repo again, and resume from the queue file. Steps recorded after the last push are gone, so the script hands them out again.
- **Another session has the queue:** If the remote has newer queue commits than yours, stop. Two runners overwrite each other's results.
- **Same error twice:** Stop, report it, and schedule nothing more.

## Review

Every day or two, prompt the user to review the held hits with a stronger model. For each hit, open the source, confirm the quote, and then accept or reject it. Report the counts of hits, no-hits, blocked steps, and steps not examined, grouped by source. Use those counts to rewrite or remove steps before the next day's rounds.