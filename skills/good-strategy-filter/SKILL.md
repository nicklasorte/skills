---
name: good-strategy-filter
description: Runs any strategy, plan, memo, briefing, filing position, program, or decision through Richard Rumelt's Good Strategy/Bad Strategy as a filter. It tests for the kernel (diagnosis, guiding policy, coherent action), flags the four marks of bad strategy (fluff, failure to face the challenge, goals mistaken for strategy, bad strategic objectives), applies the sources of power, scores the result, and rewrites it into a kernel. Use whenever the user says "run this through Good Strategy Bad Strategy," "Rumelt this," "is this a strategy," "what's the kernel," "is this bad strategy," "strategy filter," or asks whether a plan, vision, goal list, national or agency strategy, or set of priorities is a real strategy, even if the book isn't named.
---

# Good strategy filter

This skill turns a document, plan, or situation into a verdict and a fix. Rumelt's
core finding is that most "strategies" are goals, slogans, or lists of things to
do. A real strategy names the challenge, picks an approach to it, and commits to
actions that reinforce one another. The filter makes that test explicit and
repeatable, so a weak plan gets the same hard questions every time.

## Files

- `references/framework.md`: the filter itself. Read it on every run. It holds
  the kernel test, the bad-strategy detector, the sources-of-power lens, the
  scoring rubric, the thinking tools, and the output format.
- `references/playbook.md`: the book's model, the example catalog with PDF page
  references, and guardrails. Read the sections you need when you cite the book
  or pick an example for the user.
- `assets/canvas.md`: the blank kernel canvas to fill and return.

## Modes

Pick the mode from the request. If it's unclear, use **Review**.

| Mode | Use when | What you return |
|---|---|---|
| Review | The user hands you a strategy, plan, memo, or goal list | Verdict, scorecard, flagged lines, kernel extraction, and fixes |
| Build | The user describes a situation and wants a strategy | A filled kernel canvas and a one-page strategy |
| Rewrite | The user wants their draft fixed | The draft rewritten as a kernel, with a change log |
| Quick check | The user wants a fast read, such as "is this a strategy?" | The verdict, the single biggest gap, and one fix, in under 150 words |

## Workflow

1. **Intake.** Read the source in full. Note the author's goal, the audience,
   the decision it supports, and the constraints. If the user gives only a
   situation, ask at most one question about the challenge before you start.
2. **Extract the kernel.** Fill the canvas from the source only. For each
   element, quote or point to the line that supplies it. Mark anything the
   source doesn't supply as **GAP**. Never invent a diagnosis on the author's
   behalf and then credit them with it.
3. **Run the bad-strategy detector.** Check every section against the four
   hallmarks and the three pathways in `framework.md`. Flag specific lines,
   not general impressions.
4. **Apply the sources-of-power lens.** Ask which sources of power the
   strategy uses or misses: leverage, proximate objectives, chain-link
   logic, design, focus, advantage, dynamics, and inertia and entropy.
5. **Score.** Use the rubric (0–2 per test, 20 points). Give the verdict band.
6. **Stress-test.** Run create-destroy and the inside-view check on the
   strongest version of the strategy, including your own proposed fixes.
7. **Propose fixes.** For each gap, give the move from the decision guide and
   a draft line the author could use. Label any diagnosis you supply as a
   proposed diagnosis for the author to confirm.
8. **Confirmation gate.** In Build and Rewrite modes, present the canvas and
   the planned changes, then stop. Write the full rewrite only after the user
   approves. Review and Quick check modes deliver the verdict directly.
9. **Accuracy check.** Trace every claim about the source to its text. Recompute
   any numbers. Mark what's pending or unknown. Cite the book only from
   `playbook.md`, with PDF page numbers.

## Output format

Follow **Output format** in `framework.md`. Lead with the verdict in one
sentence. Keep the scorecard as a table. Put flagged lines in a table with the
quote, the hallmark, and the fix.

## Rules

- **Judge the document, not the people.** Critique the reasoning and the text.
  Don't speculate about motives.
- **Be specific.** Every flag points to a line or section. "Feels vague" isn't
  a finding; "Goal 3 restates the desired end state and names no obstacle" is.
- **Separate goals from strategy without dismissing goals.** Goals, values,
  and vision are fine. They fail only when they're presented as the strategy.
- **Respect what you can't see.** Public documents may leave out the real
  strategy. Say when a gap could be a deliberate omission, as Rumelt does with
  published national security strategies.
- **Don't force a diagnosis.** If the source supports several diagnoses, list
  them, say what each implies, and let the user choose.
- **Paraphrase the book.** Quote Rumelt only in short phrases (under 15
  words), with a page reference.
- **Apply project rules.** If the project has standing rules, such as a
  template, marking, or style guide, apply them to anything you produce. When a
  rule conflicts with a pattern here, follow the rule.
