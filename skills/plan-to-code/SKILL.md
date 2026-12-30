---
name: "plan-to-code"
description: "Use to take MATLAB work from idea to pushed code: write a plan .md, red team and fix it, push it, build with built-ins, red team the code, then vectorize. Also use to resume at any stage."
---

# Plan to code

This skill runs a standard build sequence. It sets the order, the handoffs, and the gates. The skills it calls do the detailed work, so load each one at its stage and follow it.

| Stage | Skill to load | Output |
|---|---|---|
| 1. Plan | None | `PLAN_<topic>.md` |
| 2. Red team the plan | `red-team-review` | Review file, fixed plan |
| 3. Push the plan | `public-repo-release` if the repo is public | Plan commit on the remote |
| 4. Build | `matlab-builtin-first`, `loop-graph-workflow`, `mac-matlab-runner` | Tests and code |
| 5. Red team the code | `red-team-review` | Review file, fixed code |
| 6. Vectorize | `matlab-builtin-first`, `mac-matlab-runner` | Faster code, same results |
| 7. Ship | `public-repo-release` if the repo is public | Final push and report |

If a listed skill isn't available, do that stage from the steps in this file and say so.

## Which rules win

The called skills have their own approval steps, which would stop this sequence at every stage. When the user runs this skill, they approve the following without another question:

- Independent reviewer agents for stages 2, 5, and 6
- Fixes for confirmed findings
- Committing the review file and the failing tests with the work, on the working branch instead of a separate `red-team/` branch
- The plan push in stage 3

Gate 1 and gate 2 replace the gates in `red-team-review` and `loop-graph-workflow`. Everything else in those skills still applies, including the privacy and clearance checks. The repo's `CLAUDE.md` wins over this file.

## Choose where to start

- **New idea:** Start at stage 1.
- **A plan exists:** Find the first stage that isn't done. Don't rely on the plan's `Status` line, because it can be out of date. Check for a review in `reviews/red-team/`, check that the plan answers each finding, and check whether the functions and tests that it names exist in the code.
- **Code exists:** If the user asks only to red team or vectorize, start at stage 5 or 6.
- **Small change:** For a fix to one function, skip the plan. Write the failing test, fix the code, and run the tests.

Show the seven stages in the task list, so that the user can see progress from a phone.

## Stage 1: Write the plan

1. Read the repo and any existing `PLAN*.md` files. Follow the repo's naming and folder conventions.
1. Write the plan with these sections:
   - Status: the current stage, the date, and the commit or review it refers to
   - Goal, and what's out of scope
   - Inputs and outputs, with file names, variables, and units
   - Functions to add or change, with one job for each
   - Built-in or toolbox function for each step, or the reason that none fits
   - Existing code the plan relies on, cited by file and line
   - Assumptions, with a source for each number
   - Pass condition for each step, written so that a script can test it
   - Reference case that the finished code must match
   - Risks: the two or three most likely ways that the result could be wrong without an error
   - Open decisions for the user, each with your recommendation and what it changes
1. Read the cited code before relying on it. Don't assume what a function returns.

## Stage 2: Red team the plan

1. Run `red-team-review` on the plan with a reviewer that didn't see the drafting.
1. Confirm each finding against the repo before you edit.
1. Fix every confirmed finding in the plan. If you don't fix one, record the reason.
1. If a critical finding changed the approach, review the changed sections once more.
1. Limit this stage to two review passes. If a critical finding is still open after that, take it to the user at gate 1.

## Stage 3: Push the plan

1. Commit the fixed plan and the review file together. The request to run this sequence covers this push.
1. Follow the repo's branch rule. If the repo has no rule for pushing to `main`, use a branch.
1. Keep study data, site names, and private values out of any public repo. If the plan needs them, put it in the private repo.
1. Confirm the commit on the remote.

**Gate 1:** Stop and give the user the plan summary, what the review changed, and the open decisions. Ask whether to build. Skip this gate if the user already said to plan and build in one run and no open decision affects the result.

## Stage 4: Build

1. Write the tests first, one or more for each function, including subfunctions. Work out expected values by hand or from the reference case. Commit the tests, and confirm that they fail before the code exists.
1. For each step, use the built-in that the plan names, and verify it in the live MATLAB session.
1. Run each function as a checked loop: write, run `checkcode`, run its tests, and fix. Stop after three failed passes and report.
1. Use array operations where they're the clear way to write the step. Leave harder vectorizing for stage 6.
1. Follow the `_revN` naming. When behavior changes, make a new revision instead of overwriting the old one.
1. Fail loudly on bad input. Don't return a default silently. Check for NaN before any `max` or `min`, because `max(0, NaN)` returns 0 in MATLAB.
1. If the build shows that the plan is wrong, update the plan in the same commit. If the change affects a result or a decision, ask the user first.

## Stage 5: Red team the code

1. Run `red-team-review` on the committed code, with the mutation check.
1. For each confirmed finding, add a test that fails, fix the code, and confirm that the test passes.
1. Run the full test suite, and compare the number of tests with the number you expect.
1. Run the reference case from the plan end to end, not only the unit tests.
1. Fix all critical and major findings before stage 6. Vectorizing wrong code makes the errors harder to find.

## Stage 6: Vectorize

1. Put the vectorized code in a new `_revN` file, and keep the reviewed version so that both can run side by side.
1. Save the reviewed code's outputs on the reference case and on edge cases: empty input, one row, NaN, and -Inf. This is the baseline.
1. Profile the code. Work on the slowest loops first. Leave a loop alone if it's fast or if vectorizing makes it hard to read.
1. Replace loops, `arrayfun`, and `cellfun` with array operations or vectorized built-ins.
1. Estimate peak memory at the largest real input. If a full expansion doesn't fit, process it in blocks.
1. Compare with the baseline. Integers, indexes, and flags must match exactly. Floating-point values must match within a tolerance that you state and justify.
1. If the code uses `parfor` or a shared Rev folder, run the parallel and multi-server checks in `matlab-builtin-first` again on the new version.
1. If the code uses random numbers, confirm that the draw order didn't change, or tell the user that the results will differ.
1. Time both versions at a realistic size. If the new version isn't faster, keep the old one.
1. Have a fresh reviewer check only the vectorized changes. These edits came after the stage 5 review, so that review doesn't cover them.

## Stage 7: Ship

**Gate 2:** Show the commits, test counts, review results, and timing, and ask before pushing. Skip this gate if the repo has a standing push-to-main rule.

1. Push, and confirm the commit on the remote.
1. Update the plan in the same push: change its `Status` line, and mark each step as done with its commit ID. If a main `PLAN.md` describes this work, update its status too.
1. Record decisions and lessons where the project keeps them, such as `CLAUDE.md` or `AGENTS.md`.

## Report

Keep it short enough to read on a phone:

- What was built, and the commit
- Findings from each review: found, fixed, and still open
- Tests passed, failed, and not run
- Time before and after vectorizing, and the largest difference from the baseline
- Decisions that need the user