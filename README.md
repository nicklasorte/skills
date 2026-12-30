# Skills

Portable, independent AI-agent skills for spectrum engineering, regulatory writing, review, and meeting workflows.

## Catalog

| Skill | Use |
| --- | --- |
| [Comment Resolution](skills/comment-resolution/SKILL.md) | Agency comment adjudication and report-ready changes |
| [NTIA Policy](skills/ntia-policy/SKILL.md) | Policy briefs, decision memos, regulation summaries, and rule reviews |
| [NTIA-Review](skills/ntia-review/SKILL.md) | Evidence-traceable technical and policy reviews |
| [NTIA-Meeting](skills/ntia-meeting/SKILL.md) | Minutes, decisions, actions, and handoffs |
| [NTIA Quality Gate](skills/ntia-quality-gate/SKILL.md) | Advisory readiness checks |
| [NTIA-Filing](skills/ntia-filing/SKILL.md) | FCC filing drafting, review, and validation in NTIA's voice |
| [MATLAB2Paper](skills/matlab2paper/SKILL.md) | Reproducible analysis-to-paper traceability |
| [Google Developer Writing Style](skills/google-developer-writing-style/SKILL.md) | Google developer documentation style for technical and regulatory writing |
| [Skill Router](skills/skill-router/SKILL.md) | Coordinate conditional handoffs across specialist skills |
| [NTIA Talking Deck](skills/ntia-talking-deck/SKILL.md) | Short talking decks for non-technical audiences |
| [Slide Design](skills/slide-design/SKILL.md) | Slide, chart, map, and table design rules for briefings |
| [Made to Stick Briefing](skills/made-to-stick-briefing/SKILL.md) | Turn technical analysis into briefings non-experts remember |
| [MATLAB Built-in First](skills/matlab-builtin-first/SKILL.md) | Prefer verified built-in MATLAB functions over custom code |
| [Oxford Tutorial Lessons](skills/oxford-tutorial-lessons/SKILL.md) | Weekly question, short paper, and Socratic review format |
| [STE100 Writing](skills/ste100-writing/SKILL.md) | Write and audit ASD-STE100 Simplified Technical English |
| [Ambition Upgrade](skills/ambition-upgrade/SKILL.md) | Raise the altitude, depth, and range of substantive work requests, then run the upgrade |
| [Red Team Review](skills/red-team-review/SKILL.md) | Independent adversarial review of code, analyses, briefs, and filings, with a refutation pass and a review report |
| [Loop and Graph Workflow](skills/loop-graph-workflow/SKILL.md) | Run substantive work as checked loops in a staged pipeline with one final approval gate |
| [Senior Meeting Frame](skills/senior-meeting-frame/SKILL.md) | One-slide, one-pager, read-ahead, or spoken opener for senior decision meetings |
| [Dataviz Resources](skills/dataviz-resources/SKILL.md) | Polished one-page Python data visualizations, site and facility maps, plus library and mapping picks |
| [MATLAB Code to Report](skills/matlab-code-to-report/SKILL.md) | Trace a MATLAB entry point across repos into a cited methodology report, or check a draft report against the code |
| [MATLAB Skill Picker](skills/matlab/SKILL.md) | Pick and load the right MATLAB skills for a request |
| [Plan to Code](skills/plan-to-code/SKILL.md) | Take MATLAB work from a plan to reviewed, tested, and pushed code |
| [MATLAB Code Comments](skills/matlab-code-comments/SKILL.md) | Add comments and help text, and prove that no code changed |
| [MATLAB Argument Checks](skills/matlab-argument-checks/SKILL.md) | Add input and output checks without changing valid results |
| [Study Run Workbook](skills/study-run-workbook/SKILL.md) | Run a MATLAB study from one checked Excel workbook and one script |
| [Mac MATLAB Runner](skills/mac-matlab-runner/SKILL.md) | Run MATLAB tests and long jobs on a linked Mac |
| [MATLAB Results Compare](skills/matlab-results-compare/SKILL.md) | Compare results from two versions or methods, and find the cause of each difference |
| [MATLAB Results to Paper](skills/matlab-results-to-paper/SKILL.md) | Build a paper from result files, and flag numbers that no longer match |
| [Public Repo Release](skills/public-repo-release/SKILL.md) | Scan, test, and push to a public repo |
| [Timed Queue Runner](skills/timed-queue-runner/SKILL.md) | Run a long task as small, checked, timed rounds |
| [Good Strategy Filter](skills/good-strategy-filter/SKILL.md) | Test a strategy or plan against Rumelt's kernel |
| [Book to Framework](skills/book-to-framework/SKILL.md) | Turn a nonfiction book PDF into a reusable framework skill |
| [Storyworthy Talks](skills/storyworthy-talks/SKILL.md) | Shape a true personal story for a talk |
| [Dilemma Story Styles](skills/dilemma-story-styles/SKILL.md) | Tell a sourced historical story in one of three structures |
| [Stickman History Explainer](skills/stickman-history-explainer/SKILL.md) | Plan a stick-figure history video: script, prompts, and narration |

