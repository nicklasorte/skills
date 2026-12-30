---
name: stickman-history-explainer
description: 'Produces a complete production package for a 2D stickman historical explainer video (YouTube, TikTok, Reels, Shorts): a timed voiceover script with a hook, a locked character sheet, scene-by-scene AI image prompts, text-to-speech-ready narration, music notes, and image-to-video motion prompts matched to each narration line. Use whenever the user wants a stickman video, an AI history video workflow, a stick figure animation, a viral history explainer, a faceless history channel script, or image prompts for Leonardo, Dreamina, Google Flow, Midjourney, or similar tools, even if they don''t say "skill" or name a format. Not for sitcoms or fictional comedy episodes.'
---

# Stickman history explainer

Turn a historical topic into a package that a creator can paste straight into a voiceover tool, an image generator, and a video model: a timed script, a character sheet, a prompt for every scene, narration ready for text-to-speech, and a motion prompt for every clip. The goal is consistency. Image generators drift between frames, so the character sheet and style block exist to make drift unlikely.

## Inputs and defaults

Collect three inputs: topic, duration, and aspect ratio. If the user omits one, pick the default, proceed, and state the assumption in one line at the top of the output.

| Input | Default | Notes |
|---|---|---|
| Duration | 4 minutes | Under 90 seconds implies a Shorts, Reels, or TikTok pace. |
| Aspect ratio | 16:9 | Use 9:16 when the user names TikTok, Reels, or Shorts. |
| Image tool | Tool-agnostic | Add tool-specific syntax only if the user names a tool. See `references/prompt-template.md`. |
| Style preset | Whiteboard | Whiteboard is the crude, white-background look of popular faceless history channels. Expressive cartoon is the bigger-head, funnier alternative. See `references/style-presets.md`. |

## Workflow

1. **Verify the history.** Search the web when available. Confirm dates, names, numbers, and the sequence of events before writing. Viral history channels lose trust fast when a fact is wrong. If a claim is disputed or a number varies by source, say so in the script notes and phrase the line with hedged wording ("by most estimates").
2. **Write the script** to the pacing rules below.
3. **Define the cast** and lock the visual style.
4. **Write one prompt per scene**, each tied to a specific narration line.
5. **Prepare audio and animation inputs**: text-to-speech narration, a music note, and a motion prompt per scene. See `references/production-pipeline.md`.
6. **Run the consistency check** (below) and fix any drift.
7. **Save the files** and give the user a short summary that includes the assembly order.

## Script rules

- **Hook first.** The first 3 seconds state the most surprising true fact or a question the viewer wants answered. Don't open with "Today we'll talk about."
- **Pace.** Budget about 150 words per minute for the voiceover. A 4-minute video is about 600 words. A 30-second video is about 75 words.
- **Beats.** Break the script into beats of 2 to 5 seconds. Each beat holds one idea and maps to one image. At 2 to 3 seconds per beat, a video needs about 20 to 30 images per minute. At 4 to 5 seconds, it needs about 12 to 15. Shorten the beats if the pacing drags.
- **Structure.** Hook, setup, escalation, twist or payoff, one-line takeaway. Shorts skip the setup and compress to hook, escalation, payoff.
- **Retention.** Plant an open loop in the first 15 seconds and close it near the end. Vary sentence length. Use concrete numbers and names, not generalities. In videos longer than 90 seconds, add a curiosity beat around the 40 to 60 second mark (a new question, a surprising number, or a twist teaser) to hold viewers.
- **Tone.** Fast, dry, and conversational. Humor comes from the facts. Never invent quotes, events, or statistics for the joke.
- **Sensitive history.** For wars, atrocities, and tragedies, keep the tone respectful and the visuals non-graphic. Stickman style makes violence abstract, and the prompts keep it that way.

## Character sheet

Create 2 to 5 recurring characters. Each entry needs every field below, written as fixed strings that get pasted verbatim into prompts:

- **Name and role** (for example, "The Farmer")
- **Body**: always the same stick-figure build, with line weight and head shape
- **Color codes**: hex values that follow the style preset. In Whiteboard, the outline is black and each character gets one flat accent color, or none in strict black-and-white mode.
- **Clothing and accessories**: at most three items, each easy to draw
- **Face**: expression range, always drawn with minimal features
- **Signature prop**: one object that makes the character identifiable at a glance

Give each character a **short tag** (for example, `[FARMER]`) that the scene prompts use. Tags tell the user which sheet entry to paste.

Distinguish characters by color and silhouette, not by facial detail. Stick figures have almost no face, so color and props carry identity.

## Style block

Use the **style block** from the chosen preset in `references/style-presets.md`, adjusting the aspect ratio if needed. Paste it unchanged at the start of every prompt. This is the single biggest lever for keeping frames consistent. Don't invent a new look when a preset fits.

## Scene prompts

Each scene prompt follows the template in `references/prompt-template.md`. Every prompt contains, in order: the style block, the character tags with their pasted descriptions, the setting, the action and camera framing, and a negative prompt. Vary the framing between wide, medium, and close-up across adjacent beats so the video doesn't feel repetitive. Match each prompt to the exact narration line it illustrates, and include the timestamp.

Also write a **motion prompt** for each scene, describing movement only, for converting the still image into a short clip. Rules are in `references/production-pipeline.md`.

Prompts depict what the narration says at that moment. Where the narration is abstract (inflation, treaties), choose one concrete visual metaphor, such as a stack of coins growing taller than a house.

## Consistency check

Before saving, confirm:

1. Every character description in every prompt matches the sheet character for character.
2. The style block is identical in all prompts.
3. Every narration beat has exactly one scene, and no beat runs longer than 5 seconds.
4. Total word count fits the duration at 150 words per minute, within 10%.
5. No prompt names a living person, a trademarked character, or a logo.
6. Aspect ratio appears in every prompt, and adjacent scenes don't use the same framing more than twice in a row.
7. Every scene has a motion prompt whose length matches its narration block.
8. `voiceover.txt` contains no timestamps or stage directions, and numbers are spelled as spoken.

## Production pipeline

The full workflow has four stages: script and hook generation, character consistency, voiceover and audio, and animation and rendering. Read `references/production-pipeline.md` when preparing the audio and animation deliverables or when the user asks how the workflow fits together.

## Output files

Save these files in a folder named after the topic, in lowercase with hyphens:

- `script.md`: assumptions line, hook, and the timed narration table (time, narration, scene number)
- `characters.md`: the character sheet, the style block, and a reference sheet prompt for each character
- `prompts.md`: one section per scene with timestamp, narration line, image prompt, and motion prompt
- `prompts.csv`: columns `scene,start,end,narration,prompt,motion_prompt`, for batch tools
- `voiceover.txt`: narration for text-to-speech, with a one-line voice direction at the top and phonetic respellings at the end

End the chat reply with 2 to 3 sentences: what was made, the assumptions applied, and the assembly order from `references/production-pipeline.md`. The first step is to generate and approve the character reference images.

## Writing style

Write all documentation and files in plain, active, present-tense prose with sentence-case headings. Scene prompts are exempt because they follow image-model conventions.
