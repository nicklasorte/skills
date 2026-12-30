function r = compare_results_rev1(old, new, opts)
%COMPARE_RESULTS_REV1 List every value in two results and say how it differs.
%   r = COMPARE_RESULTS_REV1(old, new) compares two variables, or two folders
%   of result files. Table r has one row per value: where, status, n (values),
%   n_diff, max_abs, and note. Status is one of:
%     same, within_tol, differs, nan_moved, size, class, only_old, only_new,
%     skipped (matches opts.skip), or unread (bytes differ, type not read)
%   The results agree only when every status is same, within_tol, or a
%   skipped row you expected.
%   Name-value options:
%     tol_abs  absolute tolerance, floating-point values only (default 0)
%     skip     text patterns of names to leave out, such as "sha256"
%   Built-ins: isequaln gives only true or false, so this adds where and how much.
arguments
    old
    new
    opts.tol_abs (1, 1) double {mustBeNonnegative} = 0
    opts.skip (1, :) string = strings(1, 0)
end
is_dir = @(x) (ischar(x) || isStringScalar(x)) && isfolder(x);
if is_dir(old) && is_dir(new)
    a = list_files(old);
    b = list_files(new);
    names = reshape(union(a, b), 1, []);
    if isempty(names)
        error("compare_results:Empty", "Neither folder has any files.");
    end
    rows = cell(0, 6);
    for f = names
        if skipped(f, opts)
            rows = [rows; {f, "skipped", 0, 0, 0, ""}]; %#ok<AGROW>
        elseif ~ismember(f, b)
            rows = [rows; {f, "only_old", 0, 0, 0, ""}]; %#ok<AGROW>
        elseif ~ismember(f, a)
            rows = [rows; {f, "only_new", 0, 0, 0, ""}]; %#ok<AGROW>
        else
            rows = [rows; one_file(fullfile(old, f), fullfile(new, f), f, opts)]; %#ok<AGROW>
        end
    end
else
    rows = walk(old, new, "value", opts);
end
r = cell2table(rows, VariableNames=["where", "status", "n", "n_diff", "max_abs", "note"]);
end

function f = list_files(folder)
d = dir(fullfile(folder, "**", "*"));
d = d(~[d.isdir]);
f = strings(0, 1);
if ~isempty(d)
    f = string(fullfile({d.folder}, {d.name}));
    f = extractAfter(f(:), strlength(string(d_root(folder))) + 1);
end
end

function p = d_root(folder)
d = dir(folder);
p = d(1).folder;
end

function tf = skipped(name, opts)
tf = ~isempty(opts.skip) && contains(name, opts.skip);
end

function rows = one_file(a, b, name, opts)
[~, ~, ext] = fileparts(name);
switch lower(ext)
    case ".mat"
        rows = walk(load(a), load(b), name, opts);
    case ".csv"
        % readtable turns text it cannot read into NaN, so read every cell as text
        x = read_cells(a);
        y = read_cells(b);
        if ~isequal(size(x), size(y))
            rows = {name, "size", numel(x), 0, 0, join(string(size(x)), "x") + " to " + join(string(size(y)), "x")};
            return
        end
        p = str2double(x);
        q = str2double(y);
        num = isfinite(p) & isfinite(q);
        text_diff = nnz(~num & ~(x == y | (ismissing(x) & ismissing(y))));
        rows = numbers(p(num), q(num), name, opts);
        rows{3} = numel(x);
        if text_diff > 0
            rows(2:4) = {"differs", numel(x), rows{4} + text_diff};
            rows{6} = text_diff + " cells differ as text, NaN, or Inf";
        end
    otherwise
        fa = dir(a);
        fb = dir(b);
        if fa.bytes == fb.bytes && isequal(read_bytes(a), read_bytes(b))
            rows = {name, "same", 0, 0, 0, "identical bytes"};
        else
            rows = {name, "unread", 0, 0, 0, "bytes differ"};
        end