The catalog contains **36 skills**: 34 specialists, one router for all skills, and one picker for MATLAB skills. Install only the specialists relevant to your work.

## Structure

Each skill lives at `skills/<skill-name>/SKILL.md` with YAML `name` and `description` frontmatter. Optional `references/`, `scripts/`, and `assets/` belong within the corresponding skill directory. Keep each skill independent and avoid duplicating project-owned code.

## Coordinated multi-skill workflows

This repository supports **one primary task owner with conditional specialist handoffs**. See [Skill Router](skills/skill-router/SKILL.md) and [AGENTS.md](AGENTS.md). Portable data formats are in [handoff.schema.json](contracts/handoff.schema.json) and [issue.schema.json](contracts/issue.schema.json).

A skill's handoff instruction is **not an executable call**. The Copilot agent must choose and run the relevant specialist in a supported environment. Do not assume a quality gate, filing, or external action ran automatically.

### Routing and skill composition

| User request | Primary skill | Supporting skills only when needed |
| --- | --- | --- |
| NTIA policy analysis or memo | NTIA Policy | NTIA-Review; NTIA-Filing for a requested filing |
| FCC filing | NTIA-Filing | NTIA Policy; NTIA-Review |
| Multi-document technical review | NTIA-Review | Comment Resolution; MATLAB2Paper |
| Meeting minutes and handoff | NTIA-Meeting | NTIA-Review for a separate review task |
| Agency comment matrix | Comment Resolution | NTIA-Review for cross-cutting findings |
| MATLAB code or plot implementation | MATLAB Built-in First | MATLAB2Paper for requested report traceability |
| MATLAB results into a technical paper | MATLAB2Paper | MATLAB Built-in First for code changes or execution |
| Explain or document what a MATLAB entry point does, or check a draft against it | MATLAB Code to Report | MATLAB Built-in First only for code changes; Google Developer Writing Style for prose |
| NTIA PowerPoint talking deck | NTIA Talking Deck | Made to Stick Briefing, Slide Design, Google Developer Writing Style |
| Briefing story or deck-message critique | Made to Stick Briefing | Slide Design for existing visuals |
| Figure, chart, table, map, or layout | Slide Design | MATLAB Built-in First for MATLAB plotting code |
| Weekly technical lesson or mentor guide | Oxford Tutorial Lessons | MATLAB Built-in First for code; Google Developer Writing Style for prose |
| Explicit ASD-STE100 writing or audit | STE100 Writing | Google Developer Writing Style for nonconflicting formatting |
| General technical editing | Google Developer Writing Style | Domain owner for requested substantive checks |
| Explicit readiness assessment | NTIA Quality Gate | Relevant specialist for evidence only |
| Independent adversarial review of code, analysis, or a brief | Red Team Review | MATLAB Built-in First for MATLAB code; NTIA-Review for a separate policy or technical review |
| Multi-step work that needs checks at each step and one approval gate | Loop and Graph Workflow | The specialist that owns each step's deliverable |
| Opener for a senior decision meeting | Senior Meeting Frame | NTIA Talking Deck and Slide Design for a one-slide version |
| Polished one-page chart or figure in Python | Dataviz Resources | Slide Design for NTIA style and honesty rules; it wins on conflicts |
| MATLAB request that could fit several skills | MATLAB Skill Picker | The skills it picks |
| MATLAB work from idea to pushed code | Plan to Code | Red Team Review, MATLAB Built-in First, Public Repo Release |
| Comments or help text, with no code change | MATLAB Code Comments | Google Developer Writing Style or STE100 Writing |
| Old and new results compared | MATLAB Results Compare | Mac MATLAB Runner for long runs |
| Paper numbers built from or checked against result files | MATLAB Results to Paper | MATLAB Code to Report for the method section |

