#!/usr/bin/env python3
"""Check that every skill can load in Claude and that the catalogs match the folders.

Usage: python3 scripts/check_skills.py
Needs PyYAML. Exit status is 1 if any check fails.
"""
import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")


def check(name):
    """Return a list of problems for one skill folder."""
    folder = os.path.join(SKILLS, name)
    problems = []
    files = [os.path.join(d, f) for d, _, fs in os.walk(folder) for f in fs]
    if sum(os.path.basename(f) == "SKILL.md" for f in files) != 1:
        problems.append("needs exactly one SKILL.md")
    if sum(map(os.path.getsize, files)) > 30_000_000:
        problems.append("is over 30 MB")
    with open(os.path.join(folder, "SKILL.md"), encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n(.*)", text, re.S)
    if not m:
        return problems + ["has no YAML frontmatter"]
    try:
        meta = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        return problems + [f"has invalid YAML: {e}"]
    title, desc = str(meta.get("name", "")), str(meta.get("description", ""))
    if title != name:
        problems.append(f"name '{title}' doesn't match the folder")
    if not re.fullmatch(r"[a-z0-9-]{1,64}", title) or re.search("claude|anthropic", title):
        problems.append("name isn't allowed")
    if not 1 <= len(desc) <= 1024 or re.search("[<>]", desc):
        problems.append(f"description is empty, over 1,024 characters ({len(desc)}), or has angle brackets")
    for ref in set(re.findall(r"`((?:references|scripts|assets|tests)/[\w./-]+\.\w+)`", m.group(2))):
        # A skill can name a file in another skill, so look in every skill folder.
        if not any(os.path.exists(os.path.join(SKILLS, d, ref)) for d in os.listdir(SKILLS)):
            problems.append(f"mentions a missing file: {ref}")
    return problems


def main():
    names = sorted(d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d)))
    bad = [f"{n}: {p}" for n in names for p in check(n)]
    with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8") as f:
        listed = sorted(p["name"] for p in json.load(f)["plugins"])
    if listed != names:
        bad.append(f"marketplace.json doesn't match skills/: {sorted(set(listed) ^ set(names))}")
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
        linked = set(re.findall(r"\(skills/([\w-]+)/SKILL\.md\)", f.read()))
    if not set(names) <= linked:
        bad.append(f"README.md doesn't list: {sorted(set(names) - linked)}")
    print("\n".join(bad) or f"{len(names)} skills passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
