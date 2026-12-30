---
name: "loop-graph-workflow"
description: "Run substantive work as a checked loop and a staged pipeline with one final approval gate, then propose skill improvements afterward. Use for multi-step analysis, briefings, and code."
---

# Loop and graph workflow

Use this skill for substantive, multi-step work requests: analysis, briefings, memos, decks, and code. Skip it for quick questions and personal projects. Use only public and cleared source material.

Start with the simplest structure that works. If one step with one check does the job, don't build a pipeline.

## 0. Write the checks first

Before doing any work, write the pass condition for each step. Write it so that a script or a plain yes/no test could evaluate it.

Good checks:
- The MATLAB script runs with no errors and matches the reference test vectors within the stated tolerance.
- Every number in the brief matches the analysis output.
- Every factual claim carries a source.
- The changes touch only the files listed in the plan.
- Every sentence in the results text that states a direction, cause or replication names the population its number came from (stratum, sites, pairs), and every registered check that did not run is listed as not run.
- Identities that hold by construction (closure sums, a term added linearly) are labeled as such, not reported as evidence.
- Before any job that runs longer than a few minutes, one short trial of the exact configuration it will use (same inputs, settings and code path, one fold or one case) finishes without an error, and every constraint the job enforces is computed at the starting settings and found feasible.
- Before a plan is registered or committed, every assumption it makes about existing code (where a switch acts, which rows a term applies to, what a function returns, how indices line up between files) is checked in the code and cited with file and line in the plan.
- Tests for new code are committed in their own commit before the code, and are run once before the code exists to show they fail; any reference outputs a test compares against are saved and committed before the code they protect is edited.
- A registered decision rule names an outcome for every case it can produce, including ties and more than one part meeting the rule.
- Before any test or model run, a coverage check counts the rows that a join, ID map or name match dropped or scored as zero, by season or stratum, and stops the run if they exceed 1% (or a stated limit) of rows or of the measured total. A row scored as zero is checked against the source to confirm it's a real zero.
- Every sentence in a results section that states a count, a direction or an "all"/"every"/"none" claim is computed by the results script from the result files, not typed by hand; hand-written interpretation sits only in hedged lines that name their population.
- A replay or backtest that simulates choices from a pool asserts, at every step, that the chosen item was actually available then (not already taken, kept, reserved or in the future), and that items pre-assigned before the start are out of the pool from the first step.
- Before a rule is registered, the number of seasons, cases or strata the data can actually supply is counted, and the rule asks for no more than that (not "3 of 4 seasons" when only 3 can be tested); a rule that can't be met as written is rewritten and re-registered before any run.
- After every merge with a new data source, the join key is checked for uniqueness, and the run stops if any key appears more than once.
- Each expected value in a test is worked out by hand first and written as a comment beside the assertion, before the code exists, so a wrong expectation is caught when the comment and the assertion disagree, not when the code is blamed.
- Test data that stands in for live data includes at least one partly finished state (a period in progress, a source that lags another, a missing or stale file), not only complete ones, so a guard that passes on clean data but fails mid-cycle is caught by a test.
- A test that checks printed or truncated output (a top-N list, a report section) first confirms the row it looks for is in the printed part, or tests the function behind the output directly; a check for a row's absence passes trivially when the row was cut off.
- When a fix turns on a code path that wasn't running before (a field that's now filled in, a flag that's now set, a file that now exists), the same change tests every caller of that path with the new input, so a dormant bug downstream can't go live with the fix.
- Every scripted edit to a document or file checks that the text it targets was found (an assert or a match count), so a replacement that silently matches nothing fails loudly instead of leaving the old text in place.
- A registered rule decides on the same population the tool will be used on (the same weeks, players, or cases); if a pooled population decides instead, the rule says so and the results report the use population's own number beside it.
- A test that compares values that can be -Inf or NaN (percentiles, dB of zero power) compares them directly (for example `a(:,:,2:end) >= a(:,:,1:end-1) - tol`), never through `diff`, because `-Inf - -Inf` is NaN and the check passes or fails for the wrong reason.
- Before an input check is added to a shared helper, every caller of that helper is listed (grep) and each documented contract is read (for example, values outside the range that a caller is documented to accept); the check goes in the entry point that owns the rule, or a test for each caller is committed with it.
- Before a run, every input that sets the size of the result (a device density, activity factor, duty cycle, device count, or protection criterion) is quoted from the source document with its page or table number, and the quote says whether the value is a total or an active value. The run's configuration cites that quote. A value copied from an earlier paper, a code default, or memory is not a source.
- Every distance or zone result is checked against the range where its propagation model holds (free space only where smooth-earth ITM agrees, a two-ray envelope only inside the last lobe at 4*h1*h2/lambda, nothing past the radio horizon); a result outside that range is flagged in the table or recomputed with a model that holds there.
- To show a test fails before the code exists, run it on a copy of the repo with the new files deleted; a test that adds the repo's own folders to the path (a PathFixture in setupOnce) finds the new code in the working copy and passes for the wrong reason.

