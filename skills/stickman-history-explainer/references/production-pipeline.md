# Production pipeline

The skill covers writing and prompting. This file describes the full workflow the user runs afterward and the extra deliverables the skill prepares for each stage. Tool names are examples that change often. Use whichever tool the user names, and check current documentation before giving tool-specific settings.

## Stage 1: script and hook generation

A large language model writes the narrative, hook, timestamps, and visual prompts. Specialized system prompts produce better retention than a bare "write a script about X." This skill is that system prompt in reusable form.

Prepare: `script.md` and the timed narration table.

## Stage 2: character consistency

Generate or upload a character reference sheet before any scene. Tools such as Google Flow, Nano Banana, and Flux accept reference images, which keeps characters uniform across scenes.

Prepare: `characters.md` with the style block, plus a **reference sheet prompt** for each character: the character alone on a plain background, front view, in a neutral pose. Tell the user to generate and approve these images first, then attach them as references to every scene prompt.

Reference sheet prompt template:

```
[STYLE BLOCK]. Character reference sheet, [TAG] = [full description].
Front view, neutral pose, centered, plain solid background, full body visible.
Negative prompt: [same as scene template]
```

## Stage 3: voiceover and audio

Text-to-speech tools, such as ElevenLabs or Luvvoice, produce documentary-style narration. Background music sits under the narration.

Prepare `voiceover.txt` with these properties:

- Plain narration only, with no timestamps, scene numbers, or stage directions inside the text, so the user can paste it directly.
- Spell out numbers, dates, and abbreviations the way they're spoken ("eighteen thirty-two," "percent"). Add phonetic respellings in a short list at the end for hard names.
- Use short paragraphs, one per scene block. Paragraph breaks create natural pauses in most tools.
- Add a one-line voice direction at the top: pace, tone, and register (for example, "Dry, brisk documentary narrator, slightly amused").

Also prepare a **music note** in `script.md`: one line on mood and tempo for the opening, the middle, and the payoff (for example, "light plucked strings, building to a short drum fill at the twist"). Don't name copyrighted songs. Recommend royalty-free or generated music, and tell the user to check the license of any track they choose.

Mixing guidance to include in the summary: keep music well below the narration, and lower it further during the hook.

## Stage 4: animation and rendering

Video models convert still frames into short clips. Each clip needs a **motion prompt** that describes movement only, since the image already defines the look.

Prepare one motion prompt per scene, added to `prompts.md` and `prompts.csv`:

- Describe one or two simple movements (a slow push-in, a character hopping, a coin stack growing). Stickman style animates best with small, flat, readable motion.
- State the clip length to match the scene block, usually 3 to 8 seconds. Most video models cap clips at a few seconds, so for longer blocks split the motion into two clips and say so.
- Keep camera moves slow. Fast camera motion distorts line art. For still-image beats, a slow zoom of about 3% or a pan of about 5 degrees, plus 4 to 6 frame crossfades between beats, adds motion without a video model.
- Add "static background, flat 2D, no style change" to reduce drift between frames.

Export settings to state in the summary:

| Format | Aspect ratio | Typical use |
|---|---|---|
| Widescreen | 16:9 | YouTube |
| Vertical | 9:16 | Shorts, Reels, TikTok |

Tell the user to render at the aspect ratio chosen at the start. Re-cropping a 16:9 render to 9:16 cuts off composition, so generate the images in the final ratio from the first scene.

## Assembly order

Give the user this order in the closing summary:

1. Approve character reference images.
2. Generate scene images, starting with 3 scenes to test consistency.
3. Record the voiceover from `voiceover.txt`.
4. Animate each scene with its motion prompt.
5. Assemble clips, narration, and music in a video editor, and add captions.
6. Export in the target aspect ratio.
