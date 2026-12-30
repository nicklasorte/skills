---
name: matlab-code-to-report
description: Use when the user shares a MATLAB entry point (an init_*, wrapper, or run script) and wants to know what the code analyzes, a methodology report written from it, or a draft report checked against it. Traces every called function and saved-file handoff across the repos it uses, separates the configured calculation from inactive branches and cached results, extracts equations, parameters, randomized variables, algorithms, and inputs with file and line citations, then writes report-ready text, or lists the gaps between a draft report and the code and drafts the text to fill them. Use it even when the user only says "what does this sim do," "write up this analysis," "document this code for the report," or "what's missing from my paper." Not for routine syntax help or code repair; use matlab-builtin-first for those.
---

# MATLAB code to report

Explain what an analysis investigates, how it works, what it assumes, and what its evidence supports, with every claim traced to a file and line. Trace before writing. A function inventory or a paraphrase of code comments is not a report.

## Modes

| Mode | The user sends | Deliverable |
| --- | --- | --- |
| Report | A GitHub URL or path to an entry-point `.m` file | Report-ready methodology text, a parameter table, an evidence map, and open items |
| Gap analysis | A draft report (`.docx`, PDF, or text) and the entry-point location | A gap table with exact anchors, report-ready text for each supported fix, and the evidence still needed for the rest |

A location alone means report mode; a draft plus a location means gap mode. Default to a technical spectrum-study audience and the entry file's active configuration unless the user says otherwise. Ask only when an unresolved choice changes the analysis, and keep working on the rest meanwhile.

## Why this works the way it does

Analysis code often spans several repos. An entry point can hold the study parameters inline, save them as `.mat` files, then call into a second repo that loads them back and calls propagation, geometry, and census helpers from a third and fourth. A report written from the entry file alone misses the aggregate and propagation methodology. A report written from a repo listing describes dead code. A report that describes the configured calculation as if it produced a supplied result can be wrong when a cache let the run skip that calculation.

Reports can reach senior decision-makers and regulatory work, so a wrong number is worse than a missing one. When the code doesn't hold an answer, for example a receiver parameter that lives in a `.mat` or `.xlsx` input, say so instead of filling the gap.

## Workflow

### 1. Set the baseline

Clone into the workspace. Record the entry repo, branch, and full commit SHA (`git -C repos/<repo> rev-parse HEAD`); the tracer also records the SHA of every repo it reads. Keep three identifiers distinct: a commit SHA, a file's blob SHA, and the script's simulation revision number (`rev=280`). Treat branch links as discovery inputs and cite pinned commits.

Read the entry repo's `README.md` and any `CLAUDE.md` or implementation report; they often list required repos and explain intent. In gap mode, read the whole draft now (see `references/gap-analysis.md`, step 1).

If the user wants the code commented and a report from it, run `matlab-code-comments` first, commit the comments if the user approves, and trace that commit. New comment lines move the line numbers, so don't mix citations from before and after a comment commit.

### 2. Get the dependencies

Clone what the analysis needs, not every repo:

1. The entry repo.
2. Each repo named in the entry's `addpath` calls (the last folder name, matched case-insensitively) or in its README.
3. Any repo the tracer reports under "Functions in repos not on the path" (step 3). Clone it, add it with `--path`, and rerun.

```bash
git clone -q --depth 1 --filter=blob:limit=2m https://github.com/<owner>/<repo>.git repos/<repo>
```

To let the tracer locate functions that live in repos you haven't put on the path, build a function index from the repos you have cloned:

```bash
python3 scripts/build_index.py repos function-index.tsv
```

Pass it to the tracer with `--index`. The index is optional. A missed search hit doesn't prove a function is absent; check the repo's file list before calling it missing. If a name is missing from every repo you can reach, ask the user whether it lives in a private repo.

Folders that aren't repos, such as local data folders, hold inputs the report can describe but not verify. List them as unavailable inputs.

### 3. Trace calls and data

```bash
python3 scripts/trace_matlab.py repos/<entry_repo>/<entry>.m --repos repos \
    --builtins references/builtins.tsv [--index function-index.tsv] --out trace
```

