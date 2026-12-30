# Style presets

Popular stickman history channels share a recognizable look. This file defines two presets that capture it. Pick one per video and keep it fixed. Use **Whiteboard** unless the user asks for something else or names a more cartoon look.

The presets describe a genre style, not any channel's property. Create original characters, and don't copy a channel's characters, logos, or recurring gags.

## Preset A: Whiteboard (default)

The crude, fast-made look common to faceless history channels.

- **Characters**: Extremely simple stick figures that look drawn quickly by a beginner. Round empty heads, two small dot eyes, one mouth line. Wide blank eyes for close-ups and shaky lines for emotional moments.
- **Lines**: Crude, flat, intentionally uneven, with one consistent line weight in every frame.
- **Background**: Plain pure white. No gradients, shading, 3D, or cinematic lighting.
- **Color**: Base frames are black on white. Skill addition: give each recurring character one flat accent color (a hat, a sash, a prop) so viewers can tell them apart. Offer a strict black-and-white option, where characters differ by hat, prop, and silhouette only. Save high-contrast color for the thumbnail.
- **Setting cues**: A few crude props or wall symbols that suggest the place and era, never a full scene.

Style block:

```
Crude, rushed beginner drawing in a basic paint-program style, flat 2D stick figures, uneven hand-drawn black lines with one consistent line weight, round empty heads with two small dot eyes and a single mouth line, plain pure white background (#FFFFFF), no shading, no gradients, no 3D, no cinematic lighting, only a few simple props, empty space at the bottom for captions, 16:9 landscape.
```

Negative prompt:

```
realistic, photographic, 3D, shading, gradients, colored background, polished, detailed faces, extra limbs, extra fingers, text, watermark, logo, signature, blood, gore
```

## Preset B: Expressive cartoon

The bigger, funnier end of the genre, where acting carries the humor.

- **Characters**: Blocky figures with oversized round heads and flexible stick limbs. No noses or ears. Expressive eyebrows and mouths carry the emotion. Period clothing drawn as simple flat color shapes.
- **Lines**: Bold, uniform outlines.
- **Background**: Simple hand-drawn, stage-play-style backdrops with a few props. More detail than Preset A, but still flat.
- **Color**: Flat solid colors, a limited palette per video.
- **Humor**: Visual gags and bait-and-switch moments. A small background gag per scene, such as an out-of-place object, rewards rewatching. Dramatize each fact in a short skit instead of showing a static diagram.

Style block:

```
Flat 2D cartoon in a stage-play style, blocky stick figures with oversized round heads and thin stick limbs, no noses or ears, expressive eyebrows and mouths, bold uniform black outlines, flat solid colors from a limited palette, simple hand-drawn backdrop with a few props, no gradients, no 3D, empty space at the bottom for captions, 16:9 landscape.
```

Negative prompt:

```
realistic, photographic, 3D, gradients, detailed shading, extra limbs, extra fingers, text, watermark, logo, signature, blood, gore
```

## Batch prompting and file naming

- **Master prompt first.** Some tools accept a one-time style instruction followed by the timestamped script and return one image per beat. When the user's tool supports this, give a master prompt (the style block plus "produce one image per timestamp") and then the script.
- **Check the count.** The number of images must equal the number of beats. If it doesn't, regenerate the missing ones.
- **Name files in order.** Use zero-padded names with the timestamp, for example `001_0000-0003.png`, so frames sort correctly in the editor.

## Fixing drift

- **Faces look too polished**: restate the crude, beginner-drawn rule at the start of the prompt.
- **Background turns colored**: restate "plain pure white background" and add "colored background" to the negative prompt.
- **A character changes**: shorten its description and lean on its accent color and prop.
- **Frames feel repetitive**: vary framing between wide, medium, and close-up, and change the prop or camera angle between adjacent beats.
