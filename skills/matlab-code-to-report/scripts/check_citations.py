#!/usr/bin/env python3
"""Check that code citations in a draft exist and support the numbers beside them.

Usage:
    python check_citations.py DRAFT.md --repos REPOS_DIR

Recognized citations:
    https://github.com/<owner>/<repo>/blob/<ref>/<path>#L10  or  #L10-L20
    <repo>/<path>.m:10   or   <path>.m:10-20      (inline, in backticks or not)
A sentence that uses a footnote marker [^id] inherits the citations in that footnote.

For each cited sentence, every number in the sentence must appear in the cited lines.
Numbers that don't are flagged as NUMBER_NOT_IN_LINES. A derived number (for example
a difference you computed) is fine if the sentence says so; mark it with "(derived)"
to suppress the flag.
Comments don't support a number. A number found only in a comment is flagged as
NUMBER_ONLY_IN_COMMENT. If the sentence reports what a comment says, mark it "(comment)".
Exit status is 1 if any problem is found.
"""
import argparse
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trace_matlab import split_lines  # noqa: E402

URL = re.compile(r"https://github\.com/[^/\s]+/([^/\s]+)/blob/[^/\s]+/([^#\s)]+\.m)#L(\d+)(?:-L(\d+))?")
INLINE = re.compile(r"`?((?:[\w.-]+/)*[\w.-]+\.m):(\d+(?:\s*[-,]\s*\d+)*)`?")
SENTENCE = re.compile(r".+?(?:[.;](?:\[\^[^\]]+\])*(?=\s+[A-Z(\[])|$)")
FOOT_DEF = re.compile(r"^\[\^([^\]]+)\]:\s*(.*)$")
FOOT_REF = re.compile(r"\[\^([^\]]+)\]")
NUM = re.compile(r"(?<![\w.])[-+−]?\d[\d,]*(?:\.\d+)?(?![\w])")
STRIP = [
    re.compile(r"(?:Equation|Eq\.|Section|Table|Figure|Annex|Step|Rev)\s*\d+(?:\.\d+)*", re.I),
    re.compile(r"\b(?:ITU-R\s+)?[A-Z]{1,3}\.\d+(?:-\d+)?\b"),   # P.2108, SM.337-6
    re.compile(r"\b(?:NTIA\s+)?(?:Report|Technote|TN)\s*[\d-]+", re.I),
    re.compile(r"_rev\d+\w*"),
    re.compile(r"\(\d+\)"),                                    # equation numbers
    re.compile(r"\b(?:19|20)\d{2}\b"),                         # years
    re.compile(r"\b\d+(?:st|nd|rd|th)\b"),
]


def cites_in(text):
    out = [(m.group(1), m.group(2), int(m.group(3)), int(m.group(4) or m.group(3))) for m in URL.finditer(text)]
    t2 = URL.sub("", text)
    for m in INLINE.finditer(t2):
        path = m.group(1)
        repo = path.split("/")[0] if "/" in path else None
        for part in re.split(r"\s*,\s*", m.group(2)):
            ends = [int(x) for x in re.split(r"\s*-\s*", part)]
            out.append((repo, path, ends[0], ends[-1]))
    return out


def units(line, header):
    """Yield the text units to check in a line: sentences, or table cells."""
    if line.lstrip().startswith("|"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header and "Code does" in header and len(cells) == len(header):
            yield cells[header.index("Code does")] + " " + " ".join(
                c for h, c in zip(header, cells) if h == "Source")
        elif not set("".join(cells)) <= set("-: "):
            yield line
        return
    for m in SENTENCE.finditer(line):
        yield m.group(0)


def find_file(repos, repo, path):
    cands = []
    if repo:
        cands.append(os.path.join(repos, repo, path))
        if path.startswith(repo + "/"):
            cands.append(os.path.join(repos, path))
    cands.append(os.path.join(repos, path))
    for c in cands:
        if os.path.isfile(c):
            return c
    base = os.path.basename(path)
    for dp, _, fns in os.walk(repos):
        if ".git" in dp:
            continue
        if base in fns:
            return os.path.join(dp, base)
    return None


def norm(n):
    return n.replace(",", "").replace("−", "-").lstrip("+")



def numbers_in(texts):
    found = {norm(x) for t in texts for x in NUM.findall(t)}
    return found | {x.lstrip("-") for x in found}


def supports(n, found):
    v = norm(n)
    if v in found or v.lstrip("-") in found:
        return True
    try:
        fv = float(v)
    except ValueError:
        return False
    return any(abs(fv - float(s)) < 1e-9 for s in found if re.fullmatch(r"-?\d+(\.\d+)?", s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft")
    ap.add_argument("--repos", required=True)
    ap.add_argument("--context", type=int, default=0, help="extra lines around each cited range")
    a = ap.parse_args()
    lines = open(a.draft, encoding="utf-8").read().splitlines()
    foot = {}
    body = []
    for ln in lines:
        m = FOOT_DEF.match(ln)
        if m:
            foot[m.group(1)] = m.group(2)
        else:
            body.append(ln)
    problems, checked = 0, 0
    cache = {}
    header = None
    for ln_no, ln in enumerate(body, start=1):
        if ln.lstrip().startswith("|"):
            if header is None:
                header = [c.strip() for c in ln.strip().strip("|").split("|")]
                continue
        else:
            header = None
        for sent in units(ln, header):
            refs = cites_in(sent)
            for fid in FOOT_REF.findall(sent):
                refs += cites_in(foot.get(fid, ""))
            if not refs:
                continue
            checked += 1
            src = []
            for repo, path, l1, l2 in refs:
                f = find_file(a.repos, repo, path)
                if not f:
                    print(f"MISSING_FILE  line {ln_no}: {path}")
                    problems += 1
                    continue
                if f not in cache:
                    cache[f] = split_lines(open(f, encoding="utf-8", errors="replace").read().splitlines())
                code = cache[f]
                if l1 < 1 or l2 > len(code):
                    print(f"BAD_LINE      line {ln_no}: {path}:{l1}-{l2} (file has {len(code)} lines)")
                    problems += 1
                    continue
                src.append(code[max(0, l1 - 1 - a.context):l2 + a.context])
            if not src or "(derived)" in sent:
                continue
            text = URL.sub("", INLINE.sub("", FOOT_REF.sub("", sent)))
            for pat in STRIP:
                text = pat.sub(" ", text)
            src_nums = numbers_in(c for part in src for c, _ in part)
            comment_nums = numbers_in(c for part in src for _, c in part)
            for n in NUM.findall(text):
                if supports(n, src_nums):
                    continue
                if supports(n, comment_nums):
                    if "(comment)" in sent:
                        continue
                    print(f"NUMBER_ONLY_IN_COMMENT  line {ln_no}: '{n}' is in a comment, not the code | {sent.strip()[:110]}")
                else:
                    print(f"NUMBER_NOT_IN_LINES  line {ln_no}: '{n}' not in cited code | {sent.strip()[:110]}")
                problems += 1
    print(f"checked {checked} cited sentences, {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
