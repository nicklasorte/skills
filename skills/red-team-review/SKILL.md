---
name: "red-team-review"
description: "Runs an independent red team review of code, a repo, an analysis, a brief, or a filing; runs the code, refutes its own findings, tracks prior findings, and commits the review .md to a new branch in a repo."
---

# Red team review

This skill tries to break a piece of work before someone else does. A reviewer that didn't see the drafting attacks the work, runs what it can run, and keeps only the findings that survive a refutation pass.

Use it for code, repos, analyses, briefings, decks, memos, and filings. Use only public and cleared material.

## Rules

- **Keep the reviewer independent.** The reviewer gets the work, its sources, and the checks. It doesn't get the drafter's reasoning, chat history, or intended conclusions.
- **Run, don't read.** A finding that you can test by running code or recomputing a number must be tested. Reading the code isn't a check.
- **Report evidence, not opinions.** Every finding needs a location (file and line, page, or slide), expected versus actual, and a concrete failure scenario.
- **Never edit the work under review.** The skill writes the review file only. Fixes are a separate step that needs approval.
- **Don't simulate.** If a test, dataset, or tool is missing, list it under "Not run" and say what it would have shown.
- **Prefer precision to volume.** A review with no findings is better than a review with wrong findings. Drop anything you can't back with evidence.
- **Never relay reviewer findings unread.** Before a finding goes in the report, open the cited file, page, or output yourself and confirm it says what the finding claims.

## Step 1: Scope the target

1. Identify the target type: repo, code file, analysis output, document, or deck.
2. Identify what the work claims: the result, the numbers, and the decision it supports.
3. Collect the sources the work depends on: input data, reference cases, cited rules, and the test suite.
4. In a repo, read `REVIEW.md` and `CLAUDE.md` if they exist. Use them to tune what to flag and what to skip, such as known limitations or intentional choices.
5. Write the pass conditions before the review starts. Write each one so a script or a yes/no test can evaluate it. For example: "The test suite passes," "Every number in the brief matches the analysis output," or "The propagation model is valid for the stated distance and frequency."
6. Look for earlier reviews of the same target: files in `reviews/red-team/` on the current branch and on any `red-team/*` branches, or a review the user links. If one exists, this is a re-review: load its findings and their IDs for step 4.

If you can't write a real check for a claim, mark it for human review.

## Step 2: Launch the independent reviewer

If the Agent tool is available, spawn fresh agents (not forks). For a small target, use one reviewer. For a large repo or a long document, run two to four reviewers in parallel, each assigned one group of lenses from step 3. Give each reviewer only:

- The target (paths, files, or text).
- The claims and sources from step 1.
- The pass conditions.
- Its assigned lenses from step 3.
- The finding format in step 5.

If no subagent tool is available, run the review yourself and state at the top of the report that the review isn't independent.

Reviewers from the same model family as the drafter share its blind spots and tend to favor its output. For work going to leadership, regulators, or the public, say in the report that a human or a different model should also review it.

### Calibrate the reviewer

For high-stakes work, check the reviewer before you trust a clean result:

1. Make a scratch copy of the target and plant two or three known errors of the kinds in step 3, such as a wrong number in a brief or a unit mixup in code. Record them where no reviewer can see them.
2. Have a separate reviewer, with the same brief as the real review, review the seeded copy.
3. Under "Checks run," report how many planted errors it caught. If it missed any, say that a clean result is weaker evidence, and add the missed kind of error to the lenses for the real review.

Never plant errors in the real target, and never show the seeded copy to the real reviewer.

## Step 3: Attack the work

The reviewer works through each lens that applies to the target.

### For all targets

- **Assumptions:** List the load-bearing assumptions. Try to break each one with the raw data or the source.
- **Numbers:** Recompute every figure from its source. Flag any figure you can't trace.
- **Overclaims:** Compare each claim sentence with the population or stratum its number came from. Flag pooled numbers presented as general results.
- **Pre-mortem:** Assume the work failed six months from now. Name the three most likely causes.

### For code and repos

