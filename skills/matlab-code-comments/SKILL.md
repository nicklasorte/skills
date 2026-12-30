---
name: "matlab-code-comments"
description: "Use to add, improve, or audit comments and help text in MATLAB code without changing what it does. For \"comment this code,\" \"add help text,\" making a repo easier for AI to read, or to get code ready for matlab-code-to-report."
---

# MATLAB code comments

Add comments that explain what the code can't say for itself: purpose, units, sources, assumptions, and reasons. Change no executable code, and prove it with the check in step 5.

The comments have three readers: an engineer who opens the file, an AI that works in the repo, and the `matlab-code-to-report` skill, which traces the code to write a methodology report.

## Scope

- Comment the files the user names. If they name a repo or an entry point, list the files you plan to comment, start with the functions that hold analysis, and skip plumbing (progress bars, file retries, status files).
- If the user asks for an audit, change nothing. Return a table: file and line, problem, suggested comment.
- When a comment would only patch over unclear code, such as a misleading variable name, suggest the code change in the reply. Don't make it.

## Writing style

If the `google-developer-writing-style` skill is available, load it before you write, and follow it. If the user asks for STE or simplified technical English, load `ste100-writing` instead, in STE-inspired mode. Use one style in a file. The tags, the help layout, and units in parentheses stay as shown in both styles.

In both styles:

- Write in the present tense and active voice, with 25 words or fewer in a sentence.
- Use one term for one thing. Match the variable name's term.
- Spell out an abbreviation at first use in the file, except common units.
- Put a unit on every physical quantity: dBm, dBm/MHz, dB, dBi, km, m, MHz, deg, percent.
- Use ASCII characters only. Write `deg`, `+/-`, and `-`, not symbols or long dashes.
- Keep lines to 120 characters or fewer.

## Workflow

### 1. Read before you write

1. Read the whole file, its callers, and the functions it calls. A variable's meaning and units often appear only in the caller.
1. For each fact you plan to write, find the line that supports it. If nothing supports it, write a `TODO:` comment.
1. Keep a copy of the original in a separate folder, under the same file name. The check needs it.
1. Search for hardcoded line numbers in progress or error text: `grep -nE "['\"].*[Ll]ine:? ?[0-9]+" file.m`. Some developers use them to debug compiled apps. Ignore commented-out lines, and compare each number with its actual line.
   - If most numbers match, an inserted line breaks them. Use only end-of-line comments above the last matching message, and put new comment lines below it. Ask the user before you add help text, because the messages need new numbers too.
   - If most numbers are already wrong, comment the file normally. Tell the user that they were already out of date, with two examples. Don't change them, because they are code.

### 2. Write the help text

Place it directly below the `function` line, before any `arguments` block. End it with a blank line that has no `%`, so that `help` stops there. For a script, place it at the top of the file.

Use this layout, and leave out sections that don't apply:

```matlab
%FUNCTION_NAME_REV1 One sentence that says what the function computes.
%   The purpose in the analysis and the method, in two to four sentences.
%
%   Inputs:
%     name   meaning (unit), size or shape, valid range
%
%   Output:
%     name   what it represents (unit), size, and what it is not
%
%   Method:  the governing equation, with each term named
%   Random:  what is drawn, its distribution, independence, and the seed
%   Files:   what it reads, writes, or caches, and what the cache name encodes
%   Sources: the recommendation, rule, or dataset, with edition and section
%   Limits:  where the method or model stops being valid
%
%   Example:
%     y = function_name_rev1(x);
%
%   See also caller_rev1, helper_rev1
```

For an output, say which statistic it is: a power sum, a maximum, a percentile, or a probability. A percentile of the maximum and a maximum of percentiles are different results.

Give each local function a one-line description. Include an example only if you ran it or copied it from a working call.

### 3. Write the inline comments

Put a comment on the line above the code it explains, at the same indentation. Put a short comment at the end of the line when it describes one constant.

**Constants:** Always use an end-of-line comment with the meaning, unit, and source. The report skill's tracer copies that comment into the `constants` block of `trace.json` for a fixed number, text value, or flag. It doesn't copy a comment from the line above, and it skips calculated values. Comment those the same way, because the report writer reads the line.

```matlab
in_ratio = -6;  % Protection criterion, interference-to-noise ratio (dB). TODO: source not stated in this repo
```

**Tags:** Start a comment with a tag when it holds a fact the report needs. The report skill's tracer lists every tagged comment with its code line, so keep the tag names exact.

| Tag | Use it for |
| --- | --- |
| `EQ:` | An equation as the code computes it, with units and named terms |
| `ASSUMPTION:` | A modeling choice or simplification that affects the result |
| `RANDOM:` | A random draw: distribution, independence, seed |
| `BRANCH:` | What a flag or model string selects, and its value in this file |
| `CACHE:` | A saved file that can replace a calculation, and the flag that forces a new one |
| `OUTPUT:` | What a result represents at the point where it is formed |
| `SOURCE:` | The standard, rule, dataset, or copied code behind a block |
| `CHECK:` | A possible error or a conflict between a comment and the code |
| `TODO:` | A missing source, unit, or reason |