- When a fix adds a gate or a limit to a skill, a process, or code ("only when...", "at most...", "never unless..."), a rerun on the main use case shows the gate doesn't block it.

- Before a job fans out to many workers, one worker runs one unit and a fresh reviewer checks about 10 of its items against the sources; the rest launch only after that sample passes.
- A check for a property of the deliverable (names, numbers, links, formatting) runs on the finished file, such as the built .docx, not only on its source files.
- Before a sampling rule is registered (for example, "no errors in a sample of 40"), the probability that the rule passes at the expected error rate is computed. A rule that passes less than about half the time at the expected rate is rewritten first. (At a 7% error rate, "no errors in 40 items" passes about 5% of the time; two reviews failed before the rule was relaxed.)
- The smoke trial before a long batch includes at least one case built to hit each limit or error path the batch can reach (a solver time limit, an infeasible case, a missing input), and the check confirms the job handles it as designed (recorded and reported, not a crash).
- Before a rule drops, skips, or labels rows from an early state ("can't change", "fixed", "out of scope"), the same label is checked against the final output, and the check counts rows whose label the final output contradicts.
- Every count in a table is defined in its header the same way the code that makes it filters, and a test recounts it from the raw output with the header's definition.

- Every word in a headline, axis title, or panel title that names a data series or a cause is checked against the source column or run log. A label like "today's plan" must match what the file holds (it held the baseline plan), a unit word like "radars" must match the row type (the rows were records), and a cause like "stopped at a time limit" is written only if the data shows it (the data showed only run time of 244 s or longer). When the data doesn't show the cause, the text states what the data does show.
- A schematic or illustrative figure carries the word "illustration" in its subhead or source line, and any number on it that does not come from a run is labeled as illustrative.
- Before a commit, the staged diff is read for deletions the task didn't call for (`git diff --cached --name-status | grep '^D'`); a cleanup command never removes a folder that holds tracked files.
- Figure code is run end to end by one driver script before the commit, from a clean state, and the figure files it writes are the ones the document embeds.

