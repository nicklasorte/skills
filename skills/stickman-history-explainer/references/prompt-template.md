# Scene prompt template

Use this template for every scene. Fill the bracketed fields and keep everything else unchanged.

## Template

```
[STYLE BLOCK, pasted verbatim]

Characters: [TAG] = [full description from the character sheet, pasted verbatim]. [TAG2] = [...]

Setting: [location, era cues, 2 to 4 background elements, minimal detail]

Action: [what each character does, pose, expression]

Framing: [wide shot / medium shot / close-up], [aspect ratio, for example 16:9]

Negative prompt: realistic, photographic, 3D, shading, gradients, extra limbs, extra fingers, text, watermark, logo, signature, blurry, detailed faces
```

## Style block

Use the style block and negative prompt from the chosen preset in `style-presets.md`. Don't write a new one. Keep it fixed for the whole video.

## Example character entry

```
[FARMER] = stickman with a round white head, 6 px black outline (#111111),
straw hat (#D9A441), green shirt (#4F7F4F), carries a wooden pitchfork,
worried dot eyes and a flat mouth line.
```

## Tool-specific adjustments

Apply these only when the user names the tool. Without a named tool, use the template as written.

- **Leonardo.Ai**: put the style block first, keep the negative prompt in its own field, and use short comma-separated phrases.
- **Dreamina**: write the prompt as one or two plain sentences plus the style block. Put "no text" in the main prompt, since negative fields vary by version.
- **Google Flow**: write natural-language sentences, state the aspect ratio in words ("vertical 9:16"), and omit the separate negative prompt by phrasing exclusions as "without ...".
- **Midjourney**: append `--ar 16:9` or `--ar 9:16` and move exclusions to `--no`.

Tool syntax changes often. If the user reports that a prompt format fails, check the tool's current documentation.

## Consistency tips

- Generate scene 1 first, then reuse its output as an image reference in tools that support it.
- Keep the same seed across scenes when the tool exposes one.
- If a character drifts, shorten their description rather than lengthening it, and lean on color and the signature prop.
- Pre-generate each character alone on a plain background and use that as the reference image.
