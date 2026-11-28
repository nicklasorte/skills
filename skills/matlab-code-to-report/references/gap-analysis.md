# Gap analysis

Compare a draft report with the code facts, then draft text to close each gap that the evidence supports.

## 1. Read the whole draft

Read the draft with the `docx` or `pdf-reading` skill, including appendices, tables, figure captions, assumptions, and conclusions. Process long drafts by section and keep a compact map. Extract:

- Headings, in order, and the exact text of each paragraph's first and last sentence (these become anchors).
- Every equation with its number, every numeric value with units, and the sentence it sits in.
- Every methodological claim: what is randomized and how, which statistic is compared, which algorithm runs, which inputs are used.
- Every finding or conclusion, and what result it rests on.
- Placeholders, such as "[Placeholder Table]".
- Code citations already present.

Check the whole draft before calling something missing; it may be covered in another section.

## 2. Classify each gap

| Type | Meaning | Fill from code? | Priority |
| --- | --- | --- | --- |
| Mismatch | The draft states a value, form, or method that differs from the code for this configuration. | Yes | 1 |
| Unsupported conclusion | A finding or protection claim with no result behind it, or a claim beyond what the evidence level supports. | No; state what's needed | 1 |
| Missing explanation | The code does something material the draft doesn't describe. | Yes | 2 |
| Placeholder | The draft marks a section as unfinished. | When the code holds the answer | 2 |
| Obsolete version | The draft describes an earlier revision of a function or setting. | Yes, after confirming which revision ran | 2 |
| Missing results or analysis | A section needs a run, sensitivity case, or calculation that doesn't exist. | No; state what's needed | 3 |
| Missing validation | The draft implies testing or validation that wasn't done, or omits limits the code imposes. | Limits yes; validation no | 3 |
| Unresolved dependency | The answer depends on a missing function, private repo, or data file not in a repo. | No; list the input | 3 |

Prose gaps can be filled from code. Evidentiary gaps can't: a wording change can't create a Monte Carlo result, a measurement, or a validated criterion. Never fill one with invented values or placeholders dressed as findings.

A mathematically equivalent form, such as adding a loss to the threshold instead of subtracting it from the interference, is not a mismatch. Note it only when the two forms side by side would confuse a reader.

Rank by consequence for the analysis or the decision it supports, not by a severity score.

## 3. Gap table

One row per gap:

| # | Type | Anchor | Draft says | Code does | Source | Action |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Missing explanation | Harmful interference calculation, after "assigned an independent randomized value." | Each variable gets an independent value | Independent within an iteration; adjacent iterations share draws | `<repo>/<seed_function>.m:<line range>` | Insert one sentence; see text 1 |

- **Anchor:** the section plus the exact original sentence the edit follows or replaces. Anchor to the original text even if earlier insertions would renumber things.
- **Action:** insert, replace, delete, cross-reference, or no change.

## 4. Text for each gap

For each row with a supported fix, write the complete passage as it should appear:

- Match the draft's voice, terms, symbols, and equation numbering. Reuse the draft's variable names (`EIRPBaseStation`, `ClutterLoss`) rather than the code's.
- Footnote each code-derived statement with a permalink pinned to the full commit SHA.
- Keep reviewer notes, reasoning, and open questions outside the passage.
- Coordinate related edits: if a change affects a definition, table, caption, summary, or conclusion elsewhere, list those edits too.

For rows that need evidence instead of prose, write what is needed and who can supply it.

Recommended edits are not implemented edits. Don't change the report's technical or policy position to agree with uncertain code.

## 5. Check

Run `scripts/check_citations.py` on the drafted text. Then reread each Mismatch and Unsupported row against both the draft sentence and the code line; downgrade any that turn out to be equivalent forms or covered elsewhere.
