# Book-to-framework process: detail

This is the long-form guide behind SKILL.md. Read the section for the phase you're in.

## Contents
1. Phase 1: Extract and index
2. Phase 2: Map the book's model
3. Phase 3: Build the example catalog
4. Phase 4: Verify against the text
5. Phase 5: Coverage pass
6. Phase 6: Design the working framework
7. Phase 7: Package the skill
8. Copyright and accuracy rules
9. Lessons from the first build (Made to Stick)

---

## 1. Phase 1: Extract and index

Run `scripts/index_book.py <pdf> <workdir>`. It writes `book.txt` and `index.md`.

- If the word count is tiny, the PDF is scanned. Use OCR (see the pdf-reading skill) before continuing.
- Read the opening of `index.md` for the **table of contents**. Many books list chapter subtopics in the TOC; that list is the best map of examples to cover. Treat it as an index, never copy it.
- Use the structural markers and detected headings to set **chapter line ranges**. You need them for the coverage pass.
- The page column is approximate: running headers and footers vary by edition. Report pages as "p. ~N" and say they're ±1.

## 2. Phase 2: Map the book's model

Before cataloging, write down the book's framework in its own terms:
- **The core model.** The principles, steps, laws, or stages, and any acronym or mnemonic.
- **The villain or core problem** the book is solving (in Made to Stick: the Curse of Knowledge).
- **The book's own tools.** Checklists, diagnostic questions, before/after exercises (Made to Stick's "Idea Clinics"), templates, or troubleshooting lists. These usually sit in the introduction, chapter ends, or the conclusion.
- **How the author says to apply it.** Often in the conclusion or epilogue.

This becomes Sections 2–3 of the playbook. Many books also contain a *second* framework, often in the conclusion (Made to Stick's attention → understand → believe → care → act). Look for it; it often makes the best diagnostic grid.

## 3. Phase 3: Build the example catalog

Go chapter by chapter using the TOC and headings. For each story, study, case, or demonstration, write one entry:

```
- **Name** (p. ~N) — what happened, paraphrased in 1–2 sentences. → lesson (the principle it shows).
```

Guidelines:
- **Paraphrase.** Write it in your own words. A short phrase in quotes is fine when it's the famous line itself (a slogan, a title, a headline), never a passage.
- **Keep the specific.** Names, places, and the one surprising detail make an entry useful later. "A flight attendant (Karen Wood) reworked the safety talk with humor and got applause" beats "a funny safety talk."
- **Record the numbers** for research studies (conditions and results). These go in the findings table.
- **Tag each entry** with the principle it serves, so the pattern table can be built from the catalog.

## 4. Phase 4: Verify against the text

Never rely on memory of the book. For every entry you aren't certain of, run `scripts/peek.py book.txt --find "keyword"` or `--lines a b` and check:
- Who did it, and what they actually did.
- Which chapter it's in. Examples are easy to misfile; for instance, a story you remember as "Credible" may be in "Emotional."
- The numbers.

In the Made to Stick build, the first draft written from memory had four entries wrong in detail (the flight safety announcement, the Ferraris exhibit, the "angry presenters" story, the algebra clinic). Checking the text caught all of them. Budget for this step; it's where accuracy comes from.

## 5. Phase 5: Coverage pass

Run `scripts/coverage_check.py book.txt playbook.md "intro:a-b,ch1:c-d,..."`. It lists frequently mentioned proper nouns per chapter that the catalog never mentions.

For each candidate, peek at it, then:
- **Add it** if it's a story, study, demonstration, or named example.
- **Skip it** if it's a place, a citation, an author credit, or an incidental name.

Also re-read the TOC subtopic list and confirm every item has a catalog entry. In the Made to Stick build, the second pass added about 15 entries and a research-findings table. Do it every time.

## 6. Phase 6: Design the working framework

Turn the catalog into tools someone can *run*. Adapt these five to the book; don't force a tool the book can't support.

1. **Canvas.** A fill-in sheet with one box per principle or step, plus boxes for inputs every application needs (audience, goal, caveats). Rule: anything the user's source can't support is marked **GAP**, never invented.
2. **Diagnostic grid.** The book's stages or principles as rows. Columns: symptom when broken, diagnostic question, go-to fixes. Use the book's own troubleshooting list if it has one.
3. **Pattern decision guide.** Indexed by the *problem the user has* ("big number nobody can feel"), not by principle. Each row gives the move and how to do it. Book sources live in the playbook.
4. **Item checklist.** Short yes/no questions applied to each unit of output (each slide, section, email, habit), with a triage rule.
5. **Validation test.** A way to measure whether the framework worked, ideally borrowed from the book's own experiments.

Also add:
- **Research findings table** (finding | numbers | use).
- **Reusable patterns table** (pattern | book source | template).
- **Intake template, scoring rubric, sequence template, output format.**
- **Guardrails.** Accuracy over persuasion; label illustrations; state what's pending; respect sensitivities; apply project rules.

## 7. Phase 7: Package the skill

Folder layout (use the templates in `assets/`):

```
<book-slug>-framework/
├── SKILL.md                 (from assets/SKILL_template.md)
├── references/
│   ├── playbook.md          (from assets/playbook_template.md: model, catalog, findings, patterns, guardrails)
│   └── framework.md         (from assets/framework_template.md: canvas, grid, decision guide, checklist, test)
└── assets/
    └── canvas.md            (blank canvas)
```

- **Project-agnostic.** No project names, client data, or examples from the user's own work in the skill. Users apply their own project rules at run time. (In the first build, project-specific examples had to be stripped out afterwards; avoid putting them in.)
- **Description.** State what the skill does and list trigger phrases: "run X through [book]," the book title, the author's name, the framework's name, and the plain-language need it serves. Make it a little pushy so it triggers.
- **Workflow in SKILL.md.** Intake → canvas → diagnose → choose patterns → propose → accuracy check → **confirmation gate** → build and triage.
- **Validate and package** with the skill-creator scripts:
  ```
  cd /mnt/skills/examples/skill-creator
  python -m scripts.quick_validate <skill-folder>
  python -m scripts.package_skill <skill-folder> /mnt/user-data/outputs
  ```
  Then present the `.skill` file plus standalone copies of `playbook.md` and `framework.md` for the user's project files.

## 8. Copyright and accuracy rules

- Summaries are paraphrased; no passages, no reconstructed chapters, no copied tables of contents.
- Quote only short, famous lines (titles, slogans) and say exact wording should be checked before quoting.
- Every entry and number is checked against the text. If something can't be verified, leave it out, or mark it unverified.
- Page numbers are approximate; say so in the playbook header.
- The playbook header names the book, the authors, and the edition or year.

## 9. Lessons from the first build (Made to Stick)

- The TOC subtopic list was the single best checklist of examples.
- The epilogue held a second framework (the audience journey and a symptom → fix list) that became the diagnostic grid.
- Memory-based drafts were wrong in detail more often than expected; verification is not optional.
- The coverage pass found real omissions every time (studies with numbers, named antiauthorities, plot examples).
- Research numbers (e.g., donation and persuasion studies) were among the most reused content; capture them.
- Users wanted the framework separate from their projects; keep project examples out of the skill.
- Work proceeded in rounds with user approval at each stage: catalog → framework → skill → second pass.