**Ownership:** the skill producing the requested artifact owns the workflow. Specialist contributions return to that owner; specialists do not recursively dispatch each other. Preserve source versions, decision status, and unresolved issues across handoffs.

**Precedence:** technical and regulatory accuracy, source-handling rules, and explicit user scope outrank style. STE100 governs requested controlled language over general Google style. NTIA Talking Deck governs NTIA deck template mechanics, Made to Stick governs message, and Slide Design governs visuals. Preserve the talking-deck template and approval gates. Do not claim MATLAB execution or official standards compliance without evidence.

**Host limitations:** some specialists reference optional assets or tools (such as the NTIA PowerPoint template, MATLAB toolboxes, or approved source files). Installing their `SKILL.md` does not install those dependencies. Follow the individual skill's prerequisites and stop conditions.

### Install coordination in a coworker's project

1. Install desired specialist folders under the **target project's** `.github/skills/` as described below.
2. Also copy `skills/skill-router/` into that project's `.github/skills/`.
3. Copy this repository's root `AGENTS.md` to the **root of the target project**. If that project already has an `AGENTS.md`, merge the routing instructions rather than overwrite existing rules.
4. The JSON contracts are optional for ordinary conversational tasks. Copy `contracts/` into the project only when structured handoff files are needed, and adjust contract paths if the project uses a different layout.
5. For deck, chart, MATLAB, or tutorial workflows, copy the complete skill directories including their `references/` and `assets/` files; supply any separately required template binary or approved runtime in the target environment.
6. Open Copilot Chat in Agent mode and try: **“Use the skill-router to review this technical report, use MATLAB2Paper only if code-to-report traceability is needed, and return one consolidated issue register.”**

Project instructions must be discoverable by the coworker's Copilot environment. Simply cloning this skills repository does not install its instructions into another project. Confirm actual skill loading and results; behavior varies by product/version.

## Install in Claude

Skills need **Code execution and file creation** turned on in Claude's settings. Skill names and menus can differ by plan and app version.

### Web and desktop