Don't tag ordinary comments. To list the tags in a file, run this command:

```bash
grep -nE '%.*(^|[^A-Za-z])(EQ|ASSUMPTION|RANDOM|BRANCH|CACHE|OUTPUT|SOURCE|CHECK|TODO):' file.m
```

**Comment these:**

- The reason for a choice, especially code that looks redundant, odd, or wrong but is deliberate.
- Conversions between dB and linear power, and between bandwidths.
- Index offsets, sort orders, and column numbers in a matrix or cell array.
- How the code treats `NaN`, `-Inf`, empty input, and values outside the range.
- A bug fix: what failed, and which test covers it.
- Shared-folder and `parfor` steps where the order matters.
- Facts that the code can't show, as listed in "Help AI readers."

**Don't comment these:**

- What the code already says. `% Loop over base stations` above `for bs_idx = 1:num_bs` adds nothing.
- Author names, dates, and change history. Git holds them.
- Distant code that can change without this file changing.
- Performance numbers without the machine, data size, and release.

Most blocks need one comment or none. If a comment runs past about four lines, move it to the help text.

### 4. Handle comments that already exist

- Keep the author's comments, `%%%%` banners, and commented-out code. Remove or restyle them only if the user asks. Rewording a first help line that no longer describes the function is fine; report it. You can append a unit or source to an end-of-line comment if you keep the author's words. The check lists each original under `comments_removed`.
- Never remove, move, or change a pragma, such as `%#ok<NASGU>` or `%#codegen`.
- When a comment disagrees with the code, the code is what runs. Leave the old comment, add a `CHECK:` comment beside it, and report it. Don't guess which one the author meant.
- If you find a possible bug, add a `CHECK:` comment and report it with its effect. Confirm it with a small run when you can. Don't fix it.

### 5. Prove that only comments changed

Write this function to a temporary folder on the computer that runs MATLAB, then run it on the original and the commented file:

```matlab
function r = check_comment_only_rev2(before_file, after_file)
%CHECK_COMMENT_ONLY_REV2 Confirm that two versions of a file differ only in comments.
%   Keep the two files in different folders under the same file name.
arguments
    before_file (1,1) string {mustBeFile}
    after_file (1,1) string {mustBeFile}
end
a = read_parts(before_file);
b = read_parts(after_file);
r.code_same = isequal(a.code, b.code);
r.pragmas_same = isequal(a.pragmas, b.pragmas);
r.line_endings_same = isequal(a.eol, b.eol);
r.no_new_non_ascii = isempty(more_often(b.non_ascii, a.non_ascii));
r.no_new_lint = isempty(more_often(b.lint, a.lint));
r.comments_removed = more_often(a.comments, b.comments);
checks = ["code_same", "pragmas_same", "line_endings_same", "no_new_non_ascii", "no_new_lint"];
failed = checks(~arrayfun(@(k) r.(k), checks));
if ~isempty(failed)
    error("checkCommentOnly:Changed", "%s: failed %s.", after_file, strjoin(failed, ", "));
end
end

function p = read_parts(f)
t = mtree(char(f), "-file", "-comments");
if any(string(kinds(t)) == "ERR")
    error("checkCommentOnly:Parse", "%s does not parse.", f);
end
p.code = string(tree2str(mtree(char(f), "-file")));
c = mtfind(t, "Kind", "COMMENT");
p.comments = reshape(strip(string(strings(c))), [], 1);
raw = fileread(f);
rows = splitlines(string(raw));
at = reshape(lineno(c), [], 1);
at = at(contains(p.comments, "%#"));
code_line = lineno(t);
code_line = code_line(~ismember(string(kinds(t)), ["COMMENT", "BLKCOM", "ETC"]));
p.pragmas = strings(numel(at), 1);
for k = 1:numel(at)
    % Record the code before the pragma, the pragma, and its place among the code nodes.
    row = char(rows(at(k)));
    found = regexp(row, '%#(ok\>\s*(<[^>]*>)?|(?!ok\>).*)', 'match');
    p.pragmas(k) = strip(extractBefore(row, "%#")) + "|" + strip(strjoin(string(found), "|")) ...
        + "|" + nnz(code_line < at(k));
end
n_crlf = count(raw, sprintf("\r\n"));
n_lf = count(raw, newline);
p.eol = [n_crlf > n_lf - n_crlf, min(n_crlf, n_lf - n_crlf)];
p.non_ascii = string(num2cell(raw(raw > 127)));
m = checkcode(f, "-id", "-struct");
p.lint = string({m.id});
end

function extra = more_often(x, y)
u = unique(x(:));
extra = u(arrayfun(@(k) nnz(x == k) > nnz(y == k), u));
end
```

