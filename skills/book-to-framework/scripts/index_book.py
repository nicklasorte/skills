#!/usr/bin/env python3
"""Extract a book PDF to text and build a section index with approximate page numbers.

Usage: python index_book.py <book.pdf> <out_dir>
Writes:
  <out_dir>/book.txt        full text (pdftotext)
  <out_dir>/index.md        table of contents block (if found) + detected section headings with line and page
"""
import re, subprocess, sys, pathlib

def page_for(lines, i):
    """Find the printed page number nearest after line i (running header/footer)."""
    for j in range(i, min(i + 400, len(lines))):
        s = lines[j].strip()
        if re.fullmatch(r'\d{1,3}', s):
            return int(s)
        m = re.match(r'^(\d{1,3}) [A-Z][A-Z ]+$', s) or re.match(r'^[A-Z][A-Z ]+ (\d{1,3})$', s)
        if m:
            return int(m.group(1))
    return None

def main(pdf, out):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    txt = out / 'book.txt'
    subprocess.run(['pdftotext', pdf, str(txt)], check=True)
    L = txt.read_text(encoding='utf-8', errors='ignore').split('\n')
    words = sum(len(l.split()) for l in L)
    if words < 1000:
        print('WARNING: little text extracted; the PDF may be scanned. OCR is needed (see pdf-reading skill).')
    # chapter markers
    chap = [(i, l.strip()) for i, l in enumerate(L) if re.match(r'^(CHAPTER|Chapter|PART|Part)\s+\w+', l.strip()) or l.strip() in ('INTRODUCTION', 'Introduction', 'EPILOGUE', 'Epilogue', 'CONCLUSION', 'Conclusion', 'PREFACE', 'Preface')]
    # section headings: short, title-case, no terminal punctuation
    heads = []
    for i, l in enumerate(L):
        s = l.strip()
        if 3 < len(s) < 60 and s[0].isupper() and s[-1] not in '.,;:—-"”!)' and len(s.split()) <= 8:
            w = s.split(); caps = sum(1 for x in w if x[0].isupper() or not x[0].isalpha())
            if caps >= max(2, len(w) - 2) and not re.fullmatch(r'[A-Z0-9 ]+', s):
                heads.append(i)
    with open(out / 'index.md', 'w', encoding='utf-8') as f:
        f.write(f'# Book index\n\nWords: {words}. Lines: {len(L)}.\n\n## Structural markers (line)\n')
        for i, s in chap:
            f.write(f'- {i}: {s}\n')
        f.write('\n## Opening text (look for the table of contents here)\n\n```\n' + '\n'.join(L[:250]) + '\n```\n')
        f.write('\n## Detected section headings (line, approx page, heading)\n\n')
        for i in heads:
            f.write(f'- {i} | p.{page_for(L, i)} | {L[i].strip()}\n')
    print(f'Wrote {txt} ({words} words) and {out/"index.md"} ({len(heads)} candidate headings, {len(chap)} structural markers)')

if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
