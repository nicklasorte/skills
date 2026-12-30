#!/usr/bin/env python3
"""Find names, studies and examples the catalog may have missed.

Scans each chapter's text for frequently mentioned proper nouns and reports those
that don't appear anywhere in the catalog/playbook file.

Usage: python coverage_check.py <book.txt> <catalog.md> <chapter_ranges>
  chapter_ranges: comma-separated name:start-end line ranges, e.g. "intro:100-700,ch1:700-1950"
Options: --min N  minimum mentions to report (default 3)
"""
import re, sys, collections
if len(sys.argv) < 4: sys.exit(__doc__)
book, cat, ranges = sys.argv[1:4]
mn = int(sys.argv[sys.argv.index('--min')+1]) if '--min' in sys.argv else 3
L = open(book, encoding='utf-8', errors='ignore').read().split('\n')
C = open(cat, encoding='utf-8', errors='ignore').read().lower()
STOP = set('''The It He In We They But This And You If Then At What She By When Why So These How One As His Her Our Their For Of To On Or Is Are No Not That There Here Now Who Which With From Do Does Did Can Could Would Should May Might Will Was Were Be Been Let Yet Just Most Many Some Each All Any Such Every Even Still Very Too Also Only Those Them Than Because While After Before Until Where Both Other Another Over Under About Into Out Up Down Off More Less New Old Big Small Good Bad Say Said Says Think Know Make Made Get Got Go Went Come Came See Saw Take Took Give Gave Tell Told Ask Asked Use Used Want Need Try Look Find Found Keep Kept Put Set Call Called Stop Start Note Imagine Consider Suppose Remember Chapter Part Figure Table Notice Today Yes Well Mr Mrs Ms Dr First Second Third Last Next'''.split())
for spec in ranges.split(','):
    name, rng = spec.split(':'); a, b = map(int, rng.split('-'))
    c = collections.Counter()
    for i in range(a, min(b, len(L))):
        for m in re.finditer(r'\b([A-Z][a-z]{2,}(?: [A-Z][a-z]+)?)\b', L[i]):
            w = m.group(1)
            if w.split()[0] in STOP: continue
            c[w] += 1
    missing = [f'{k}({v})' for k, v in c.most_common(300) if v >= mn and k.lower() not in C]
    print(f'{name}: ' + (', '.join(missing[:50]) if missing else '(nothing obvious missing)'))
print('\nFor each candidate: peek at it, then add it to the catalog if it is an example, study, or story, or skip it (places, citations, incidental names).')
