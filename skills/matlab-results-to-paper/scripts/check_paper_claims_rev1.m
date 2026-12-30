function [r, uncovered] = check_paper_claims_rev1(paper, claims_file, root)
%CHECK_PAPER_CLAIMS_REV1 Check each number in a finished paper against its result file.
%   [r, uncovered] = CHECK_PAPER_CLAIMS_REV1(paper, claims_file, root) reads
%   the finished .docx, .md, or .txt file and a CSV of claims. Each claim is a
%   sentence from the paper with {} where the number goes, and the cell that
%   the number comes from. Another number in the sentence is written as #.
%   Claims columns: id, sentence, file (CSV, relative to root), key_column,
%   key, value_column, stat (value, sum, min, max, median, or count), scale,
%   decimals. A blank key_column uses every row.
%   Table r has id, status, paper, results, source, and copies. Status is ok,
%   stale (the paper has another number), or missing (sentence not found).
%   Table uncovered lists each number in the paper that no claim checks.
%   Built-ins: unzip and regexp, because extractFileText needs Text Analytics Toolbox.
arguments
    paper (1, 1) string {mustBeFile}
    claims_file (1, 1) string {mustBeFile}
    root (1, 1) string {mustBeFolder} = pwd
end
o = detectImportOptions(claims_file, Delimiter=",", TextType="string", VariableNamingRule="preserve");
o = setvartype(o, "string");
c = readtable(claims_file, o);
need = ["id", "sentence", "file", "key_column", "key", "value_column", "stat", "scale", "decimals"];
if ~all(ismember(need, c.Properties.VariableNames))
    error("paper_claims:Columns", "Claims file has no column %s.", strjoin(setdiff(need, c.Properties.VariableNames), ", "));
end
c = fillmissing(c, "constant", "");
if numel(unique(c.id)) < height(c)
    error("paper_claims:Id", "Each claim needs its own id.");
end
text = paper_text(paper);
number = "-?\d{1,3}(?:,\d{3})+(?:\.\d+)?(?!\d)|-?\d+(?:\.\d+)?";
covered = false(1, strlength(text));
n = height(c);
r = table(c.id, strings(n, 1), strings(n, 1), strings(n, 1), strings(n, 1), zeros(n, 1), ...
    VariableNames=["id", "status", "paper", "results", "source", "copies"]);
for k = 1:n
    s = squeeze_text(c.sentence(k));
    if count(s, "{}") ~= 1
        error("paper_claims:Sentence", "Claim %s needs one {} in its sentence.", c.id(k));
    end
    want = result_value(c(k, :), root);
    r.results(k) = want;
    r.source(k) = c.file(k) + " " + c.key(k) + " " + c.value_column(k);
    p = string(regexptranslate("escape", s));
    p = replace(p, "#", "(?:" + number + ")");
    p = replace(p, "\{\}", "(" + number + ")");
    p = "(?<![\d.,])" + p + "(?![\d]|[.,]\d)";
    [tok, at] = regexp(text, p, "tokens", "tokenExtents");
    r.copies(k) = numel(tok);
    if isempty(tok)
        r.status(k) = "missing";
        continue
    end
    shown = strings(1, numel(tok));
    for j = 1:numel(tok)
        shown(j) = tok{j}(1);
        covered(at{j}(1, 1):at{j}(1, 2)) = true;
    end
    r.paper(k) = strjoin(unique(shown, "stable"), " / ");
    r.status(k) = "stale";
    if all(erase(shown, ",") == want)
        r.status(k) = "ok";
    end
end
[m, first, last] = regexp(text, "(?<![\w.,-])(?:" + number + ")(?![\w]|[.,]\d)", "match", "start", "end");
left = arrayfun(@(i) ~all(covered(first(i):last(i))), 1:numel(first));
near = strings(nnz(left), 1);
i = 0;
for j = find(left)
    i = i + 1;
    near(i) = extractBetween(text, max(1, first(j) - 40), min(strlength(text), last(j) + 25));
end
uncovered = table(reshape(string(m(left)), [], 1), near, VariableNames=["number", "context"]);
end

function v = result_value(c, root)
f = fullfile(root, c.file);
if ~isfile(f)
    error("paper_claims:File", "Claim %s: no file %s.", c.id, f);
end
o = detectImportOptions(f, Delimiter=",", VariableNamingRule="preserve");
o = setvartype(o, "string");
t = readtable(f, o);
if c.key_column ~= ""
    t = t(t.(c.key_column) == c.key, :);
end
stat = c.stat;
if stat == ""
    stat = "value";
end
if height(t) == 0 || (stat == "value" && height(t) ~= 1)
    error("paper_claims:Rows", "Claim %s matches %d rows.", c.id, height(t));
end
x = height(t);
if stat ~= "count"
    x = str2double(t.(c.value_column));
    if any(~isfinite(x))
        error("paper_claims:Value", "Claim %s: a value is not a finite number.", c.id);
    end
    switch stat
        case "value"
        case {"sum", "min", "max", "median"}
            fcn = str2func(stat);
            x = fcn(x);
        otherwise
            error("paper_claims:Stat", "Claim %s: unknown stat %s.", c.id, stat);
    end
end
scale = str2double(c.scale);
if c.scale == ""
    scale = 1;
end
d = str2double(c.decimals);
if c.decimals == ""
    d = 0;
end
v = string(sprintf("%.*f", d, round(x * scale, d)));   % display rounding, half away from zero
if str2double(v) == 0
    v = erase(v, "-");
end
end

function s = squeeze_text(s)
s = replace(s, [char(160), string(char(8239))], " ");
s = replace(s, string(char(8722)), "-");
s = strip(regexprep(s, "\s+", " "));
end

function s = paper_text(paper)
[~, ~, ext] = fileparts(paper);
switch lower(ext)
    case {".md", ".txt"}
        s = string(fileread(paper, Encoding="UTF-8"));
    case ".docx"
        folder = string(tempname);
        unzip(paper, folder);
        done = onCleanup(@() rmdir(folder, "s"));
        s = "";
        for part = ["document.xml", "footnotes.xml", "endnotes.xml"]
            f = fullfile(folder, "word", part);
            if isfile(f)
                x = string(fileread(f, Encoding="UTF-8"));
                x = regexprep(x, "<mc:Fallback>.*?</mc:Fallback>|<w:delText[^>]*>.*?</w:delText>|<w:instrText[^>]*>.*?</w:instrText>", "");
                x = regexprep(x, "</w:p>|<w:tab/>|<w:br[^>]*/>", " ");
                x = regexprep(x, "<[^>]+>", "");
                s = s + " " + replace(x, ["&lt;", "&gt;", "&quot;", "&amp;"], ["<", ">", """", "&"]);
            end
        end
    otherwise
        error("paper_claims:Type", "Cannot read %s files.", ext);
end
s = squeeze_text(s);
end