- **Run the code.** Run the test suite from a fresh clone in a clean environment, so missing files and unrecorded dependencies show up. Reproduce one published or saved reference case before trusting new results. For MATLAB, use the MATLAB tools on the connected device when they're available.
- **Correctness:** Look for off-by-one errors, unit and dB/linear mixups, index misalignment between files, silent NaN or zero handling, and dropped rows in joins.
- **Edge cases:** Test empty inputs, boundary values, and the largest realistic input.
- **Reproducibility:** Check for hardcoded paths, unseeded random numbers, and dependencies that aren't recorded.
- **Hygiene:** Check for committed secrets, credentials, or data that isn't cleared for the repo.
- **Second source for decisions:** For a tool that recommends an action, recompute its top recommendation with a second, independent source for every input it depends on (another projection set, another dataset, another model). Report the recommendation as fragile if it no longer clears its own bar under the second source.
- **Test strength (mutation check):** In a scratch copy, make 5 to 10 small changes that should break results, such as flipping a sign, dropping a dB-to-linear conversion, or shifting an index by one. Run the tests on each. Report how many the tests caught, and list each one they missed as a finding. When a mutant is applied by text replacement, assert that the replacement matched exactly once and inside the intended function or block (a pattern that also appears in an earlier preset or branch silently mutates the wrong code and the mutant proves nothing).

### For spectrum and RF analysis

- Check that the propagation model fits the scenario (frequency, distance, terrain, and percentage of time).
- Check results against physical bounds, such as free-space loss.
- Check protection criteria (I/N or other) against the cited source.
- Check every emission limit the work calls "the" limit against the standard's full set: conducted versus radiated (TRP) forms for the equipment class (TS 38.104 OTA limits for BS type 1-O are the basic limit + 9 dB), the regional categories (Category A or B), and whether the band is in the standard at all. Report the result under each limit, or flag the one the work chose.
- Check whether single worst-case numbers hide the distribution. Ask for a CDF where it matters.
- Run a sensitivity check on the one or two assumptions that drive the result.
- Test every figure or table the work calls a check, a bound, or an estimate against the result it describes, for every site and case. For example, a smooth-earth radius should reach the farthest exceeding location over terrain. Make this a pass condition. Where it fails, report where and why, and flag any text that still calls it a check or a bound.

### For briefs, memos, decks, and filings

- **Sourcing:** Every factual claim carries a source, and the source says what the claim says.
- **Audience misread:** Find the sentence or chart a non-technical reader is most likely to misread.
- **Evidence sufficiency:** For each conclusion, ask whether the evidence shown is enough to support it, not only whether it's correct.
- **Missing content:** List what a complete version would cover that this one leaves out, such as an alternative, a counterargument, or a stakeholder. Adversarial reviews tend to push toward cutting, so check for gaps as well as errors.
- **Durability:** Find the claim most likely to fail under challenge.

### For filings, positions, and leadership briefings

- **Opposing filer:** Write the strongest technical rebuttal the other side would file, using only public sources. Name the specific studies, rules, or data it would cite. State which parts of the work survive the rebuttal and which don't.
- **Hardest questions:** List the five hardest questions a political appointee, a commissioner, or an opposing party would ask. For each, say whether the work answers it and where, or note that it doesn't.

## Step 4: Refute the findings

Run a second pass that assumes each finding is false until evidence proves it:

1. Re-run or re-check the evidence for each finding. For code, trace the call chain and search for guards or handlers elsewhere that already prevent the failure. Where possible, write a short test that fails because of the bug.
2. Mark each finding **CONFIRMED** (reproduced), **PLAUSIBLE** (supported but not reproduced), or **REFUTED**.
3. Drop refuted findings from the report. Keep a count of how many were dropped.
4. When two reviewers, or a reviewer and a second check, reach different rankings or recommendations from the same data, report as robust only what both agree on, and label the rest not robust. Don't act on a disputed ranking until a registered test settles it.

### Re-review: track prior findings

If step 1 found an earlier review, re-check each prior finding against the current version and mark it:

