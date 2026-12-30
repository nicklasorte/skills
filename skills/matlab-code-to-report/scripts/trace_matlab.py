#!/usr/bin/env python3
"""Trace the static call graph of a MATLAB entry point across one or more repos.

Usage:
    python trace_matlab.py ENTRY.m --path REPO_OR_DIR [--path ...] --out OUTDIR
        [--builtins builtins.txt] [--skip PATTERN ...]

--path order is the MATLAB search order: the first match wins, as with addpath.
Each --path is indexed recursively, except for .git folders.

Outputs in OUTDIR:
    trace.json        nodes, edges, call-site lines, data files, constants
    trace.md          readable summary: call tree, externals, unresolved, data files
    callgraph.mmd     Mermaid graph of repo functions
    unresolved.txt    names to classify with MATLAB `which` (one per line)

Static analysis limits, reported in trace.md:
    - Calls built from strings (feval, str2func, eval with non-literal args).
    - Variables created by load() without explicit names look like calls.
    - Branches are not evaluated; calls in dead branches are still traced.
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict

KEYWORDS = {
    "if", "else", "elseif", "end", "for", "while", "switch", "case", "otherwise",
    "function", "return", "break", "continue", "try", "catch", "global",
    "persistent", "parfor", "spmd", "classdef", "properties", "methods",
    "events", "enumeration", "arguments", "true", "false", "unwind_protect",
}
IDENT = re.compile(r"(?<![\w.])([A-Za-z]\w*)")
DATA_EXT = re.compile(r"""['"]([^'"\n]+\.(?:mat|xlsx|xls|csv|txt|json|kml|shp|tif|tiff|dt[012]|png))['"]""", re.I)
NUM_ASSIGN = re.compile(r"^\s*([A-Za-z]\w*)\s*=\s*([-+]?[\d.]+(?:[eE][-+]?\d+)?|\[[^\]]*\]|horzcat\([^)]*\)|[-+]?[\d.]+\s*[:]\s*[\d.]+(?:\s*:\s*[\d.]+)?)\s*;?\s*(%.*)?$")
# Fixed settings that NUM_ASSIGN skips: text, true or false, number arithmetic, and struct, cell, or indexed targets.
SET_ASSIGN = re.compile(r"""^\s*([A-Za-z]\w*(?:\.\w+|\{[^}]*\}|\([^)=]*\))*)\s*=\s*('(?:[^']|'')*'|"(?:[^"]|"")*"|true|false|\[[^\]]*\]|[-+*/^().\deE\s]*\d[-+*/^().\deE\s]*?)\s*;?\s*(%.*)?$""")
DYNAMIC = re.compile(r"\b(feval|str2func|eval|evalin|cellfun|arrayfun)\s*\(\s*(@?)(['\"]?)([A-Za-z]\w*)?")


def strip_code(line):
    """Return (code, comment) with string literals blanked and the comment split off."""
    out = []
    i, n = 0, len(line)
    prev = ""
    while i < n:
        ch = line[i]
        if ch == "%":
            return "".join(out), line[i:]
        if ch == '"':
            j = i + 1
            while j < n:
                if line[j] == '"' and j + 1 < n and line[j + 1] == '"':
                    j += 2
                    continue
                if line[j] == '"':
                    break
                j += 1
            out.append('""')
            i = j + 1
            prev = '"'
            continue
        if ch == "'":
            # Transpose if it follows an operand.
            if prev and (prev.isalnum() or prev in "_)]}.'\""):
                out.append(ch)
                i += 1
                prev = ch
                continue
            j = i + 1
            while j < n:
                if line[j] == "'" and j + 1 < n and line[j + 1] == "'":
                    j += 2
                    continue
                if line[j] == "'":
                    break
                j += 1
            out.append("''")
            i = j + 1
            prev = "'"
            continue
        out.append(ch)
        if not ch.isspace():
            prev = ch
        i += 1
    return "".join(out), ""



# Tags that the matlab-code-comments skill writes. Keep the two lists the same.
TAGS = ("EQ", "ASSUMPTION", "RANDOM", "BRANCH", "CACHE", "OUTPUT", "SOURCE", "CHECK", "TODO")
TAG = re.compile(r"(?<![A-Za-z])(" + "|".join(TAGS) + r"):\s*")


