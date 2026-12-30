---
name: matlab-results-to-paper
description: Builds or updates a working paper's tables, figures, and numbers from MATLAB result files, and flags any number that no longer matches. Use to write up results, or after a rerun changes them.
---

# MATLAB results to paper

Every number in the paper comes from a result file, and a script checks the finished file. This skill covers results. For the method section, use `matlab-code-to-report`. Load these with it:

- `docx` to build the Word file
- `google-developer-writing-style` for the text
- `dataviz-resources` or `slide-design` for figures

## Step 1: Collect the results

1. Find the run behind the paper: Rev folder, commit, input workbook, and number of Monte Carlo iterations. Stop if the run didn't finish or if its inputs changed after it ran.
1. Export what the paper needs to small CSV files with one row per site or area, a unique key, and units in the column names. Write them with full precision, and round only in the paper. Put the export script in the repo.
1. Check each CSV before you use it: row count, unique key, no unexpected NaN, and totals that agree with a second file.
1. Put a development run in the paper only if the text calls it one. Results at 100 iterations aren't final results.

## Step 2: Build the paper from the files

1. Write one build script, `build_<paper>_revN`. It reads the CSV files and writes the `.docx`. Don't type a result into the script or edit the finished Word file.
1. Compute words as well as digits: counts, "all," "none," "largest," the site that sets the maximum, and directions such as "higher." These go stale as easily as numbers.
1. Put assertions in the script for facts the text relies on. For example, assert that every area has the same number of channels before writing "in every area."
1. Give each figure and its numbers the same source file. If a figure script loads other data, the figure and the text can disagree.
1. Take inputs (EIRP, I/N, heights, bandwidth) from the run's saved inputs, not from the last version of the paper.
1. Use the header and markings that the user asked for on this paper. If the user hasn't said, ask which markings apply.

If the user edited the Word file by hand, don't rebuild over it. Compare that copy with the last built version, move the edits into the build script, and then rebuild.

## Step 3: Check the finished file

Check the `.docx`, not the build script, because errors can enter during the build. Copy `scripts/check_paper_claims_rev1.m` to a folder on the MATLAB path. Its tests are in `tests/`.

1. Write `claims.csv` beside the build script, with one row for each result that a reader could quote:

   ```text
   id,sentence,file,key_column,key,value_column,stat,scale,decimals
   points,"The analysis covers {} grid points",areas.csv,,,n_points,sum,,0
   site_a,"Site A reaches {} km",zones.csv,site,A,zone_km,value,,1
   share,"{}% of the population",summary.csv,case,all,share,value,100,0
   ```

   `{}` marks the number, and `#` stands for any other number in the sentence. `stat` is `value`, `sum`, `min`, `max`, `median`, or `count`. A blank `key_column` uses every row.

1. Run the check:

   ```matlab
   [r, uncovered] = check_paper_claims_rev1("paper.docx", "claims.csv", "results");
   disp(r(r.status ~= "ok", :))
   ```

   - `stale`: the paper shows another number, in at least one copy of the sentence.
   - `missing`: the sentence isn't in the paper, so nothing was checked. Fix the claim or the paper.

1. Read `uncovered`, the numbers that no claim checks. Dates, band edges, and section numbers are fine. Add a claim for each result in the list.
1. Prove that the check works: change one value in a copy of a CSV file, and confirm that the claim turns `stale`.
1. Render the paper to PDF and look at every page. Check that figures, captions, and table references match.

The script reads body text, tables, footnotes, and endnotes. It doesn't read numbers inside figures, headers, or footers. Check those by eye.

## Step 4: Check what the sentences say

For each result sentence, confirm these points:

- It names the group that the number describes: which sites, which percentile, which mitigation, and which grid.
- A cause is stated only if a run showed it.
- Provisional inputs and sensitivity cases are labeled in the text and in the table headers.
- The limits are in the paper: single entry or aggregate, grid spacing, iterations, and what wasn't modeled.

## After a rerun

1. Run the check on the **old** paper with the **new** result files first. The `stale` rows are the list of what changed.
1. Rebuild as the next `revN`, and keep the old file.
1. Read the sentences around each changed number. A new maximum might belong to a different site.
1. Rerun the check on the new file.

## Deliver

Give the user the paper, then in a few lines: the run and commit it came from, claims checked and their status, the results that changed since the last rev, and anything not checked. Papers with site results stay in the private repo. Ask before you push, unless the repo has a standing push rule.
