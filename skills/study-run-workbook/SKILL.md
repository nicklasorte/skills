---
name: "study-run-workbook"
description: "Sets up a MATLAB study that runs from one Excel workbook and one init script, with every cell checked before the run. Use to start a new study, add or change inputs, or package a run for someone else."
---

# Study run workbook

One Excel workbook holds the inputs, one script runs the study, and one Rev folder holds the results. Someone who doesn't know the code can run it and get the same answer.

Read the repo's `README.md` and `CLAUDE.md` or `AGENTS.md` for its conventions, and load `matlab-builtin-first` for the code. For a new study, use `plan-to-code` to run the build, and use this skill as the design.

## Start from the code that exists

If the project has no pattern of its own, copy the one in the public repo `nicklasorte/matlab_single_entry` instead of writing it again:

| Job | File |
|---|---|
| Input definitions | `ras/src/ras_input_columns_rev1.m` |
| Read and check | `ras/src/read_ras_workbook_rev1.m` |
| Blank or filled workbook | `ras/src/make_ras_template_rev1.m` |
| Build the Rev folder | `ras/src/init_ras_rev_folder_rev1.m` |
| Single script for other people | `init_7ghz_p2p_starter_rev1.m` |

Check for newer revisions first. If the study is part of an existing pipeline, extend that pipeline's own column list. Don't make a second one.

## Define every input once

Write one function, `<study>_input_columns_revN`, that returns a table with one row per input: sheet, name, type, required, default, min, max, unit, help, choices, and what a blank cell means. The reader, the template maker, and the README sheet all use it, so they can't disagree.

- **Names:** Use the names in `cell_sim_data` and the existing wrappers. New `cell_sim_data` columns go at the end, because older code reads columns by position.
- **Units:** Put the unit in the definition and the help text. Say whether a power is a total (dBm) or a density (dBm/MHz), and whether a density counts all devices or only active ones.
- **Defaults:** A study value (EIRP, I/N, height, frequency, noise) has no default. A blank there is an error. Defaults are only for run mechanics.
- **Sources:** Give each study value a source, such as a document and page. Mark a value without one as `TODO`, and list the `TODO` values for the user.
- **Signs:** For a margin, say which direction protects more.

Usual sheets: `README`, `Run` (one value per row), `Locations` (one site per row, with a `run` yes or no column), and, if needed, `Points`, `Patterns`, `Satellites`, or `Selectivity`. A blank site value uses the `Run` value. Keep large files, such as tower lists, in their own file named on `Run`.

## Check the workbook before anything runs

Read with `readcell`, not `readtable`, which turns text it can't read into NaN without a message. `readcell` returns an Excel error such as `#N/A` as a blank, so look for those separately, as the reader above does.

Collect every problem and show them in one error, each with its sheet and cell:

```text
inputs.xlsx has 3 problem(s):
  Run!B6 (tx_height_m): "35 m" isn't a number
  Locations!D2 (latitude): 95 is outside -90 to 90 degrees
  Locations row 3: k1 is repeated
```

Write a test for each of these:

- Text in a number cell, a blank required cell, and a value out of range
- An input name or column that isn't in the definitions (a typo must not become a silent default)
- An input listed twice, and site labels that differ only by upper and lower case
- `#N/A` and other Excel errors
- A row on `Points` whose site isn't on `Locations`
- Inputs that contradict each other, such as a value the chosen mode doesn't use
- No site with `run` set to yes
- A search radius too small for the grid spacing, or a site with no grid point near it

Run every check, for every mode, before the first long step. An input error found after two hours of path loss was knowable at the start.

## Build the Rev folder

- One workbook makes one `Rev<number>` folder. Save a copy of the workbook in it.
- Save a record with the SHA-256 of the workbook and other input files, the code version, and the settings. Write the record last. A folder without one isn't ready.
- Reuse a folder only if everything matches the record. Otherwise stop, say what changed, and ask for a new Rev number.
- If the user reruns a part in the same folder, delete that part's old results and those after it first. An old CSV beside new inputs looks current.
- Take the seed from the Rev number, so that the same Rev number gives the same draws and a new one gives new draws.
- Several servers can start at once. One builds, and the others wait for the record. Test this and `parallel_flag=1` as `matlab-builtin-first` describes.

## Write the init script

Use one script, `init_<study>_revN.m`, with the settings at the top and a comment on each. It must:

1. Name the workbook, the Rev number, the sites to run, the number of workers, and the last part to run.
1. Offer `check_only`, which checks the workbook, prints the size of the job, and stops.
1. Download the code it needs at a stated version, and work without Git or a GitHub account if other people will run it.
1. Continue a stopped run when it's started again with the same inputs.
1. Print where the results are and the total time.

Keep study values in the workbook, not in the script. If a script must hold some, add a test that they equal the pipeline's values.

Order the first runs this way: `check_only`, one site with few iterations, then the full set. Put sites, coordinates, and study values only in the private repo. A public repo gets the code and a made-up example workbook.

## Check before you deliver

1. The template maker writes a filled example, the reader reads it back, and every value matches.
1. Every bad cell in the list above is caught, and the message names the right cell.
1. The example runs from an empty folder to the end, using only the script and the workbook.
1. A second run with the same Rev number gives the same results. Use `matlab-results-compare`.

Give the user the workbook and the init script, then the `TODO` values, the job size from `check_only`, and the test counts.