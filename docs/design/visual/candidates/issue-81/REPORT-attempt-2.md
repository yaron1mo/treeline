# Report — issue #81, attempt 2 (operator)

## What I did

1. I did the fixes of the review "Art review, attempt 1":
   - Fix 1: The run cannot send REST v2 `/inpaint` (no PixelLab API token in the run; only MCP). I used route 1b: MCP `inpaint_image`. The guide sketch is the source image. The mask is `mask.png` without change. `no_background` is true.
   - Fix 1 (description): I sent the description of the spec word for word. I added only the negative words that the review gives in quotes: "no long thin arm, no bulge on sleeve, rifle not pointing at viewer, not vertical". The description of the spec already has "1 px dark outline" and the colour words.
   - Fix 1 (palette): I used PixelLab `reduce_colors` with `palette-a-clean.png` (the review allows it). The raw v1 had 114 pixels outside the palette. That is more than the 10-pixel hand limit.
   - Fix 1 (budget): 3 calls x 10 generations = 30 generations, + 0.1 for `reduce_colors`.
   - Fix 2: I made all output files of the spec, and this report.
   - Fix 3: I did not change the pose specification, the mask or the guide sketch. I drew the mask and the guide sketch with a script, exactly from the spec values.
   - Fix 4: Seeds 1081, 2081, 3081.
2. I did not send these plan fields, because `inpaint_image` has no field for them: `init_image_strength` (400), `color_image`, `view`, `direction`, `outline`, `shading`, `detail`, `negative_description` (as a field), `image_size`.

## PixelLab calls

Balance before: 1904.8 generations. Balance after: 1874.7 generations. Total cost: 30.1 generations.

| # | Tool | Source image | Mask | Seed | Job | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | inpaint_image | guide-sketch.png | mask.png | 1081 | 4c3448cb-f773-471d-b9e6-b88117e818bd | 10 |
| 2 | inpaint_image | guide-sketch.png | mask.png | 2081 | a3ac1fdc-d44d-4646-b923-d7b8b7750f85 | 10 |
| 3 | inpaint_image | guide-sketch.png | mask.png | 3081 | 49c56ca3-6e3d-46e5-baf7-a0e46c52918e | 10 |
| 4 | reduce_colors | variant-1-attempt-2-raw.png | — (palette image: palette-a-clean.png, dithering none) | — | 5cd0dd09-57a7-40e3-b291-e70e93e53328 | 0.1 |

Exact description text (calls 1–3):

> pixel art, top-down sprite, 1 px dark outline, 2-3 tone shading, zombie pig soldier, front view, compact assault rifle at low ready, stock at his right shoulder (image left), rifle diagonal across chest to lower right, curved magazine, gunmetal grey, light grey top edge, right hand on grip, left hand under forend, short bent left forearm, readable at small size, no long thin arm, no bulge on sleeve, rifle not pointing at viewer, not vertical

Other fields: `no_background: true`, `crop_to_mask`: default (true).

## Choice

I chose **v1**. Reasons (Appearance checks at 1x):
- v1: the most compact rifle. Stock, body, magazine and barrel are clear. The right hand and the left hand are clear and on the rifle.
- v2: the stock is a long grey bar that goes out of the body on the image left. The rifle looks longer.
- v3: the rifle is almost horizontal. The hands are large pink blocks. The muzzle goes approximately 5 px out of the body. The magazine area is not clear.

Hand clean-up: 0 pixels.

## What PixelLab did well

1. All 3 variants show a real assault rifle at 1x (stock, body, magazine, barrel with front sight). It is not a stick or a box.
2. It followed the guide sketch: the rifle goes from the image-left shoulder down to the lower right, across the chest.
3. Outside the mask, 0 pixels changed in all 3 variants (face, helmet, ears, legs, boots are the same). Top row y 17 and bottom row y 67 are the same.
4. It put the hands on the rifle and used the dark outline on the rifle.
5. It removed the old rifle on the image left.

## What PixelLab could not do (limits)

1. **Rifle length and angle.** PixelLab made the rifle longer than the sketch: approximately 31 px (spec: 23–28 px), approximately 17 degrees (spec: 20–35 degrees). It added a stock line on the left and a muzzle device on the right.
2. **Muzzle position.** The muzzle ends at approximately x 55–56, y 55–58. This is approximately 4 px out of the body outline (spec: 2 px at most). The tool has no init strength, so I cannot make it follow the sketch more closely.
3. **Left arm.** PixelLab did not draw a clear left sleeve with an elbow. The image-right side of the body is camo, and the left hand comes out under the barrel. At 4x, there is no visible upper arm or forearm. There is also no bulge and no long thin arm.
4. **Palette.** The raw outputs have 40–52 colours (15–27 not in the palette). `reduce_colors` fixed this without a change outside the mask.
5. **Missing controls.** `inpaint_image` has no init strength, palette, negative field, outline, shading or view fields. Only the source image and the description control the result.

## Spec checks (on compare.png)

| # | Check | Result | Note |
| --- | --- | --- | --- |
| 1 | Helmet top and boot soles on the same rows | PASS | y 17 and y 67 in both. |
| 2 | Face, snout, ears, helmet look the same | PASS | 0 pixels changed outside the mask. |
| 3 | Stock touches the right shoulder (image left), end visible below the ear | PASS | Stock end at approximately x 25–26, y 48–49. The stock is thin (1–2 px). |
| 4 | Upper left to lower right; muzzle 6–12 px lower than stock end | PASS | Approximately 9 px lower. |
| 5 | Muzzle near right hip, max 2 px out of the body | FAIL | Approximately 4 px out of the body. |
| 6 | Right hand on grip, left hand under rifle front, no gap | PASS | Both hands touch the rifle. |
| 7 | Left arm: one elbow bend, same sleeve width, forearm not longer | FAIL | No clear left sleeve or elbow. Only the hand is visible. |
| 8 | No old rifle on the image left below the shoulder | PASS | x 25–29, y 55–61 is transparent. |
| 9 | 1 px dark outline, no gradients, only palette colours | PASS | 0 colours out of the palette after `reduce_colors`. |
| 10 | Legs, boots, ground point look the same | PASS | Protected by the mask. |

## Appearance checks

| # | Check | Result | Note |
| --- | --- | --- | --- |
| 1 | At 1x, a rifle, not a stick, bar or box | PASS | |
| 2 | At 1x, "ready" pose across the chest | PASS | The angle is flatter than the spec. |
| 3 | At 4x, left arm is a real arm in a sleeve | FAIL | No visible sleeve or elbow on the image right. |
| 4 | Natural rifle size (shoulder to opposite hip) | FAIL (small) | Approximately 31 px: a little longer than the body is wide. Forbidden point 8 is near the limit. |
| 5 | At 1x, the same A-clean character | PASS | |

## Recommendation for Astra

The rifle and the pose read well. Two problems stay: the rifle is too long (muzzle out of the body), and the left arm is not visible. Possible next step: a second inpaint on `straight-ready-01.png` with a small mask only on the image-right side (x 44–57, y 47–60) and a guide block for the left sleeve, and the rifle front cut to x 51 in the guide.
