#!/usr/bin/env python3
"""Print short context for sections or keywords, to verify summaries against the text.

Usage:
  python peek.py <book.txt> --lines 1200 1260 [1500 1530 ...]   # print line ranges (joined, truncated)
  python peek.py <book.txt> --find "keyword" ["keyword2" ...]    # first body occurrence of each keyword with context
Options: --chars N (default 700), --skip N (ignore first N lines, e.g., the table of contents; default 120)
"""
import re, sys
args = sys.argv[1:]
if len(args) < 3: sys.exit(__doc__)
path = args.pop(0)
chars, skip = 700, 120
if '--chars' in args: k = args.index('--chars'); chars = int(args[k+1]); del args[k:k+2]
if '--skip' in args: k = args.index('--skip'); skip = int(args[k+1]); del args[k:k+2]
L = open(path, encoding='utf-8', errors='ignore').read().split('\n')
mode = args.pop(0)
if mode == '--lines':
    nums = list(map(int, args))
    for a, b in zip(nums[::2], nums[1::2]):
        print(f'--{a}-{b}:', ' '.join(x.strip() for x in L[a:b] if x.strip())[:chars], '\n')
elif mode == '--find':
    body = '\n'.join(L[skip:]); offset = len('\n'.join(L[:skip]))
    for k in args:
        m = re.search(re.escape(k), body, re.I)
        if not m: print('##', k, ': NOT FOUND\n'); continue
        i = m.start(); line = body[:i].count('\n') + skip
        print(f'## {k} (line {line}):', ' '.join(body[max(0, i-150):i+chars].split()), '\n')
