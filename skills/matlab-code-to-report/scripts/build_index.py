#!/usr/bin/env python3
"""Build a function index from cloned repos, for trace_matlab.py --index.

Usage: python3 build_index.py REPOS_DIR OUT.tsv

Writes one line per function name: name<TAB>repo<TAB>repo... for every .m file
found under each top-level folder of REPOS_DIR.
"""
import collections
import os
import sys


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    root, out = sys.argv[1], sys.argv[2]
    idx = collections.defaultdict(set)
    for repo in sorted(os.listdir(root)):
        repo_dir = os.path.join(root, repo)
        if not os.path.isdir(repo_dir):
            continue
        for dirpath, dirnames, filenames in os.walk(repo_dir):
            dirnames[:] = [d for d in dirnames if d != ".git"]
            for f in filenames:
                if f.endswith(".m"):
                    idx[f[:-2]].add(repo)
    with open(out, "w") as fh:
        for name in sorted(idx):
            fh.write(name + "\t" + "\t".join(sorted(idx[name])) + "\n")
    print(f"indexed {len(idx)} function names")


if __name__ == "__main__":
    main()