`--repos` reads the entry's `addpath` calls and sets the effective search order; `addpath` prepends, so the last folder added is searched first. The script writes `trace/trace.md`, `trace/trace.json`, `trace/callgraph.mmd`, and `trace/unresolved.txt`. The trace is a static inventory of reachable code, including inactive branches; it is not a record of what executed.

Classify each name in `unresolved.txt` in a live MATLAB session, when one is available, append the results to your working copy of `references/builtins.tsv`, and rerun:

```matlab
n = {'name1','name2'};  r = matlabroot;
for k = 1:numel(n)
    w = which(n{k});
    if isempty(w), c = "NOTFOUND";
    elseif startsWith(w, r) || startsWith(w, 'built-in')
        t = regexp(w, 'toolbox[/\\]([^/\\]+)', 'tokens', 'once'); c = string(t{1});
    else, c = "USER:" + string(w);
    end
    fprintf('%s\t%s\n', n{k}, c);
end
```

A `USER:` path shows where a function lives on the user's machine, which points to the repo to clone. Without a MATLAB session, record the names as unresolved.

Classify every dependency in one of five terms, and use them in the evidence map:

- **Resolved:** the definition or data source is identified at a specific commit.
- **Candidate:** a matching definition exists, but whether it is the one that ran is uncertain. Every entry under "Candidate definitions with different code" is a candidate. Search order is evidence, not proof: the analyst's local checkout may differ. Don't pick the newest file or the highest revision suffix.
- **External boundary:** a MATLAB built-in or toolbox, compiled or MEX code, or an external service. Record its role and version when known.
- **Unresolved:** no reliable target. Check whether its call site is reachable before reporting it (step 4).
- **Inactive:** present, but not selected by the configuration.

Then work through the rest of `trace.md`:

- **Tagged comments.** The `matlab-code-comments` skill marks report facts with tags such as `EQ:` and `ASSUMPTION:`. The trace lists each one with the code line it describes. Use them as described in step 5. Most code has none, so an empty list doesn't mean that there's nothing to report.
- **Data handoffs through saved files.** A producer saves a file and a consumer loads it. Follow these like calls; they are often the only link between the entry and the stage that does the work.
- **Cache checks.** Each guards a calculation a saved file can replace (step 4).
- **`load()` without variable names** and **dynamic calls** (`feval`, `str2func`, non-literal file names). Static analysis can't see what these bring in. Resolve them by reading the code, or record them as limits.
- **addpath folders not available.** Inputs the report can describe but not verify.

Keep tracing until each reachable project dependency is traced or recorded as a boundary. Don't claim to have traced "all functions" when a boundary remains.

### 4. Separate configuration, branches, caches, and results

Read `references/configuration-and-evidence.md`. Answer its five questions separately, from what the repo implements to which execution produced the reported results.

- **Branches.** Read the entry's configuration block and every flag that selects a branch: the propagation model string, boolean `tf_*` style flags, and which stage scripts the wrapper calls. Commented-out alternatives are not executed cases. A branch that hits `pause` before a call is unreachable in practice. Mark every function reached only through inactive branches as inactive, and leave it out of the report.
- **Caches.** For each cache check that guards a calculation the report describes, name the flag that forces recalculation and its value, and what the cache key encodes. A file-name match doesn't show the settings matched. Label any result whose producing run you can't identify as provenance-unverified.
- **Results.** Base numeric findings only on supplied result artifacts from an identified run. With code alone, write purpose and method and leave findings open.

When the static branch resolution is uncertain and the user has a small case to run, offer a runtime profile (`profile on`, run, `profile info`). Don't run a full simulation, overwrite a cache, or edit code to explain a method.

### 5. Extract facts

Read each in-scope analytic function. `references/fact-checklist.md` lists what to extract from each category of function, the grep patterns that find it, and the boilerplate families to skip.

Record every fact as one row: what it is, its value or form, its units, its provenance (hardcoded, default, override, file input, derived), and `repo/file.m:line`. The `constants` block in `trace.json` holds fixed numbers, text, and flags with their end-of-line comments. It is a starting point, not the answer; parameters also arrive through table columns and `.mat` files. Check values set in two places for agreement.