def split_lines(physical):
    """Return one (code, comment) pair per physical line, with string literals kept in the code.

    Block comments and the text after a "..." continuation count as comments.
    """
    out, in_block = [], False
    for line in physical:
        s = line.strip()
        if not in_block and s == "%{":
            in_block = True
            out.append(("", ""))
            continue
        if in_block:
            in_block = s != "%}"
            out.append(("", s if in_block else ""))
            continue
        comment = strip_code(line)[1]
        code = line[:len(line) - len(comment)]
        for m in re.finditer(r"\.\.\.", code):
            if strip_code(code[:m.start()] + "%")[1] == "%":  # the dots are outside a string
                comment = code[m.end():] + comment
                code = code[:m.end()]
                break
        out.append((code, comment.strip().lstrip("%").strip()))
    return out


def find_tags(physical):
    """List tagged comments. A tag continues over the untagged comment lines directly below it."""
    pairs = split_lines(physical)
    found = []
    for i, (code, comment) in enumerate(pairs):
        tags = list(TAG.finditer(comment))
        if not tags:
            continue
        # Drop a leading tag from the text. Keep a tag that comes later, because the words before it matter.
        text = comment[tags[0].end():] if tags[0].start() == 0 else comment
        code_line = i + 1
        if not code.strip():
            j = i + 1
            while j < len(pairs) and not pairs[j][0].strip():
                nxt = pairs[j][1]
                if not nxt or TAG.search(nxt):
                    break
                text += " " + nxt
                j += 1
            while j < len(pairs) and not pairs[j][0].strip():
                j += 1
            code_line = j + 1 if j < len(pairs) else None
        for tag in dict.fromkeys(t.group(1) for t in tags):
            found.append({"tag": tag, "text": text.strip(), "line": i + 1, "code_line": code_line})
    return found


