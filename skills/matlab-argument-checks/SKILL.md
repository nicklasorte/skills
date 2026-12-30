---
name: "matlab-argument-checks"
description: "Adds input and output checks to MATLAB functions with arguments blocks, without changing valid results. Use when asked to validate, harden, or error-check a function, or when bad inputs give NaN or a pause."
---

# MATLAB argument checks

Add checks to the inputs and outputs of an existing MATLAB function so that a bad value stops with a clear error at the function boundary. Every call that is valid today must return the same result afterward.

Use `matlab-builtin-first` for general MATLAB rules. This skill governs the checks. The behavior stated here was run in R2025b.

## What MathWorks recommends

- Use an `arguments` block. MathWorks recommends it over `inputParser`.
- Put checks on functions that any code can call. Local and private functions don't need them, and nested functions can't have an `arguments` block.
- Class and size declarations convert the value. Validation functions only test it. To avoid conversion, use validation functions.
- When a function has both blocks, label them `(Input)` and `(Output)`. Input blocks come first, and both come before any code.
- Output checks are optional.

Sources: [Function argument validation](https://mathworks.com/help/matlab/matlab_prog/function-argument-validation-1.html), [Avoid unwanted conversions](https://www.mathworks.com/help/matlab/matlab_prog/avoid-unwanted-class-and-size-conversions.html), [Validation functions](https://www.mathworks.com/help/matlab/matlab_prog/argument-validation-functions.html), [arguments](https://www.mathworks.com/help/matlab/ref/arguments.html).

## Workflow

### 1. Learn the contract

1. Read the whole function: help text, units, branches, `nargin`, `exist`, and `isempty` logic, `NaN` handling, and every `pause` or bare message.
2. Find every caller with `grep` across the repos. Record how many arguments each caller passes, and the class, size, and range of each one, including `NaN`, `[]`, and `missing`.
3. Write one row per argument: name, unit, class, size, range, source of the range, and whether it can be omitted, empty, or `NaN`.

Take each range from the code, the help text, or a cited standard. If there is no source, check only class, size, and finiteness, and mark the range `TODO`. Don't invent a limit.

### 2. Save the baseline

Run the original function before you edit it. Save the outputs for typical calls, each branch, and each caller's pattern, including calls that omit optional arguments. Then run the bad inputs and record what each one does today: error, `NaN`, complex value, or pause.

Before you run a bad input, read the code for two hazards:

- **Unbounded retry loops** such as `while true` or `while(retry==1)` around `load`, `save`, or `cd`. A bad input makes them run forever. Record the behavior from the code instead of running it.
- **Side effects:** saving, deleting, or changing folders. Use a copy in a temporary folder.

Run the trials inside a function file, not as loose commands, so that they don't overwrite variables in the user's workspace. In that function, turn `pause` off and restore it with `onCleanup`:

```matlab
old_state = pause('off');
restore_pause = onCleanup(@() pause(old_state));
```

### 3. Write the checks

- Write the next revision (`_revN`) and leave the original and its callers alone, unless the user asks for an in-place edit.
- List every input in signature order, including `app`. Leave `app` unchecked, because it can be an app handle, `NaN(1)`, or `[]`.
- Give every optional argument a default. Without one, the argument becomes required and calls that omit it fail. Keep the function's `nargin` and `isempty` lines: `nargin` still doesn't count a defaulted argument. `exist('b','var')` is always true once `b` has a default, so replace that test.
- If callers pass `[]` to mean "use the default," the check must accept `[]`.
- Change the calculation only to replace a `pause` or bare message on a bad value with `error('function_name:reason', ...)`. State the value received and the limit.
- Put the unit in a comment beside each argument.

```matlab
function gain = antenna_gain_rev2(app, freq_mhz, phi_deg)
arguments (Input)
    app                                                                                % app handle or NaN(1); not checked
    freq_mhz (1,1) {mustBeNumeric, mustBeReal, mustBeFinite, mustBePositive}           % MHz
    phi_deg {mustBeNumeric, mustBeReal, mustBeVector, mustBeBetween(phi_deg, 0, 180)}  % degrees off axis
end
arguments (Output)
    gain {mustBeNumeric, mustBeReal, mustBeNonNan, mustHaveColumns(gain, 2)}           % [phi deg, gain dBi]
end
```

`(1,1)` is the one size declaration that is safe for any class, because it never changes the shape. For every other size, use a validation function.

Choose the checks by the kind of argument:

| Argument | Checks |
| --- | --- |
| Number | `mustBeNumeric, mustBeReal, mustBeFinite`, then the range |
| Count or index | The number checks, then `mustBeInteger, mustBePositive` |
| True/false flag | `(1,1) {mustBeNumericOrLogical, mustBeMember(tf, [0 1])}`; `mustBeNumeric` rejects `true` |
| Text or option | `mustBeTextScalar`, then `mustBeNonzeroLengthText` or `mustBeMember` |
| Input file or folder | `mustBeTextScalar`, then `mustBeFile` or `mustBeFolder` |
| Cell, struct, or table | `mustBeA(x, 'table')`, then a local validator for the fields it needs |

Don't use `mustBeFile` on a file that the function creates or waits for.

### 4. Add local validators for the rest

Use a local function when no built-in fits: a fixed number of columns, a range that allows `NaN`, or two arguments that must agree. Put it at the end of the file.

```matlab
function mustHaveColumns(x, n)
if ~ismatrix(x) || size(x, 2) ~= n
    error('mustHaveColumns:size', 'Value must have %d columns; its size is %s.', n, join(string(size(x)), 'x'));
end
end

function mustBeLatLonOrNan(p)
mustHaveColumns(p, 2)
mustBeBetween(p(~isnan(p(:,1)), 1), -90, 90)
mustBeBetween(p(~isnan(p(:,2)), 2), -180, 180)
end

function mustBeSameLength(b, a)
if numel(b) ~= numel(a)
    error('mustBeSameLength:size', 'Expected %d elements to match; got %d.', numel(a), numel(b));
end
end
```

- Call them as `points_latlon {mustBeNumeric, mustBeReal, mustBeLatLonOrNan}` and `b {mustBeNumeric, mustBeSameLength(b, a)}`.
- A validator can use arguments declared earlier in the block. It can't index one inside the braces: `mustBeBetween(p(:,1), -90, 90)` makes every call fail. Index inside the local function.
- An output block can't use an input. To compare an output with an input, use `assert` with an identifier at the end of the function body.
- If the original function has no closing `end`, add one before you add local functions. A file that mixes the two styles doesn't run.

### 5. Test

Use the live MATLAB session. Write a test file as `matlab-builtin-first` describes.

1. **A/B test (required):** run the original and the new revision side by side with `ab_compare`, as described in the next section. Any `MISMATCH` or `ERROR LOST` blocks delivery.
2. **Bad inputs:** one `verifyError` for each check. Read the identifier from a run, not from the function name. For example, `mustBeBetween` with scalar bounds raises `MATLAB:validators:mustBeBetweenScalarBounds`.
3. **Errors stay errors:** no input that failed before now returns a value. `ab_compare` reports this as `ERROR LOST`.
4. **Callers:** the exact call pattern from each caller passes, with the same number of arguments.
5. **Lint:** `checkcode` shows no new messages. An unused `app` changes from `INUSD` to `INUSA`; that swap is expected.
6. **Time:** a scalar check costs about a microsecond or less. The cost grows with array size, and `mustBeFile` costs tens of microseconds. Measure it if the function runs inside a large loop.

#### A/B test of the original and the new revision

Build the cases from the baseline in step 2:

- Every caller's pattern, with the same number of arguments.
- A sweep of the valid range that reaches every branch, including the limits of each range.
- `NaN`, `[]`, and omitted arguments wherever the original accepts them.
- Every bad input that is safe to run.

Save this function in a temporary folder and call it with all of the function's outputs, not only the first:

```matlab
results = ab_compare(@my_function_rev1, @my_function_rev2, {{NaN(1), 7125}, {NaN(1), -1}}, 1, 42);
```

```matlab
function results = ab_compare(old_fcn, new_fcn, cases, n_out, seed)
% Run old and new on the same inputs, seed, and empty folder; compare everything.
assert(~isempty(cases), 'ab_compare:noCases', 'Give at least one case.')
old_rng = rng; old_dir = pwd; old_pause = pause('off');
restore = onCleanup(@() cellfun(@feval, {@() rng(old_rng), @() cd(old_dir), @() pause(old_pause)}));
status = strings(numel(cases), 1); detail = status;
for k = 1:numel(cases)
    a = run_one(old_fcn, cases{k}, n_out, seed);
    b = run_one(new_fcn, cases{k}, n_out, seed);
    if a.failed && b.failed
        status(k) = "both error";
    elseif b.failed
        status(k) = "now errors";
    elseif a.failed
        status(k) = "ERROR LOST";
    else
        same = [isequaln(a.out, b.out), isequal(cellfun(@class, a.out, 'UniformOutput', false), cellfun(@class, b.out, 'UniformOutput', false)), ...
            isequaln(a.files, b.files), isequal(a.rng_after, b.rng_after)];
        names = ["values" "class" "files" "random draws"];
        if all(same), status(k) = "same"; else, status(k) = "MISMATCH"; detail(k) = strjoin(names(~same), ', '); end
    end
    if b.failed, detail(k) = b.message; end
end
results = table((1:numel(cases))', status, detail, 'VariableNames', {'case_num', 'status', 'detail'});
end

function r = run_one(fcn, args, n_out, seed) %#ok<INUSD> used inside evalc
r = struct('failed', false, 'message', "", 'out', {cell(1, n_out)}, 'files', {{}}, 'rng_after', []);
work_dir = tempname; mkdir(work_dir); cd(work_dir); rng(seed, 'twister')
try
    [~, r.out{1:n_out}] = evalc('fcn(args{:})');
catch err
    r.failed = true; r.message = string(err.identifier) + ": " + string(err.message);
end
r.rng_after = rng;
listing = dir(fullfile(work_dir, '**', '*')); listing = listing(~[listing.isdir]);
for k = 1:numel(listing)
    file = fullfile(listing(k).folder, listing(k).name);
    if endsWith(file, '.mat'), content = load(file); else, content = fileread(file); end
    r.files(k, :) = {extractAfter(file, strlength(work_dir)), content};
end
end
```

Read the statuses this way:

| Status | Meaning | Action |
| --- | --- | --- |
| `same` | Values, classes, files, and random draws all match | None |
| `now errors` | The original returned a value or paused | Confirm that the input is truly bad, then list it in the report |
| `both error` | Both fail | None |
| `MISMATCH` | A valid result changed | Fix the new revision |
| `ERROR LOST` | A failing input now returns a value | Fix the check |

Before you trust a clean result, plant one small bug in a temporary copy of the new revision and confirm that `ab_compare` reports `MISMATCH`.

Limits:

- Each run starts in its own empty folder, so pass full paths for input files.
- It sees only files written to the current folder. For a function that writes to a fixed path, test a copy that points to a temporary folder.
- `.xlsx`, `.png`, and similar files can hold timestamps, so compare their contents separately.
- `rng` doesn't control random draws on `parfor` workers. Use the function's own seed argument or `RandStream` substreams.

### 6. Report

Lead with the file. Then give the A/B result in one line, such as "100 cases: 82 same, 18 now error, 0 mismatches." Follow it with a table of checks, the test counts, and **calls that returned a value before and now give an error**. The user decides on that last list before any caller moves to the new revision. List suspect physics or logic you saw, but don't fix it.

## Traps

| Trap | What happens | Do this |
| --- | --- | --- |
| `p (:,2)` | A scalar 38.9 becomes `[38.9 38.9]`, and `[]` becomes 0-by-2; outputs do the same | `mustHaveColumns(p, 2)` |
| `x (:,1)` | A row becomes a column | `mustBeColumn` or `mustBeVector` |
| `x double` with text | `'12'` becomes `[49 50]`; `"abc"` becomes `NaN` | Omit the class and use `mustBeNumeric` |
| `x int32` | 1.6 becomes 2, `NaN` becomes 0 | `mustBeInteger` |
| `NaN` marks missing data | `mustBeFinite`, `mustBeInteger`, and every range check reject `NaN` | A local validator that skips `NaN`; say so in the comment |
| Range checks on `[]` | Pass | Add `mustBeNonempty` when empty is invalid |
| `mustBeFinite` on complex | Passes | Add `mustBeReal` |
| `varargin` left out of the block | The function no longer runs | Declare it in an `arguments (Repeating)` block |
| Validator from the docs | `mustBeScalar`, `mustBeVectorOrEmpty`, and `mustBeSorted` aren't in R2025b | Run `which` on each one; use `(1,1)` for a scalar |
| Output declared with a class | The output is converted, which can hide a class change | `mustBeA(y, 'double')` |