Verify every equation you'll put in the report, not only every number. When an equation simplifies a physical constant, check the arithmetic: a hardcoded noise constant can differ from the exact value by a tenth of a dB. Report that kind of difference as a finding; don't silently correct it. When a small check settles a question about behavior, such as whether two random draws are independent, run it in MATLAB and report it as a check performed, not as validation of the model.

Use each tagged comment as a lead. Confirm it in the code line, then cite the code line, not the comment:

| Tag | Where the confirmed fact goes |
| --- | --- |
| `EQ:`, `RANDOM:`, `OUTPUT:` | The method section it belongs to |
| `ASSUMPTION:` | The assumptions and limits for that section |
| `SOURCE:` | References, after you check the source itself |
| `BRANCH:`, `CACHE:` | The step 4 review of active settings and saved results |
| `CHECK:`, `TODO:` | Open items, unless you resolve them. Never the report body |

Include a tag from an inactive branch only in the evidence map, marked inactive.

Record conflicts among code, comments, documentation, and the draft. Comments drift: a comment can state one EIRP while the code sets another. Report the code value; don't resolve a conflict by choosing the conclusion you prefer.

`references/example-cases.md` has worked patterns. Recheck any pattern against the current commit before relying on it.

### 6. Write

If a Google developer documentation style skill is available, load it before drafting.

**Voice.** Lead with the purpose or finding, use sentence-case headings, numbered steps for procedures, terms defined on first use, units on every number, American English, and no Latin abbreviations. Keep active voice with the analysis or the model as the subject ("The model calculates...", "The analysis evaluates..."), which fits a third-person technical register. Don't switch to "you."

**Content rules.** Follow the writing rules at the end of `references/report-template.md`: explain the analytical chain, not the code; keep function names out of the main prose; separate method from results; preserve distinctions such as power sums versus envelopes. Implementing a recommendation doesn't demonstrate conformance with it.

**Report mode.** Use `references/report-template.md`. Treat its sections as a menu: adapt to the user's outline and audience, skip what the code doesn't support, and list the skipped sections under open items. Deliver full report-ready paragraphs, not an outline.

**Gap mode.** Follow `references/gap-analysis.md`: one row per gap with an exact anchor, a category, and an action, then complete passages for the gaps the evidence supports. Prose gaps can be filled from code; evidentiary gaps can't. Coordinate related edits to definitions, tables, summaries, and conclusions.

**Citations.** Cite code in footnotes as GitHub permalinks pinned to the full commit SHA, with line anchors, for example `https://github.com/<owner>/<repo>/blob/<full-sha>/<file>.m#L40-L72`. Code links show implementation, not scientific authority; cite the recommendation itself for claims about it.

### 7. Verify

```bash
python3 scripts/check_citations.py draft.md --repos repos
```

The script checks that every cited file and line exists, and that every number in a cited sentence appears in the cited lines. A comment doesn't support a number: the script flags a number that appears only in a comment as `NUMBER_ONLY_IN_COMMENT`. Cite the code line that sets the value, or list the number as an open item. When the sentence reports what a comment says, such as a comment-versus-code conflict, mark it "(comment)". Mark a number you derived, such as an exceedance percentage computed from a percentile, with "(derived)". Fix or remove every other flagged sentence. Then reread each Mismatch and Unsupported row against both the draft and the code one last time; a wrong mismatch claim costs more than a missed gap.

### 8. Deliver

Produce the complete draft, then show the user the gap table or the section list with open questions, and get their go-ahead before building the final document. Don't stop for approval before drafting.

Use the format the user asks for. Without one: markings follow the source. If the draft or the entry carries handling markings, reproduce them and don't publish the report anywhere beyond the user's own files. Without markings, ask which apply.

Don't edit repos, source documents, or the user's draft unless asked; gap-mode edits are recommendations until the user accepts them. Keep to the requested analysis rather than a repo-wide audit.

List the facts you had to work out because the code doesn't state them, such as units, column meanings, sources, and what an output represents. Give the file and line, the fact, and the evidence for each. Offer to add them with `matlab-code-comments`, and wait for the user's approval.

Reply with the file, the count of facts, gaps, and mismatches, and the open questions. Include the Mermaid call graph as an appendix for engineers, not for decision-makers.