def parse_file(path):
    """Split a .m file into function blocks with assigned variables and identifier uses."""
    with open(path, encoding="utf-8", errors="replace") as f:
        physical = f.read().splitlines()
    # Join "..." continuations onto the first physical line; keep line numbers.
    raw = []
    buf, start = None, 0
    for i, ln in enumerate(physical):
        code_part, _ = strip_code(ln)
        cont = code_part.rstrip().endswith("...")
        piece = code_part.rstrip()[:-3] if cont else ln
        if buf is None:
            buf, start = piece, i
        else:
            buf += " " + piece.strip()
        if not cont:
            raw.append(buf)
            raw.extend([""] * (i - start))
            buf = None
    if buf is not None:
        raw.append(buf)
    blocks = []  # each: name, start, sig_vars, assigned, uses[(ident, line, followed_by_paren)]
    cur = None
    in_block_comment = False
    script_name = os.path.splitext(os.path.basename(path))[0]
    data_refs, dynamic, constants, loads = [], [], [], []
    saves_io, loads_io, cache_checks = [], [], []

    def new_block(name, line_no, sig_vars):
        return {"name": name, "start": line_no, "sig_vars": set(sig_vars),
                "assigned": set(), "uses": []}

    for idx, line in enumerate(raw, start=1):
        s = line.strip()
        if s in ("%{", "%{ ") or s.startswith("%{") and s.rstrip() == "%{":
            in_block_comment = True
            continue
        if in_block_comment:
            if s.startswith("%}"):
                in_block_comment = False
            continue
        for m in DATA_EXT.finditer(line.split("%")[0] if "%" in line else line):
            data_refs.append({"file": m.group(1), "line": idx})
        code, comment = strip_code(line)
        if not code.strip():
            continue
        fm = re.match(r"^\s*function\s+(?:(\[[^\]]*\]|\w+)\s*=\s*)?([A-Za-z]\w*)\s*(?:\(([^)]*)\))?", code)
        if fm:
            outs = re.findall(r"\w+", fm.group(1) or "")
            ins = re.findall(r"\w+", fm.group(3) or "")
            cur = new_block(fm.group(2), idx, outs + ins + ["varargin", "varargout", "nargin", "nargout"])
            blocks.append(cur)
            continue
        if cur is None:
            cur = new_block(script_name, 1, [])
            cur["script"] = True
            blocks.append(cur)
        # Assignments: x = ..., [a,b,~] = ..., for k = ..., global a b
        am = re.match(r"^\s*(\[[^\]]*\]|[A-Za-z]\w*)\s*(?:\([^=]*\)|\{[^=]*\}|\.[\w.]+)?\s*=(?!=)", code)
        if am:
            cur["assigned"].update(re.findall(r"[A-Za-z]\w*", am.group(1)))
        fl = re.match(r"^\s*(?:par)?for\s*\(?\s*([A-Za-z]\w*)\s*=", code)
        if fl:
            cur["assigned"].add(fl.group(1))
        gm = re.match(r"^\s*(?:global|persistent)\s+(.*)", code)
        if gm:
            cur["assigned"].update(re.findall(r"[A-Za-z]\w*", gm.group(1)))
        # load('file.mat','v1','v2') creates v1, v2.
        for lm in re.finditer(r"\bload\s*\(([^)]*)\)", line.split("%")[0]):
            parts = [p.strip() for p in lm.group(1).split(",")]
            names = [p.strip("'\"") for p in parts[1:] if re.fullmatch(r"""['"][A-Za-z]\w*['"]""", p)]
            if names:
                cur["assigned"].update(names)
            elif not am:  # S = load(...) assigns a struct; bare load(...) creates hidden variables
                loads.append({"line": idx, "args": lm.group(1).strip(), "block": cur["name"]})
        # Data interfaces: save/load with a literal file name connect producers and consumers
        # that never call each other. Non-literal names are recorded as dynamic.
        for io_m in re.finditer(r"\b(save|load|matfile)\s*\(([^)]*)\)", code_for_io(line)):
            kind, args = io_m.group(1), [p.strip() for p in io_m.group(2).split(",")]
            first = args[0] if args else ""
            lit = re.fullmatch(r"""['"]([^'"]+)['"]""", first)
            entry = {"file": lit.group(1) if lit else None, "expr": first, "line": idx,
                     "vars": [p.strip("'\"") for p in args[1:] if re.fullmatch(r"""['"][A-Za-z]\w*['"]""", p)],
                     "block": cur["name"]}
            (saves_io if kind == "save" else loads_io).append(entry)
        # Cache checks: a saved result can bypass the calculation it stands for.
        if re.search(r"\b(persistent_var_exist\w*|isfile|exist)\s*\(", code) and re.search(r"\.mat|filename|file_name", line, re.I):
            cache_checks.append({"line": idx, "code": line.strip()[:160], "block": cur["name"]})
        for dm in DYNAMIC.finditer(line.split("%")[0]):
            fn, at, quote, target = dm.groups()
            if fn in ("cellfun", "arrayfun") and not at:
                continue
            dynamic.append({"via": fn, "target": target if (at or quote) else None,
                            "line": idx, "literal": bool(at or quote)})
        nm = NUM_ASSIGN.match(line) or SET_ASSIGN.match(line)
        if nm and cur is not None:
            constants.append({"name": nm.group(1), "value": nm.group(2).strip(),
                              "comment": (nm.group(3) or "").lstrip("%").strip(),
                              "line": idx, "block": cur["name"]})
        for m in IDENT.finditer(code):
            name = m.group(1)
            if name in KEYWORDS:
                continue
            rest = code[m.end():]
            paren = bool(re.match(r"\s*\(", rest))
            # Command syntax: first token on the line, followed by a word, no operator.
            cmd = m.start() == len(code) - len(code.lstrip()) and bool(re.match(r"\s+[A-Za-z'\-]", rest)) and "=" not in code
            cur["uses"].append((name, idx, paren or cmd))
        for m in re.finditer(r"@([A-Za-z]\w*)", code):
            cur["uses"].append((m.group(1), idx, True))
    return {"blocks": blocks, "data_refs": data_refs, "dynamic": dynamic,
            "constants": constants, "loads": loads, "lines": len(raw),
            "saves_io": saves_io, "loads_io": loads_io, "cache_checks": cache_checks,
            "comment_tags": find_tags(physical)}


def code_for_io(line):
    """Line with the comment removed but string literals kept, for save/load parsing."""
    out, q = [], None
    for i, ch in enumerate(line):
        if q:
            out.append(ch)
            if ch == q:
                q = None
            continue
        if ch == "%":
            break
        if ch in "'\"" and not (out and (out[-1].isalnum() or out[-1] in "_)]}.'")):
            q = ch
        out.append(ch)
    return "".join(out)