These are not checks:
- The output looks good.
- The model is confident.
- No errors were raised. (An absence of errors doesn't prove the result is correct.)

If you can't write a real check for a step, say so in the final report. That step needs human review.

## 1. Map the graph

Before you start, list the steps as nodes. Name each node's input, output, and check.

Example: ingest sources → analyze → verify → draft → format.

Apply these rules to the map:
- **Draw an edge only where data crosses.** If a step doesn't read the previous step's output, it doesn't need to wait for it. Run independent steps in parallel.
- **Use code for deterministic steps.** Merging, ranking, deduplicating, unit conversion, dB arithmetic and before-and-after comparisons are scripts, not judgment calls. If you can describe a step without the words judge, decide, assess or summarize, write code for it.
- **Set a stop condition.** State what "done" means for the whole run, and set a limit on passes.

Show the map in one or two lines. Don't ask for approval on the map unless the scope is unclear.

## 2. Run each step as a loop

For every step, run this cycle until the check passes or you reach three passes:

1. **Observe:** Read the inputs and the previous step's output.
2. **Orient:** State what the step must produce and what could be wrong.
3. **Decide:** Choose the approach.
4. **Act:** Do the work, then run the step's check.

Typical checks:
- Code: lint it and run it against known cases.
- Numbers: recompute them and compare with the sources.
- Text: check facts against cited sources and check the style guide.
- Long jobs: run the smoke trial from step 0 first. If it fails, fix the cause before launching; don't launch and wait to see. Log a smoke-trial failure as infrastructure, not as a result.
- Calls to a remote computer through device tools can time out. For example, calls to a linked Mac time out at about 140 seconds. Start any job that may run longer in the background with its output going to a log file, and poll with short calls. Never wait more than 120 seconds in one call. Before you relaunch a job, check for a process left from the first launch and stop it, so two copies don't write the same results.

If a step still fails after three passes, stop and report what failed. Don't pass bad output downstream.

If a check fails because the registered method can't meet it, rather than because of a bug in the code, stop at once instead of using the remaining passes: another pass would change the method, which needs a new registration. Back the diagnosis with checks that separate the two causes (for example, verify the operator and the reference each on their own), and label the cause as diagnosed, not proven.

When a check fails, send back a structured return, not a vague "try again":

```
UNIT      the step or file that failed
VERDICT   fail
REASON    which check failed
EVIDENCE  expected vs. actual, with file and line
SCOPE     fix only this unit; don't touch anything else
```

The scope line keeps a fix from spreading. Never redo units that already passed, because rerunning correct work can make it fail for unrelated reasons.

## 3. Use a fresh reviewer for high-stakes output

For high-stakes work, have a separate agent that hasn't seen the drafting review the result against the sources. Give the reviewer the checks and the sources, not the drafter's reasoning, so you don't get two optimists agreeing. A reviewer verdict must change what happens next: pass, or a structured return. A verdict that changes nothing is only a report. Ask one reviewer to compare each claim sentence in the results text with the stratum its number was computed on, because summary numbers pooled across strata are where overclaims have appeared.

## Scale up with a lead and workers (large jobs only)

Use this layer only when a job has many independent pieces, such as several bands, scenarios, sites, or source documents. For a small job, skip it.

- **Lead (chief of staff):** Holds the goal, the graph, and the checks. Splits the work, assigns it, merges results, and runs the final review. Doesn't do the detailed work itself. Uses the most capable model.
- **Planners (project managers):** One per workstream. Each breaks its workstream into small tasks that one worker can finish in one short run, with one input, one output, and one check.
- **Workers:** Each does one small task with only the context that task needs. Use a cheaper, faster model for well-defined tasks, and code for deterministic ones.

Rules:
- **Keep tasks small.** Small tasks keep each run cheap, focused, and easy to check. If a task needs more than one check, split it.
- **Give each worker a brief, not the whole history.** Include the objective, the inputs, the output format, the check, and the scope boundary.
- **Give each worker its own scratch folder.** Name a private folder in each brief (for example `/home/claude/<task>-<worker>/`) and tell workers not to write to `/tmp`, which parallel workers share.
- **Smoke-test shared setup before launching workers.** Run any setup commands the briefs share (links, copies, environment) once in a scratch copy and check the result (for example, that the data files the tests need are readable), so one broken step doesn't break every worker.
- **Return results, not transcripts.** Workers send back the output and the check result. Planners send the lead a summary and any failures.
- **Track progress visibly.** Keep a task list that shows each task's status (for example, 0/3 done) so the user can see where the run stands.
- **Spend on judgment, save on volume.** Put the expensive model on planning, merging, and review, not on repetitive work.

## 4. Approve only the last step

Don't interrupt the user between steps. Put the one human gate at the point of highest consequence and lowest reversibility: before anything is finalized, published, sent, or briefed to leadership. At the end, present the finished output with:

- What each check found and what you fixed.
- Any open issues or assumptions.
- A confirmation prompt before you finalize or publish.

## 5. Propose improvements

After the user approves, list up to three changes that would have prevented a correction or a failed check. Write each as a proposed edit to an existing skill or to a project instruction. Never apply edits without the user's approval.

To keep the learning useful:
- **Log durable lessons only.** Skip one-off noise. Record what happened, what was wrong, and what's correct.
- **Promote on repetition.** When the same correction shows up twice, propose turning it into a permanent check or a skill rule.
- **Prefer new checks over new prose.** A lesson that becomes a pass condition in step 0 is better than a reminder.
- **Verify before marking a lesson resolved.** Don't call a fix done until a check proves it.