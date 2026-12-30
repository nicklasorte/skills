---
name: matlab-results-compare
description: Compares MATLAB results from old and new code, two Rev folders, or two methods; freezes a baseline, sizes every difference, and isolates the cause. Use for "did the results change" or "compare these two methods."
---

# Compare MATLAB results

Use this skill to answer one of two questions:

- **Same method, new code:** Did anything change? The expected answer is no difference, to the last bit.
- **Two methods:** How far apart are they, and why? The expected answer is a table of differences with a cause for each.

Decide which question it is first, because the pass condition is different. For the vectorizing step of a build, `plan-to-code` stage 6 is enough. For running jobs on a Mac, use `mac-matlab-runner`.

## Set up a fair comparison

1. Record the commit of each side, the MATLAB release, and the computer. Stop if the code that runs isn't at the commit you recorded. A later clone can run different code under the old label.
1. Give both sides the same inputs. Compare the saved inputs (`cell_sim_data` and the run variables), not only the settings you meant to use. An analysis step that reads today's inputs with last week's path loss gives a wrong answer and no error.
1. Run each side in its own new Rev folder. Don't run new settings in a finished folder.
1. Write the pass condition before you see the results: exact, or a tolerance with its reason. Don't widen the tolerance to make a difference go away.

## Freeze a baseline

Do this before you edit the code.

1. Choose made-up cases that reach each branch the change could touch: antenna patterns, clutter modes, several receive points, several reliabilities, an empty zone, and blank optional columns.
1. Check that the cases are worth freezing. Most zones must be neither empty nor full, and different settings must give different results. A baseline of all zeros passes everything.
1. Run the unedited commit from a clean clone. Save the results with the commit, release, computer, and SHA-256 of the file. Keep the baseline file with the test, or keep its hash there and say where the file is.
1. After the change, test two paths: a new run, and the new code opening the old Rev folder.
1. Filter the test on another release or computer. Report it as not run, not as passed.

## Find every difference

Copy `scripts/compare_results_rev1.m` to a folder on the MATLAB path. Its tests are in `tests/`.

```matlab
r = compare_results_rev1("Rev10", "Rev11", skip="sha256");   % folders, or any two variables
disp(groupcounts(r, "status"))
disp(r(~ismember(r.status, ["same" "within_tol"]), :))
```

It reads `.mat` and `.csv` files and checks every other file type by its bytes. Know these points:

- `skipped` and `unread` rows aren't passes. List them in the report. For an `unread` Excel or KML file, compare the data it was made from, or read it with `readcell` or `readgeotable`.
- `nan_moved` never passes on tolerance. A NaN on one side only is a failure.
- Tolerance applies only to floating-point values. Integers, indexes, flags, and text must match exactly.
- `isequaln` ignores class: `isequaln({1}, {int8(1)})` is true. The function checks class in every cell.
- Rows are compared by position. If the two sides order their rows differently, sort both by the same key first, and check that the key is unique.

Prove that the check can fail: change one value by `eps` in a copy, and confirm that it's reported.

For two methods with different grids or file names, don't compare folders. Match the points by coordinates or ID, count the points on each side that have no match, and stop if any value is NaN. A table made from half of the points looks normal.

## Compare what matters

Don't stop at the largest dB difference. Report these too:

- Points that change between pass and fail
- Zone area, farthest distance, and the overlap of the two zones
- Number of transmitters turned off
- People, PEAs, and urban areas inside

A match can come from errors that cancel. Compare each stage (path loss, clutter, threshold, points over the limit, outline), not only the last number.

## Find the cause

1. Start at the first stage that differs. Differences after it might be only its effects.
1. List the candidate causes from the code, with file and line.
1. Change one thing at a time, on the saved results if you can, and rerun the comparison.
1. The size of each step depends on the order. Say so under the table, or give the size of each cause both first and last.
1. Call a cause **shown** only when removing it removes the difference. Otherwise, call it **likely**.
1. Report what's left over. Don't assign the remainder to a cause you didn't test.

Common causes in interference-analysis code: rounding a threshold up to a whole dB, a rounded noise constant, base stations over water, a sector antenna treated as all directions, `boundary` with the same shrink factor on different point sets (the factor isn't a distance), a grid spacing that applies only along each radial line, and random draws that moved.

If the runs use random numbers, the same Rev number and seed must give the same draws. If the draws changed on purpose, compare distributions over several seeds, and don't call the results identical.

## Report

```markdown
**Result:** <one sentence: identical, or the largest difference that matters and its cause>

- Old: <repo at commit>. New: <repo at commit>. Release and computer.
- Pass condition: <exact or tolerance, set before the run>

| Quantity | Old | New | Difference |
| Cause | Size | Shown or likely |

**Not compared:** <skipped, unread, and unmatched items, with counts>
**What this doesn't show:** <for example, both sides use the same ITM code, so agreement isn't an independent check of ITM>
```

Commit the comparison code and its result CSV files with the report, so that the numbers can be recomputed. Site results go only in the private repo.