def paths_from_addpath(entry, repos_dir):
    """Map the entry's addpath() calls to cloned repos, in effective MATLAB order.

    addpath prepends unless '-end' is given, so the last folder added is searched
    first. Returns (ordered_dirs, unmatched_folder_names).
    """
    clones = {d.lower(): os.path.join(repos_dir, d) for d in os.listdir(repos_dir)
              if os.path.isdir(os.path.join(repos_dir, d))}
    entry_dir = os.path.dirname(entry)
    added, unmatched = [], []
    with open(entry, encoding="utf-8", errors="replace") as f:
        for ln in f:
            code = ln.split("%")[0]
            m = re.search(r"\baddpath\s*\((.*)\)", code)
            if not m:
                continue
            arg = m.group(1)
            at_end = "-end" in arg
            target = None
            lit = re.search(r"""['"]([^'"]+)['"]""", arg)
            ff = re.search(r"fullfile\s*\(\s*\w+\s*,\s*['\"]([^'\"]+)['\"]", arg)
            if ff:
                target = os.path.join(entry_dir, ff.group(1))
                name = ff.group(1)
            elif lit:
                name = re.split(r"[\\/]", lit.group(1).rstrip("\\/"))[-1]
                target = clones.get(name.lower())
            else:
                continue  # addpath(folder_variable): the entry folder itself
            if target and os.path.isdir(target):
                added.append((target, at_end))
            else:
                unmatched.append(name)
    front = [t for t, e in added if not e][::-1]
    back = [t for t, e in added if e]
    seen, ordered = set(), []
    for t in front + back:
        if t not in seen:
            seen.add(t)
            ordered.append(t)
    return ordered, unmatched


def build_index(paths):
    index = defaultdict(list)  # name -> [file, ...] in path order
    roots, seen = [], set()
    for p in paths:
        p = os.path.abspath(p)
        if p not in roots:
            roots.append(p)
        for dirpath, dirnames, filenames in os.walk(p):
            dirnames[:] = sorted(d for d in dirnames if d != ".git")
            for fn in sorted(filenames):
                full = os.path.realpath(os.path.join(dirpath, fn))
                if (fn.endswith(".m") or fn.endswith(".p")) and full not in seen:
                    seen.add(full)
                    index[os.path.splitext(fn)[0]].append(os.path.join(dirpath, fn))
    # Report repos by their top-level clone, not a subfolder such as matlab/.
    roots = [r for r in roots if not any(r != o and r.startswith(o + os.sep) for o in roots)]
    return index, roots


