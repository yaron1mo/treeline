# PixelLab prompting: project rules

Written by Claude (CTO), 2026-11-30, after #79 (Yaroslav: "the prompt is very weak").
General prompt craft is in the vendored skills (`.claude/skills/`: `pixellab-pip`, `image-megaprompt`, `image-generation`). This file has only the Treeline rules, and they override the skills.
Astra writes the PixelLab call (exact field values). The operator sends it to PixelLab unchanged.
Pose decision (Yaroslav, 2026-11-30): the ready pose (stock at the right shoulder, rifle across the chest toward the lower right, held ready, not aimed at the player). pixellab-pip `weapon-firearms.md` agrees: a long gun that faces the viewer reads best diagonally across the body.
Sources: PixelLab docs (getting started, inpaint, inpaint v3, options: guidance, init image, details).

## 1. What controls the result (strongest first)

| Control | What it does | Our rule |
| --- | --- | --- |
| Init image (guide sketch) | The start point. It sets colours, shapes, perspective. PixelLab docs: "one of the best ways to improve the results". | Always use one. Flat colour blocks are enough. The sketch shows the POSE; the prompt cannot fix a bad sketch. |
| Init image strength | How much of the init image stays. 0–300: only colour. 300–400: rough shapes and colours (sketch blocks). 400–600: variations of a finished image. 600–900: small detail changes. | Rough guide sketch: 350–450. Small fix of a finished frame: 600–750. Always write the value in the report. |
| Mask (inpaint) | PixelLab changes only the masked area. Minimum area 32 × 32 px. | Mask only the changed part plus 2–3 px around it. Fix one area at a time. |
| Style image + style guidance weight | Copies the style of an image. | Use the approved A-clean frame as the style image. |
| Description | Short text: what to draw in the mask. | Use the template of section 2. |
| Negative description | What must NOT appear. | Always fill it (section 3). |
| Guidance weight | How strictly PixelLab follows the text. Too high gives artifacts and over-saturation. | Default first. Raise a little only if PixelLab ignores the text. |
| Seed | Same settings, different seed = very different result. | 3 seeds per try. Write the seeds in the report. |
| Detail (low/medium/high) | Weak control of detail. | Medium for units at 80 × 80. |

## 2. Description template

PixelLab reads a short, concrete description better than a long story. Write it in this order, as comma-separated phrases, 25–60 words:

1. Medium and style: `pixel art, top-down game sprite, 1 px dark outline, 2-3 tone shading, limited palette`
2. Subject: `zombie pig soldier, olive camo helmet, plate carrier, pink snout, brown floppy ears`
3. View: `front view, facing the viewer, slight top-down tilt`
4. The change (the masked part only), with concrete shapes: what, where on the body, direction, length, material, colour.
5. Readability goal: `clear silhouette, readable at small size`

## 3. Negative description template

`blurry, anti-aliasing, soft gradient, extra arms, extra hands, long thin arm, bulge, deformed hands, weapon pointing at the ground, weapon at the hip, floating weapon, text, background`
Add the known failures of the earlier tries of the same issue.

## 4. Example: #79 (south view, rifle and arm)

Weak (used in #79): "Keep the stock at the screen-left shoulder. Show a wider rifle body and a short, lighter barrel facing the viewer and slightly down. Bend the screen-right forearm naturally to the front of the rifle."
Faults: no style, no subject, no view, no material, no negative description, no init strength, no style image.

Strong (ready pose, decided by Yaroslav):
- Description: `pixel art, top-down game sprite, 1 px dark outline, 2-3 tone shading, zombie pig soldier in olive camo and plate carrier, front view facing the viewer, holds a compact assault rifle in a low ready position, rifle stock against his right shoulder (left side of the image), rifle body angled diagonally across the chest toward the lower right, gunmetal grey rifle with light grey highlights and black outline, both pink hands on the rifle, left forearm in a camo sleeve, short and bent at the elbow, clear silhouette, readable at small size`
- Negative: the template of section 3.
- Init image: guide sketch with the rifle as a grey diagonal bar and the forearm as a camo block. Init image strength 400.
- Style image: `approved/recruit/a-clean/straight-walk-01.png`.
- Mask: rifle, both forearms and hands, plus 2 px.

## 5. Size limit (why a rifle that points at the camera fails)

At a 50 px body, a rifle that points straight at the viewer is only a few pixels: a box. No prompt fixes this. The pose must show the rifle length (diagonal across the body, or at an angle). Decide the pose before the prompt.

## 6. Report

For each call write: tool, description, negative description, init image and strength, style image and weight, mask, seed, cost. Show the raw output of each variant next to the guide sketch.