The function uses `mtree`, which MathWorks doesn't document. In R2025b, it passed 105 comment-only edits on 35 real files and caught 68 of 68 planted changes. It doesn't check whether the file ends with a newline, and it rejects a note added after a pragma other than `%#ok`. In another release, plant a few changes and confirm that it still catches them.

Then do the following:

1. Read `comments_removed`. Each entry must be a change you made on purpose.
1. Run `help("<full path to the commented file>")` and confirm that it shows your text and ends where you intended. If the file has a comment block above the `function` line, `help` shows that block instead. Report it.
1. Reread each new comment against its line of code: units, signs, column numbers, and equations. The check can't tell whether a comment is true.
1. If the function runs on a small input, run both versions with the same seed and confirm equal output. Run them in a temporary folder, because some functions write files to the current folder.

Many files use Windows line endings (CRLF). Write them back the same way. If MATLAB isn't reachable, deliver the file as unchecked and say so.

### 6. Deliver

- Keep the file name. A comment-only change doesn't need a new `_revN`.
- Put comment changes in their own commit, with no code changes. Commit or push only when the user asks.
- For a public repo, use only facts from public or cleared material. Don't copy values from private data files, private repos, or local paths into comments.
- Reply with the file, the check result, and every `CHECK:` and `TODO:` with its line number.

## Help AI readers

An AI can already follow calls, equations, and seeds from the code. Accurate comments that repeat them save it little, and a wrong comment misleads it, because it tends to trust comments. So write fewer comments, and make each one carry a fact that isn't in the code.

**Add these, because no reader can work them out:**

- The reference bandwidth of a power: total (dBm) or density (dBm/MHz).
- The value and source of an input that's loaded from a file outside the repo, if it's cleared for the repo. Otherwise, name the file and say what it holds.
- A function or data file that the code needs but the repo doesn't have, and where it lives.
- Which revision is current. Write `Superseded by name_revN` in the help text of an old file only after the user confirms it. A higher number doesn't prove it.
- A rule that must not be broken, with its reason: `% Don't reorder these draws. Saved baselines depend on the order.`

Ask the user for these facts in one short list. Don't guess them.

**Keep them true:**

- When code changes, update or delete each comment that describes it in the same commit.
- Before a file is reused as a new revision, check its comments first. Copied comments are the ones most likely to be wrong.

**Don't add these to help an AI:**

- A generated list of files or an overview of the repo. In a small test on a 306-file MATLAB repo, AI readers with a generated function index gave the same correct answers as readers without it, and used about 10% more tokens.
- Comments on every line, or a separate tag set for AI. The tags above already work with a text search.

If the repo has no `CLAUDE.md` or `AGENTS.md`, offer a short one, 20 lines or fewer, that holds only what the code can't show: the current entry point, how to run the tests, where the data lives, and rules that aren't obvious. The user confirms each line.

## How the report skill uses the comments

A comment is a pointer, not evidence. The report must still cite the code line and the original source. Write each tagged comment so that a reader can confirm it from the code beside it. An equation in a comment must match the code, including rounded constants. If a rounded constant differs from the exact value, add a `CHECK:` comment with both numbers.

## Basis for these rules

- [Testing the effect of code documentation on LLM code understanding](https://arxiv.org/html/2404.03114) and [CodeCrash](https://arxiv.org/pdf/2504.14119): accurate comments gave no significant gain in understanding, and wrong or misleading ones caused large losses.
- [Evaluating AGENTS.md](https://arxiv.org/html/2602.11988v1): repository overviews didn't help agents find files sooner, and context files raised cost. The authors recommend only minimal, human-written requirements.

- MathWorks, [MATLAB Coding Guidelines](https://github.com/mathworks/MATLAB-Coding-Guidelines): help text before the `arguments` block, comments just before the code, matching indentation, and 120-character lines. This skill keeps the common `%NAME` first line, which departs from the guideline's space after `%`.
- MathWorks, [Add Help for Your Program](https://www.mathworks.com/help/matlab/matlab_prog/add-help-for-your-program.html): first help line, `See also` line, and the blank line that ends help text.
- Stack Overflow Blog, [Best practices for writing code comments](https://stackoverflow.blog/2021/12/23/best-practices-for-writing-code-comments): don't repeat the code, explain odd code, link sources, and record bug fixes.
- [Taxonomy of inline code comment smells](https://link.springer.com/content/pdf/10.1007/s10664-023-10425-5.pdf), Empirical Software Engineering: comments that restate the code were the most common problem, about 30% of 2,447 comments.
- [Code comment inconsistency and bugs](https://arxiv.org/abs/2409.10781v1): changes that left comments out of step with code were about 1.5 times more likely to lead to a bug.