def repo_of(path, roots):
    for r in roots:
        if path.startswith(r + os.sep) or path == r:
            return os.path.basename(r)
    return "?"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entry")
    ap.add_argument("--path", action="append", default=[])
    ap.add_argument("--out", required=True)
    ap.add_argument("--builtins", help="file of known MATLAB/toolbox names, one per line, optional 'name<TAB>toolbox'")
    ap.add_argument("--skip", action="append", default=[], help="regex of function names to not descend into")
    ap.add_argument("--repos", help="folder holding cloned repos; reads the entry's addpath calls to set path order")
    ap.add_argument("--index", help="function-index.tsv (name<TAB>repo...) to locate unresolved names in repos not on the path")
    a = ap.parse_args()

    entry = os.path.abspath(a.entry)
    missing_path_dirs = []
    if a.repos:
        auto, missing_path_dirs = paths_from_addpath(entry, a.repos)
        a.path = auto + a.path
    paths = [os.path.dirname(entry)] + a.path
    index, roots = build_index(paths)
    builtins = {}
    if a.builtins and os.path.exists(a.builtins):
        with open(a.builtins) as f:
            for ln in f:
                parts = ln.rstrip("\n").split("\t")
                if parts[0]:
                    builtins[parts[0]] = parts[1] if len(parts) > 1 else "MATLAB"
    skip = [re.compile(s) for s in a.skip]

    parsed = {}
    nodes = {}
    edges = defaultdict(list)  # (caller, callee) -> lines
    externals = defaultdict(lambda: defaultdict(list))  # name -> caller -> lines
    shadowed = {}
    queue = [entry]
    seen_files = set()

    def node_id(fn_path, fname):
        return fname if os.path.splitext(os.path.basename(fn_path))[0] == fname else f"{os.path.splitext(os.path.basename(fn_path))[0]}>{fname}"

    while queue:
        path = queue.pop(0)
        if path in seen_files:
            continue
        seen_files.add(path)
        info = parse_file(path)
        parsed[path] = info
        local_names = {b["name"] for b in info["blocks"]}
        for b in info["blocks"]:
            nid = node_id(path, b["name"])
            nodes[nid] = {"name": b["name"], "file": os.path.relpath(path, os.path.dirname(roots[0])),
                          "repo": repo_of(path, roots), "line": b["start"],
                          "kind": "script" if b.get("script") else ("local" if nid != b["name"] else "function")}
            variables = b["sig_vars"] | b["assigned"]
            for name, line, call_like in b["uses"]:
                if name in variables or name == b["name"]:
                    continue
                if name in local_names:
                    edges[(nid, node_id(path, name))].append(line)
                elif name in index:
                    target = index[name][0]
                    if len(index[name]) > 1:
                        shadowed[name] = [os.path.relpath(p, os.path.dirname(roots[0])) for p in index[name]]
                    edges[(nid, name)].append(line)
                    if not any(s.search(name) for s in skip):
                        queue.append(target)
                    else:
                        nodes.setdefault(name, {"name": name, "file": os.path.relpath(target, os.path.dirname(roots[0])),
                                                "repo": repo_of(target, roots), "line": 1, "kind": "skipped"})
                elif call_like:
                    externals[name][nid].append(line)

    # Classify externals.
    fn_index = {}
    if a.index and os.path.exists(a.index):
        with open(a.index) as f:
            for ln in f:
                parts = ln.rstrip("\n").split("\t")
                fn_index[parts[0]] = parts[1:]
    ext_out = {}
    for name, callers in externals.items():
        kind = builtins.get(name)
        cls = ("builtin:" + kind) if kind else ("in-other-repo" if name in fn_index else "unresolved")
        ext_out[name] = {"class": cls, "callers": {c: sorted(set(v)) for c, v in callers.items()}}
        if cls == "in-other-repo":
            ext_out[name]["repos"] = fn_index[name]

    data_files = []
    for path, info in parsed.items():
        rel = os.path.relpath(path, os.path.dirname(roots[0]))
        for d in info["data_refs"]:
            base = os.path.basename(d["file"].replace("\\", "/"))
            found = [os.path.relpath(os.path.join(dp, base), os.path.dirname(roots[0]))
                     for r in roots for dp, _, fns in os.walk(r) if base in fns and ".git" not in dp]
            data_files.append({"file": d["file"], "in": rel, "line": d["line"], "found": found[:3]})

    result = {
        "entry": os.path.relpath(entry, os.path.dirname(roots[0])),
        "search_path": [os.path.basename(r) for r in roots],
        "addpath_not_available": missing_path_dirs,
        "shadowed_differing": [],
        "nodes": nodes,
        "edges": [{"from": k[0], "to": k[1], "lines": sorted(set(v))} for k, v in edges.items()],
        "externals": ext_out,
        "shadowed": shadowed,
        "data_files": data_files,
        "dynamic_calls": {os.path.relpath(p, os.path.dirname(roots[0])): i["dynamic"] for p, i in parsed.items() if i["dynamic"]},
        "unnamed_loads": {os.path.relpath(p, os.path.dirname(roots[0])): i["loads"] for p, i in parsed.items() if i["loads"]},
        "constants": {os.path.relpath(p, os.path.dirname(roots[0])): i["constants"] for p, i in parsed.items() if i["constants"]},
        "file_lines": {os.path.relpath(p, os.path.dirname(roots[0])): i["lines"] for p, i in parsed.items()},
    }
    base = os.path.dirname(roots[0])

    # Producer/consumer interfaces through saved files.
    iface = defaultdict(lambda: {"producers": [], "consumers": []})
    dyn_io = []
    for path, info in parsed.items():
        rel = os.path.relpath(path, base)
        for kind, items in (("producers", info["saves_io"]), ("consumers", info["loads_io"])):
            for it in items:
                if it["file"]:
                    iface[os.path.basename(it["file"].replace("\\", "/"))][kind].append(
                        {"at": f"{rel}:{it['line']}", "vars": it["vars"]})
                else:
                    dyn_io.append({"at": f"{rel}:{it['line']}", "op": kind[:-1], "expr": it["expr"]})
    result["data_interfaces"] = dict(sorted(iface.items()))
    result["dynamic_file_io"] = dyn_io
    result["cache_checks"] = {os.path.relpath(p, base): i["cache_checks"] for p, i in parsed.items() if i["cache_checks"]}
    result["comment_tags"] = {os.path.relpath(p, base): i["comment_tags"] for p, i in parsed.items() if i["comment_tags"]}
    shas = {}
    for r in roots:
        try:
            import subprocess
            shas[os.path.basename(r)] = subprocess.run(["git", "-C", r, "rev-parse", "HEAD"], capture_output=True,
                                                       text=True, check=True).stdout.strip()
        except Exception:
            shas[os.path.basename(r)] = None
    result["commits"] = shas

    def code_hash(rel):
        with open(os.path.join(base, rel), encoding="utf-8", errors="replace") as fh:
            t = re.sub(r"%.*", "", fh.read())
        return re.sub(r"\s+", "", t)

    for name, files in shadowed.items():
        if len({code_hash(p) for p in files}) > 1:
            result["shadowed_differing"].append({"name": name, "used": files[0], "others": files[1:]})

    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "trace.json"), "w") as f:
        json.dump(result, f, indent=1)
    with open(os.path.join(a.out, "unresolved.txt"), "w") as f:
        f.write("\n".join(sorted(n for n, v in ext_out.items() if v["class"] == "unresolved")) + "\n")
    write_md(result, a.out)
    write_mermaid(result, a.out)
    print(f"files={len(parsed)} functions={len(nodes)} edges={len(result['edges'])} "
          f"externals={len(ext_out)} unresolved={sum(v['class']=='unresolved' for v in ext_out.values())} "
          f"shadowed={len(shadowed)} data_refs={len(data_files)}")