1. Open the Plugins page at [claude.ai/plugins](https://claude.ai/plugins).
2. Select **Add**, and then select **Add marketplace**.
3. Enter `nicklasorte/skills`.
4. Add the skills that you want. Each skill is a separate plugin.

If **Add marketplace** isn't available, install one skill at a time. Download this repository, zip one folder from `skills/`, and then select **Add** > **Upload plugin**.

### Mobile

Skills belong to your Claude account. Add them on web or desktop, and then use them in the mobile app with the same account. In a chat, select **+** to see the skills that are turned on, or describe the task.

### Claude Code

```text
/plugin marketplace add nicklasorte/skills
/plugin install matlab@nicklasorte-skills
```

### What each app needs

Most skills are instructions and work in every app. The following skills need something else to finish their work:

| Skill | Needs |
| --- | --- |
| Mac MATLAB Runner | A Mac with MATLAB, linked through the Claude desktop app |
| Skills that run or check MATLAB code | A MATLAB session that Claude can reach. Without one, treat the code as not run |
| Public Repo Release, Plan to Code | Access to the GitHub repo |
| NTIA Talking Deck | The PowerPoint template, supplied separately |

## Install in GitHub Copilot (VS Code)

These are agent instruction skills, not VS Code extensions. Use a recent version of VS Code with GitHub Copilot Chat and agent skills support. Your organization's settings may restrict agent mode or custom skills.

### Option A: Install for one repository (recommended for teams)

1. Clone or download this repository: `git clone https://github.com/nicklasorte/skills.git`.
2. In the **project where you use Copilot**, create a `.github/skills/` directory.
3. Copy each desired **entire skill folder** from this repository's `skills/` directory into that project's `.github/skills/` directory. Keep `SKILL.md` at the root of each skill folder and include any `references/` files.
4. Open the project in VS Code and use GitHub Copilot Chat in **Agent** mode. Commit the copied skill folders to share them with collaborators on that project.

Example resulting project layout:

```text
your-project/
└── .github/
    └── skills/
        ├── ntia-review/
        │   └── SKILL.md
        ├── ntia-meeting/
        │   └── SKILL.md
        └── comment-resolution/
            ├── SKILL.md
            └── references/
                ├── example.md
                └── quality-checklist.md
```

### Option B: Install for your own Copilot sessions

Copy desired folders into the personal Copilot skills directory, `~/.copilot/skills/`, where supported by your VS Code/Copilot version. On Windows, `~` refers to your user home directory. A personal installation does not change a project repository.

For example, after cloning on macOS or Linux:

```bash
mkdir -p ~/.copilot/skills
cp -R skills/ntia-review ~/.copilot/skills/
cp -R skills/ntia-meeting ~/.copilot/skills/
```

On Windows PowerShell, from the cloned repository:

```powershell
New-Item -ItemType Directory -Force "$HOME/.copilot/skills" | Out-Null
Copy-Item -Recurse -Force "skills/ntia-review" "$HOME/.copilot/skills/"
Copy-Item -Recurse -Force "skills/ntia-meeting" "$HOME/.copilot/skills/"
```

### Verify the installation

1. Open the target project in VS Code and check **Chat: Open Customizations** in the Command Palette, if available in your version. Look for the installed skills.
2. Start a new Copilot Chat session in Agent mode.
3. Try: **“Use the ntia-review skill to review this sample report. Identify unsupported claims and return an issue register.”**
4. Check that Copilot follows the skill's workflow. If it does not, confirm the folder path, the `SKILL.md` YAML frontmatter, your Copilot version, and your organization's agent-skill settings.

Skill selection is model- and product-dependent. Installing a skill makes its instructions available in supported environments; it does not guarantee automatic invocation on every request. You can ask for a skill by name.

### Limitations and information handling

- The public skills are instruction-based. They do not include proprietary NTIA data, internal engines, or all original suite validation scripts.
- Some skills need source documents, spreadsheets, PDFs, or MATLAB outputs supplied during the task.
- Copilot cannot claim a validator ran unless it actually ran. Skill outputs do not constitute official agency clearance.
- Only use Copilot with agency data when permitted by your organization's AI and information-handling policies.
- See [GitHub's agent skills documentation](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) for current product support and installation locations.

## Installation and use

Copy the desired skill directory into the skills location supported by your AI agent, or supply its `SKILL.md` as instructions. A GitHub URL does not automatically install skills in every ChatGPT environment.

Provide the source documents, exact versions, and task-specific evidence when using these workflows. Outputs are drafts or advisory assessments, not institutional decisions.

### Multi-skill smoke tests

After installation, try these with fictional or approved public inputs:

- **NTIA deck:** “Plan a 5-slide NTIA talking deck from this public memo; use Made to Stick for message and Slide Design for visuals.” Expect the required template and confirmation checks before a PPTX is built.
- **MATLAB report:** “Trace this sample MATLAB function and its supplied outputs into a methods section.” Expect MATLAB2Paper ownership; use MATLAB Built-in First only if code must change.
- **Technical training:** “Draft a week-one Oxford tutorial question and learner/mentor package.” Expect learner and mentor material to remain separate.
- **Controlled language:** “Audit this procedure against STE100.” Expect STE100 to govern wording, without claiming official certification.
- **Review:** “Review this sample technical memo and return one issue register.” Expect NTIA-Review, not an automatic filing or quality gate.

## Publication status

- NTIA-Review, NTIA-Meeting, and NTIA Quality Gate are **public standalone adaptations** of existing installed workflows. They do not contain the original installed suite's schemas, scripts, or integration files.
- NTIA Policy, NTIA-Filing, and MATLAB2Paper are **initial public skill definitions** and should be extended and tested against approved examples before production use.
- Comment Resolution is a portable instruction workflow, not an executable workbook engine.

## Contributing

Add `skills/<kebab-case-name>/SKILL.md`, keep its dependencies documented, and update this catalog and `.claude-plugin/marketplace.json`. Run `python3 scripts/check_skills.py` before you commit. Check instructions, links, and sample artifacts. Do not commit credentials, private documents, agency-sensitive material, or controlled technical data.

## Disclaimer

This is a personal collection of workflows, not an official NTIA publication or statement of agency policy. Follow applicable information-handling, review, and clearance requirements before distributing material.
