# Report template

Follows the structure of a spectrum-study working paper. Each section lists the facts from `fact-checklist.md` that feed it. Keep the target paper's equation numbering style: equations in a two-column table with the number on the right.

## Contents

1. Overview
2. Harmful interference calculation
3. Pathloss
4. Clutter
5. FDR
6. Federal system antenna models
7. Coordination zone determination methodology
8. Population impact
9. Input parameters (table)
10. Open items
11. Appendix: code traceability

## 1. Overview

Two or three paragraphs: what the study protects (federal system and band), from what (the non-federal deployment), the method in one sentence each (link budget, Monte Carlo aggregate, I/N criteria, turnoff list, zone search), and what population impact measures.

Feeds: study configuration, receiver rows, deployment source.

## 2. Harmful interference calculation

- Protection criteria table: long-term and short-term I/N and the percentage of time each may be exceeded.
- Threshold equation in the form the code uses.
- Per-transmitter interference equation, each term defined in a "Where:" list, with how each randomized term is drawn.
- Aggregate: linear conversion, sum, and conversion back (one numbered equation each).
- Noise equation in the form the code uses, with every constant.

Feeds: link budget, receiver noise, Monte Carlo.

## 3. Pathloss

Model, mode, and every input value as a list. Include model-specific boilerplate, such as published excerpts on variability, only when the code uses that model and the user's template calls for it.

Feeds: propagation.

## 4. Clutter

Recommendation and section, which links get clutter, the randomization, and the rural rule.

## 5. FDR

Recommendation, transmitter mask, receiver selectivity, frequency separation, and the resulting FDR value used.

## 6. Federal system antenna models

Pattern function, recommendation, parameters, and pointing. For satellite earth stations, how azimuth and elevation are computed toward the satellite.

## 7. Coordination zone determination methodology

Subsections in this order: introduction, overview, treatment of aggregate interference, input parameters, Monte Carlo framework, sector-turnoff algorithm (numbered steps), zone radius determination (initialization, evaluation, decision, convergence).

Feeds: move list, zone search, Monte Carlo.

## 8. Population impact

Census tract method, PEA method, and Urban Area method, each with its inside/outside rule.

## 9. Input parameters

One table, every value with units and its code location:

| Parameter | Value | Units | Source |
| --- | --- | --- | --- |
| Frequency | 7250 | MHz | `<repo>/<entry>.m:<line>` |

## 10. Open items

Everything the code couldn't answer: values in data files that aren't in a repo, missing functions, duplicate functions with differing code, comment-versus-code disagreements that matter, and unresolved `CHECK:` and `TODO:` comments.

## 11. Appendix: code traceability

- Entry point and full commit SHAs of every repo used. A commit SHA is not a file's blob SHA, and neither is the script's simulation revision number (`rev=280`); record all three where they matter.
- An evidence map, one row per material claim:

| Report claim or section | Implementation or source | Configuration or condition | Evidence level and limits |
| --- | --- | --- | --- |
| The threshold uses noise temperature | `<repo>/<entry>.m:<line>` at `<full commit SHA>` | `tf_cust_ant=1` | Static inspection |
| Coordination zone radius is X km | Result file and producing code | Identified run | Supplied result; provenance status |

- In-scope function list with one line each on its role. Group display and file-management helpers in one line.
- The Mermaid call graph of in-scope functions (engineering audiences only).

## Writing rules for every section

- The template is a menu. Adapt to the user's outline, requested section, and audience; skip sections the code doesn't support and list them under open items.
- Explain the analytical chain, not the code line by line. Keep function names, variable names, and local paths out of the main prose unless they mark a meaningful distinction; put them in the evidence map.
- Separate method from results. Write "The model calculates..." for implemented operations and reserve "The analysis found..." for findings backed by an identified run.
- Preserve distinctions the code makes: power versus amplitude, linear versus logarithmic arithmetic, gain versus EIRP, sums versus envelopes, angle and frame conventions, time averages versus percentiles, configured versus observed values.
- Don't assert intent, compliance, consensus, or regulatory effect without a source for it.