end
end

function x = read_cells(f)
% Every cell as text, header row included
o = detectImportOptions(f, FileType="text", Delimiter=",");
n = numel(o.VariableNames);
o = delimitedTextImportOptions(NumVariables=n, DataLines=[1 Inf], Delimiter=",", VariableTypes=repmat("string", 1, n));
x = readmatrix(f, o);
end

function b = read_bytes(f)
id = fopen(f, "r");
done = onCleanup(@() fclose(id));
b = fread(id, Inf, "*uint8");
end

function rows = walk(a, b, name, opts)
if skipped(name, opts)
    rows = {name, "skipped", 0, 0, 0, ""};
elseif ~strcmp(class(a), class(b))
    rows = {name, "class", 0, 0, 0, class(a) + " to " + class(b)};
elseif ~isequal(size(a), size(b))
    rows = {name, "size", numel(a), 0, 0, join(string(size(a)), "x") + " to " + join(string(size(b)), "x")};
    if istable(a) || isstruct(a)
        rows = [rows; name_rows(a, b, name)];
    end
elseif isstruct(a) || istable(a)
    rows = name_rows(a, b, name);
    if istable(a)
        both = intersect(a.Properties.VariableNames, b.Properties.VariableNames, "stable");
        for f = string(both)
            rows = [rows; walk(a.(f), b.(f), name + "." + f, opts)]; %#ok<AGROW>
        end
    else
        for f = string(reshape(intersect(fieldnames(a), fieldnames(b), "stable"), 1, []))
            for k = 1:numel(a)
                at = name + "." + f;
                if numel(a) > 1
                    at = name + "(" + k + ")." + f;
                end
                rows = [rows; walk(a(k).(f), b(k).(f), at, opts)]; %#ok<AGROW>
            end
        end
    end
elseif iscell(a)
    rows = cell(0, 6);                      % isequaln({1}, {int8(1)}) is true, so look in every cell
    for k = 1:numel(a)
        sub = walk(a{k}, b{k}, name + "{" + k + "}", opts);
        rows = [rows; sub(string(sub(:, 2)) ~= "same", :)]; %#ok<AGROW>
    end
    if isempty(rows)
        rows = {name, "same", numel(a), 0, 0, ""};
    end
elseif isnumeric(a) || islogical(a)
    rows = numbers(a, b, name, opts);
elseif isequaln(a, b)
    rows = {name, "same", numel(a), 0, 0, ""};
else
    rows = {name, "differs", numel(a), NaN, 0, class(a)};
end
end

function rows = name_rows(a, b, name)
if istable(a)
    p = string(a.Properties.VariableNames);
    q = string(b.Properties.VariableNames);
else
    p = string(reshape(fieldnames(a), 1, []));
    q = string(reshape(fieldnames(b), 1, []));
end
rows = cell(0, 6);
for f = setdiff(p, q, "stable")
    rows = [rows; {name + "." + f, "only_old", 0, 0, 0, ""}]; %#ok<AGROW>
end
for f = setdiff(q, p, "stable")
    rows = [rows; {name + "." + f, "only_new", 0, 0, 0, ""}]; %#ok<AGROW>
end
end

function rows = numbers(a, b, name, opts)
n = numel(a);
if isequaln(a, b)
    rows = {name, "same", n, 0, 0, ""};
    return
end
a = full(a(:));
b = full(b(:));
moved = nnz(isnan(a) ~= isnan(b));
differ = ~(a == b | (isnan(a) & isnan(b)));
gap = abs(double(a) - double(b));
gap(~differ) = 0;                       % Inf - Inf is NaN
top = max([0; gap(~isnan(gap))]);
status = "differs";
if moved > 0
    status = "nan_moved";
elseif isfloat(a) && top <= opts.tol_abs
    status = "within_tol";
end
note = "";
if moved > 0
    note = moved + " NaN on one side only";
end
rows = {name, status, n, nnz(differ), top, note};
end
