---
name: "public-repo-release"
description: "Use before any push to a public GitHub repo, or when moving a private repo's pin to new public code: runs the privacy scan, tests, push, and pin update in order."
---

# Public repo release

Public code goes out only after a clean scan and passing tests. A private repo then pins the exact commit. Follow the steps in order, and stop at the first failure.

## 1. Confirm the target

1. Check whether the repo is public. Attach it with push access, and then run `gh api repos/OWNER/REPO --jq .visibility`. In cloud sessions, `gh repo view` fails. If you can't tell, treat the repo as public.
1. Read the repo's `CLAUDE.md` for its branch, scan, and data rules. They override this skill.
1. Fetch, and compare the branch with `origin/main`. Another session might have pushed.
1. List every commit and file that the push would publish. Include commit messages, because they become public too.

## 2. Scan for private data

1. If the project has a scanner, use it. The commands below assume a scanner named `tools/privacy_scan.py`, an allowlist, and a workbook of private values. Change them to match the project.
1. Scan everything the push publishes, not only the final files. A push also publishes values that one commit added and a later commit removed, commit messages, and author emails. Write the outgoing history to a scratch folder outside the repo, and scan that folder:

   ```bash
   OUT=$(mktemp -d)
   git fetch origin
   git log -m -p --text --format='commit %H%n%an <%ae>%n%B' \
     origin/main..HEAD > "$OUT/outgoing.txt"
   git log --name-only --format= origin/main..HEAD | sort -u > "$OUT/names.txt"
   python3 -I tools/privacy_scan.py --allow tools/privacy_allowlist.txt WORKBOOK "$OUT"
   ```

   Run `git log` in the public repo and the scanner from the private repo. This scan takes seconds, so it also replaces a full-tree scan that times out. For a new branch or a repo's first push, confirm that the range covers every unpublished commit.
1. List the binary files in the push, because the scanner can't read them:

   ```bash
   git log -m --numstat --format= origin/main..HEAD | awk '$1=="-"{print $3}' | sort -u
   ```

   Open each one (`.mat`, `.xlsx`, `.docx`, images) and check its contents, or leave it out of the push.
1. Read the scanner's `files not searched` count. The scanner exits with 0 even when it skips files, and it skips `.kml` files when it scans a folder tree. A result counts as clean only with 0 hits and 0 files not searched, or with each skipped file checked by hand.
1. If the project has no scanner, search the changed files for the following:
   - Site names, serial numbers, coordinates, and other values from private data
   - Private repo names
   - Personal names, email addresses, and local file paths
   - Credentials, keys, and tokens
1. Require 0 hits. Never add an allowlist entry to clear a hit without the user's approval.
1. If a hit is only in the history, a new commit that deletes the value doesn't fix it. Rebuild the unpushed commits without the value on a new local branch, and scan again. If the value is already on the remote, stop and tell the user.

Never print a matched private value in a public file, a commit message, or a review report. Give the file and line instead.

## 3. Test

1. Run the tests for the changed code, and then the full suite.
1. For MATLAB, also run `checkcode` on the changed files.
1. Compare the test count with the last run. MATLAB can skip a test file that has a syntax error without reporting a failure.
1. Report the counts of passed, failed, and not run. Don't call a skipped test a pass.

## 4. Push

1. If the user already approved this push, or the repo has a standing push-to-main rule, continue. Otherwise, show the commit list, scan result, and test result, and ask once.
1. Fetch again. If the remote moved, bring in the new commits, and repeat the scan and tests.
1. From the cloud shell, run `git -c push.negotiate=true push origin main`. A `push negotiation failed` warning doesn't mean that the push failed.
1. Fetch, and confirm that `origin/main` matches the local commit.

Never force-push or rewrite public history without explicit approval.

## 5. Move the pin

Skip this step if no private repo depends on the public one.

1. Update the pinned commit in the private repo.
1. Confirm that the old commit appears exactly once in the pin file before you replace it.
1. Check that the pinned commit exists on the public remote.
1. Commit and push the private repo.

## 6. Report

Give the following in a few lines:

- Public commit and pin commit
- Scan range (first and last commit), hit count, and files checked by hand
- Test counts
- Anything not checked

Record new decisions and lessons where the project keeps them.