---
name: "mac-matlab-runner"
description: "Use when running MATLAB tests, simulations, or long jobs on the user's Mac through the remote device tools: batch and poll, avoid timeouts and hangs, and leave other sessions' jobs alone."
---

# Mac MATLAB runner

This skill covers how to run MATLAB on the user's Mac. It was tested with R2025b. For what code to write, use `matlab-builtin-first`.

## Connect

1. Load the MATLAB and `device_bash` tools in one tool search.
1. Two MATLAB servers might be listed: `mcp__remote-devices__matlab__*` and `mcp__remote-devices__MATLAB__*`. Try the lowercase one first. If it returns nothing, try the other.
1. Check the shared session before real work. Look for running jobs, an open pool, and warnings that another session turned off:

   ```matlab
   disp(version); c = parcluster;
   for j = findJob(c, 'State', 'running')', fprintf('running: %d %s\n', j.ID, j.Name); end
   fprintf('pool open: %d\n', ~isempty(gcp('nocreate')));
   w = warning('query', 'all'); fprintf('warnings: %s\n', w(1).state);
   ```

   If warnings are off, the session hides problems. Turn them on for your own runs.
1. `device_bash` runs in a Linux VM. It sees connected folders under `$HOME/mnt/`, but it can't run macOS programs or MATLAB.

## Choose how to run

| Expected time | Method |
|---|---|
| Under 60 seconds | Direct `evaluate_matlab_code` call |
| 1 to 15 minutes | `batch` job, then short polling calls |
| Longer, or too costly to lose | `nohup matlab -batch` with output to a log file |

A `batch` job dies if the MATLAB session that started it restarts, and a timed-out call can restart it. A `nohup` process survives. A `batch` job also runs its main process on one thread, so serial code can run much slower than in the interactive session.

A call that runs longer than about 120 to 140 seconds loses its reply and can block the session.

Start a job:

```matlab
j = batch(parcluster, @my_job, 1, {inputFolder}, ...
    'AutoAddClientPath', false, 'AutoAttachFiles', false, ...
    'AdditionalPaths', {codeFolder});
fprintf('job %d\n', j.ID)
```

Keep `AutoAttachFiles` off. When it's on, MATLAB copies a function to the worker without the folders that the function expects beside it. If a job stays queued, an open pool might be blocking it. Close the pool only if you opened it.

Poll it, with each wait under 115 seconds:

```matlab
j = findJob(parcluster, 'ID', jobId);
wait(j, 'finished', 110);
disp(j.State)
e = [j.Tasks.Error];
if ~isempty(e)
    fprintf('JOB FAILED: %s\n', e(1).message)
elseif strcmp(j.State, 'finished')
    out = fetchOutputs(j);
end
```

Always check `Tasks.Error`. A job whose code raised an error still reports the state `finished`. Use `diary(j)` to see what the job printed.

Start a process that outlasts the session:

```matlab
cmd = sprintf(['nohup "%s" -batch "cd(''%s''); my_run; disp(''RUN COMPLETE'')" ' ...
    '> "%s" 2>&1 & echo $!'], fullfile(matlabroot, 'bin', 'matlab'), codeFolder, logFile);
[~, pid] = system(cmd);
```

Save the process ID, and poll with `fileread(logFile)`. Treat the run as done only when the log shows `RUN COMPLETE`. A log that stops growing isn't a finished run.

Before a long run, do one short trial of the same configuration. For large runs, work in blocks and save each block, so that a crash loses one block instead of the run.

## Avoid known failures

- **Stale code:** After files change, run `rehash` and `clear functions`. Otherwise, MATLAB might run the old version from memory. Open pool workers need the same step, through `parfevalOnAll`.
- **Git:** Don't run git through `system()` in MATLAB, because the pager can hang the session. Use `gitrepo` or `device_bash`.
- **Warnings:** `warning("off","all")` carries over between calls. Restore it with `warning("on","all")`.
- **Memory:** Estimate array sizes before running old or unguarded code. Run it in a batch job, not in the shared session.
- **Deletion:** Deleting in connected folders is blocked by default. Use new scratch folder names.
- **Leftover paths:** Scratch folders stay on the MATLAB path and can shadow the real code. Run `which -all` on the function under test, and `rmpath` your scratch folders when you finish.
- **Skipped tests:** A syntax error can keep a test file from loading, and `runtests` might not report a failure. Compare the number of tests with the number you expect.
- **Working copies:** Test in a fresh clone. The user's own checkout might have uncommitted changes.
- **Temporary files:** macOS clears `/private/tmp` on restart. Keep anything worth saving in a repo.

## Share the Mac

- Note the ID of each job you start. Never cancel or kill a job or process you didn't start.
- Keep pools small when another session is running jobs. MATLAB calls from different sessions wait for each other, so a slow reply might be another session's work.
- Delete your own finished jobs with `delete(j)` after you read their results. MATLAB stores every job until someone deletes it.
- Work in your own clone or scratch folder, not in a checkout that another session uses.

## Recover

1. If a call gets no reply, don't rerun it. Check whether the job or its output file exists.
1. If the session is blocked, use the other MATLAB server to find your own process.
1. If the Mac doesn't answer after one retry, say that it might be asleep or offline, and continue with work that doesn't need it.

## Report

State the commit tested, the counts of passed, failed, and not run, and any job still running with its ID.