---
name: "book-to-framework"
description: "Turns a nonfiction book PDF (business, communication, psychology, leadership, strategy, self-improvement) into a reusable, project-agnostic framework skill. Produces a verified example catalog with page references, a research-findings table, a working toolkit (canvas, diagnostic grid, decision guide, checklist, validation test), and a packaged .skill file. Use this whenever the user uploads a book and asks to \"make a framework,\" \"make a skill from this book,\" \"do what you did for Made to Stick,\" \"outline every story and principle,\" or wants to apply a book's ideas to their work, even if they don't say \"skill.\" Do not use to apply an existing framework skill to a task; use that skill directly."
---

# Book to Framework

Turns one book into three deliverables:

1. **`playbook.md`:** the book's model, a verified chapter-by-chapter catalog of every story, study and example (paraphrased, with page references), research findings, reusable patterns, and guardrails.
2. **`framework.md`:** the working toolkit: canvas, diagnostic grid, decision guide, item checklist, validation test.
3. **`<book-slug>-framework.skill`:** a packaged skill that runs any topic through the book's framework, using the two files above as references.

The approach rests on two things. First, a framework is only as good as its catalog, and a catalog written from memory is wrong in detail more often than you'd expect. So every entry is checked against the text, and a coverage pass hunts for omissions. Second, a catalog alone is just a summary. The value comes from turning it into tools indexed by the user's *problem*, so they can run new topics through it.

Read `references/process.md` for the detail behind each phase. The templates are in `assets/`.

## Workflow

Work in rounds and check in with the user between them. Users steer framing early, and each round builds on the last approved one.

### Round 1: Catalog
1. **Extract and index.** `python scripts/index_book.py <pdf> /home/claude/<slug>`. Read the table of contents and headings in `index.md`, and set chapter line ranges.
2. **Map the model.** Capture the book's principles or steps, its central problem, its own tools (checklists, exercises), and any second framework, often in the conclusion.
3. **Catalog by chapter.** One entry per story, study, case, or demonstration: name, approximate page, a 1–2 sentence paraphrase with the specific details kept, and the lesson.
4. **Verify.** Use `scripts/peek.py` to check every entry you aren't certain of against the text: people, actions, chapter placement, numbers. Fix or drop anything that doesn't hold up.
5. **Deliver** `playbook.md` (from `assets/playbook_template.md`) to `/mnt/user-data/outputs/`, present it, and summarize what's in it. Ask whether to continue to the framework.

### Round 2: Framework and skill
6. **Design the toolkit** (`assets/framework_template.md`): canvas, diagnostic grid, decision guide indexed by problem, item checklist with a triage rule, and a validation test. Adapt the tools to what the book actually supports.
7. **Write the skill** from `assets/SKILL_template.md`. Keep it project-agnostic: no examples from the user's own projects. Copy `playbook.md` and `framework.md` into `references/` and the blank canvas into `assets/`.
8. **Validate and package:**
   ```
   cd /mnt/skills/examples/skill-creator
   python -m scripts.quick_validate <skill-folder>
   python -m scripts.package_skill <skill-folder> /mnt/user-data/outputs
   ```
9. **Present** the `.skill` file and standalone copies of `playbook.md` and `framework.md`.

### Round 3: Coverage pass
10. **Run the coverage check:** `python scripts/coverage_check.py book.txt playbook.md "intro:a-b,ch1:c-d,..."`. Peek at each candidate and add real examples and studies. Re-check the table of contents list item by item.
11. **Add findings.** Make sure the research-findings table has every study with numbers.
12. **Update and repackage** all three deliverables, then list what was added.

If the user asks for everything at once, run all three rounds in one go. Still do Round 3; it reliably finds omissions.

## Rules

- **Paraphrase; don't reproduce.** No passages, no copied tables of contents, no reconstructed chapters. Quote only short famous lines (titles, slogans, headlines). The playbook header says the summaries are paraphrased and pages are approximate.
- **Verify before including.** If an example or number can't be confirmed in the text, leave it out or mark it unverified.
- **Project-agnostic skills.** Keep the user's project names, data and examples out of the generated skill. The skill applies project rules at run time.
- **Confirmation gate in the generated skill.** Its workflow proposes a plan and stops for approval before building output.
- **Scanned PDFs.** If `index_book.py` warns that little text was extracted, use OCR (pdf-reading skill) first.
- **Long books.** Work chapter by chapter with `peek.py` rather than loading the whole text into context.

## Final summary to the user

After each round, report briefly:
- What was built (files, counts of catalog entries and findings).
- What was verified or corrected against the text.
- What's known to be left out (citation-only material, incidental names).
- The next round, or how to install and trigger the skill.