- **Fixed:** The check that showed the problem now passes. Cite the check.
- **Open:** The problem is still there.
- **Regressed:** It was marked fixed in an earlier review and has come back.
- **No longer applies:** The code or text it pointed to was removed. Say what replaced it.

Keep every prior finding's ID. Number new findings after the highest prior ID, so `RT-07` always means the same finding.

## Step 5: Write the report

Use this structure:

```markdown
# Red team review: <target>

- **Date:** YYYY-MM-DD
- **Target:** <repo@commit, file, or document and version>
- **Reviewer:** independent agent | not independent (reason)
- **Verdict:** ship | ship with fixes | don't ship
- **Prior review:** <path, or none>

## Summary

<Two or three sentences: the most serious problem and what it puts at risk.>

## Prior findings

| ID | Finding | Status | Evidence |
|---|---|---|---|

<Omit this section on a first review.>

## Findings

### RT-01: <short claim> (critical | major | minor) — CONFIRMED | PLAUSIBLE

- **Location:** <file:line, page, or slide>
- **Evidence:** <expected vs. actual, command run and output>
- **Failure scenario:** <concrete input or situation → wrong result>
- **Suggested fix:** <one or two sentences>
- **Failing test:** <path and failure output, or none>

## Opposing filer and hardest questions

<The rebuttal summary, what survives it, and the five questions with answered or not answered. Omit for code-only reviews.>

## Checks run

| Check | Result |
|---|---|

## Not run

<Each check that couldn't run, why, and what it would have shown.>

## Refuted

<Number of candidate findings dropped in the refutation pass.>
```

Rank findings by severity, most severe first. Use these definitions:

- **Critical:** The main result or decision is wrong or unsupported.
- **Major:** A number, claim, or code path is wrong, but the main result might survive.
- **Minor:** Clarity, hygiene, or robustness issues.

## Step 6: Deliver

### Failing tests for confirmed findings

For each CONFIRMED code finding, draft a test that fails because of the bug:

1. Use the repo's test framework. For MATLAB, use `matlab.unittest`.
2. Work out the expected value by hand and write it as a comment beside the assertion.
3. Run the test to show it fails, and put its path and failure output in the finding.
4. Don't commit the tests until the user approves. Then commit them in a separate commit on the review branch, where the repo keeps its tests.

Never weaken, skip, or delete existing tests.

### Clearance gate

Before any commit or push, scan the report, the tests, and any quoted output for:

- Classification, CUI, or other handling markings.
- Internal-only names, systems, or locations.
- Data that isn't cleared for the repo.

If the scan finds anything, stop and show the user what it found. Don't commit. Apply the gate strictly when the repo is public.

### If the target is a repo

1. Create a branch named `red-team/YYYY-MM-DD-<scope>`.
2. Write the report to `reviews/red-team/YYYY-MM-DD-<scope>.md`. Create the folder if it doesn't exist.
3. Commit only that file. Use the message `Add red team review: <scope>`.
4. Don't push or open a pull request until the user approves.
5. Tell the user the branch name, the file path, and the verdict.

If the repo is on the user's computer, write and commit through the device shell. If it's on GitHub, clone it into the workspace, commit there, and push only after approval. Tell the user that an unpushed commit in the workspace is lost when the session ends.

### If the target isn't a repo

Deliver the report as a doc, or as a .md file if the user asks for one.

## Step 7: Gate and follow up

Present the verdict, the top three findings, and the checks that ran. Then ask before doing any of these:

- Pushing the branch or opening a pull request.
- Committing the failing tests.
- Fixing any finding.
- Sharing the review outside the conversation.

Human review is always required for policy judgment and for anything that leaves the organization. A passing red team review isn't approval.

### Lessons

Compare this review's findings with earlier reviews. When the same kind of finding appears in two or more reviews, propose one of these, and apply it only with the user's approval:

- A rule in the repo's `REVIEW.md`.
- A new pass condition or lens in this skill.
- An edit to the skill that produced the work, such as matlab-builtin-first.