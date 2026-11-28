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