def write_md(r, out):
    children = defaultdict(list)
    for e in r["edges"]:
        children[e["from"]].append((e["to"], e["lines"]))
    entry_name = os.path.splitext(os.path.basename(r["entry"]))[0]
    lines = [f"# Call trace: `{r['entry']}`", "",
             f"Search path (first match wins): {', '.join(r['search_path'])}", "",
             "Commits traced: " + ", ".join(f"{k} `{v or 'unknown'}`" for k, v in r.get("commits", {}).items()), "",
             "This is a static inventory of reachable code, including inactive branches. It is not a record of what executed.", ""]
    by_repo = defaultdict(int)
    for n in r["nodes"].values():
        by_repo[n["repo"]] += 1
    lines += ["## Functions by repo", "", "| Repo | Functions |", "| --- | --- |"]
    lines += [f"| {k} | {v} |" for k, v in sorted(by_repo.items(), key=lambda x: -x[1])]
    lines += ["", "## Call tree", "", "`*` = already expanded above. Numbers are call-site lines in the caller.", "", "```"]
    seen = set()

    def walk(nid, depth):
        n = r["nodes"].get(nid, {})
        for child, lns in sorted(children.get(nid, []), key=lambda x: x[1][0]):
            cn = r["nodes"].get(child, {})
            mark = "*" if child in seen else ""
            lines.append(f"{'  ' * depth}{child}{mark}  [{cn.get('repo','?')}]  L{','.join(map(str, lns[:5]))}")
            if child not in seen:
                seen.add(child)
                walk(child, depth + 1)

    seen.add(entry_name)
    lines.append(entry_name)
    walk(entry_name, 1)
    lines += ["```", ""]
    tb = defaultdict(list)
    for name, v in r["externals"].items():
        tb[v["class"]].append(name)
    lines += ["## External calls", ""]
    for cls in sorted(tb):
        if cls in ("in-other-repo", "unresolved"):
            continue
        lines.append(f"- **{cls}** ({len(tb[cls])}): " + ", ".join(f"`{x}`" for x in sorted(tb[cls])))
    lines.append("")
    if tb.get("in-other-repo"):
        lines += ["## Functions in repos not on the path", "",
                  "Clone the repo and add it with `--path`, then rerun.", "",
                  "| Function | Defined in | Called from |", "| --- | --- | --- |"]
        for x in sorted(tb["in-other-repo"]):
            v = r["externals"][x]
            lines.append(f"| `{x}` | {', '.join(v['repos'])} | " + "; ".join(f"{c} L{','.join(map(str, l))}" for c, l in v["callers"].items()) + " |")
        lines.append("")
    if tb.get("unresolved"):
        lines += ["## Unresolved names", "",
                  "Not a MATLAB built-in (if classified) and not in any indexed repo: a missing function, a private repo, or a variable the tracer misread.", "",
                  "| Name | Called from |", "| --- | --- |"]
        for x in sorted(tb["unresolved"]):
            lines.append(f"| `{x}` | " + "; ".join(f"{c} L{','.join(map(str, l))}" for c, l in r["externals"][x]["callers"].items()) + " |")
        lines.append("")
    if r["addpath_not_available"]:
        lines += ["## addpath folders not available", "",
                  "The entry adds these folders, but no clone matches. Functions or data from them are missing from this trace.", ""]
        lines += [f"- `{x}`" for x in r["addpath_not_available"]]
        lines.append("")
    if r.get("comment_tags"):
        lines += ["## Tagged comments", "",
                  "These are leads, not evidence. Confirm each one in the code line before you use it.", "",
                  "| Tag | Comment | Comment at | Code line |", "| --- | --- | --- | --- |"]
        rows = [(TAGS.index(t["tag"]), f, t) for f, ts in r["comment_tags"].items() for t in ts]
        for _, f, t in sorted(rows, key=lambda x: (x[0], x[1], x[2]["line"])):
            text = t["text"].replace("|", "\\|")
            lines.append(f"| {t['tag']} | {text} | {f}:{t['line']} | {t['code_line'] or 'none'} |")
        lines.append("")
    if r.get("cache_checks"):
        lines += ["## Cache checks", "",
                  "Each line tests for a saved file. If the file exists, a saved result can replace the calculation. A report must say which path a result came from.", ""]
        for f, cs in r["cache_checks"].items():
            for c in cs[:6]:
                lines.append(f"- {f}:{c['line']} `{c['code']}`")
            if len(cs) > 6:
                lines.append(f"- {f}: {len(cs) - 6} more")
        lines.append("")
    di = {k: v for k, v in r.get("data_interfaces", {}).items() if v["producers"] and v["consumers"]}
    if di:
        lines += ["## Data handoffs through saved files", "",
                  "A producer saves the file and a consumer loads it. These connect stages that never call each other.", "",
                  "| File | Saved at | Loaded at |", "| --- | --- | --- |"]
        for k, v in di.items():
            lines.append(f"| `{k}` | " + "<br>".join(p["at"] for p in v["producers"][:3]) + " | " +
                         "<br>".join(c["at"] for c in v["consumers"][:3]) + (" …" if len(v["consumers"]) > 3 else "") + " |")
        lines.append("")
    if r["shadowed_differing"]:
        lines += ["## Candidate definitions with different code",
                  "", "More than one repo defines these names and the copies differ. The trace followed the first by search order. That is a candidate, not proof of what ran: the analyst's local checkout and path may differ.", "",
                  "| Function | Used | Other copies |", "| --- | --- | --- |"]
        lines += [f"| `{d['name']}` | {d['used']} | {', '.join(d['others'])} |" for d in r["shadowed_differing"]]
        lines += ["", f"{len(r['shadowed']) - len(r['shadowed_differing'])} other duplicate names have identical code.", ""]
    if r["data_files"]:
        lines += ["## Data files referenced", "", "| File | Referenced in | Line | Found in repos |", "| --- | --- | --- | --- |"]
        seen_df = set()
        for d in r["data_files"]:
            key = (d["file"], d["in"])
            if key in seen_df:
                continue
            seen_df.add(key)
            lines.append(f"| `{d['file']}` | {d['in']} | {d['line']} | {', '.join(d['found']) or 'not in repo'} |")
        lines.append("")
    if r["dynamic_calls"]:
        lines += ["## Dynamic calls (check by hand)", ""]
        for f, ds in r["dynamic_calls"].items():
            for d in ds:
                if not d["literal"]:
                    lines.append(f"- {f} L{d['line']}: `{d['via']}` with a non-literal target")
        lines.append("")
    if r["unnamed_loads"]:
        lines += ["## load() without variable names (variables invisible to static analysis)", ""]
        for f, ls in r["unnamed_loads"].items():
            lines.append(f"- {f}: " + ", ".join(f"L{x['line']}" for x in ls[:10]))
        lines.append("")
    with open(os.path.join(out, "trace.md"), "w") as f:
        f.write("\n".join(lines))


def write_mermaid(r, out):
    lines = ["flowchart LR"]
    ids = {}
    for i, nid in enumerate(r["nodes"]):
        ids[nid] = f"n{i}"
        lines.append(f'  n{i}["{nid}<br/><small>{r["nodes"][nid]["repo"]}</small>"]')
    for e in r["edges"]:
        if e["from"] in ids and e["to"] in ids:
            lines.append(f"  {ids[e['from']]} --> {ids[e['to']]}")
    with open(os.path.join(out, "callgraph.mmd"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    sys.exit(main())
