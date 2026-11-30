# Issue 79: art step report, run 2, attempt 1

This report replaces the run 1 attempt 1 report (that report is in the git history). Run 2 uses the last "Art step spec (Astra)" comment and the new rules: PixelLab draws the change, 3 variants for each try.

## Result

| File | What |
| --- | --- |
| `south-ready-01.png` | The selected frame (v1). 80 × 80 px, transparent, alpha 0 or 255 only. |
| `compare.png` | 1360 × 472 px, background `#6b7a4a`, nearest-neighbour scaling. Columns: start, v1 (result), v2, v3. Top row at 4×, bottom row at 1×. All canvases are aligned. Labels are above the frames. |
| `guide-attempt-1.png` | The rough guide sketch that I gave to PixelLab as the input image. |
| `mask-attempt-1.png` | The inpaint mask (white = PixelLab draws, black = keep). |
| `variant-v1-raw.png`, `variant-v2-raw.png`, `variant-v3-raw.png` | The 3 PixelLab outputs, not changed. |

No GIF, as the spec says.

## Method

1. Start file: a copy of `docs/design/visual/approved/recruit/ready-south/south-walk-01.png`.
2. Mask (216 px): x 30–51, y 47–57, and x 27–29, y 50–53 (the right hand at the grip). The mask does not include x ≥ 41 at y 55–57 and x ≥ 36 at y 57 (the legs). The stock (x 26–29, y 45–49), the shoulders, the head, the legs and the boots are outside the mask.
3. Guide sketch (inside the mask only, flat colour blocks from the palette): a rifle body box x 30–37, y 48–53 (black outline, `#52523f` fill, `#827666` left edge); a narrower barrel x 32–36, y 54–57 (`#aaa48c` fill) with a dark muzzle point `#262017` and pale `#d6d1a2` pixels; skin blocks `#ac7a5d` for the right hand (x 27–29, y 51–52) and the left hand (x 38–40, y 51–53); one sleeve stroke `#78654a` from the shoulder (48, 47) to the elbow (46, 53) and one forearm stroke `#977b62` from the elbow to the hand (41, 52). The rest of the mask is vest colour `#383125`.
4. I uploaded the guide and the mask (`get_upload_url`) and started 3 inpaint jobs with the same prompt and the same mask.
5. I selected v1 by the appearance checks at 1×.
6. Palette fix: the v1 new pixels had 11 colours that are not in `palette-a-clean.png` (119 px). I gave only the changed pixels (a layer, transparent elsewhere) to PixelLab `reduce_colors` with `palette-a-clean.png` as the palette. Then I put the result back on the v1 frame. Result: 0 new pixels outside the palette. Pixels outside the mask are not changed by this step.
7. Hand cleanup: 0 pixels. I did not draw final pixels.

### Exact prompt (all 3 jobs)

> Keep the stock at the screen-left shoulder. Show a wider rifle body and a short, lighter barrel facing the viewer and slightly down. Bend the screen-right forearm naturally to the front of the rifle.

### PixelLab calls

| # | Tool | Input image | Mask | Seed | Cost | Job |
| --- | --- | --- | --- | --- | --- | --- |
| v1 | `inpaint_image_pro_flash` | guide sketch | custom mask (216 px) | 1 | 5 generations | `cb9853b4-ab8c-46ae-8266-a442a8bf052a` |
| v2 | `inpaint_image_pro_flash` | guide sketch | custom mask (216 px) | 2 | 5 generations | `f9533518-53ce-4ec2-8eb4-9a33ab28747c` |
| v3 | `inpaint_image` (inpainting v3) | guide sketch | custom mask (216 px) | 1 | 10 generations | `76ff42ea-b78e-4e30-80f0-c7c45ea9ad3f` |
| fix | `reduce_colors` | v1 changed pixels only | none (palette `palette-a-clean.png`) | — | 0.1 generations | `5a354760-46a0-406f-82fc-8650affffa52` |

Spec budget: 3 of 6 AI generations used (1 try). I did not start a second try, because the spec says to use a second try only after a review of the first 3 variants.

### Balance

| | Before | After |
| --- | --- | --- |
| Generations used | 51 | 71.10 |
| Generations remaining | 1949 | 1928.90 |
| Credits | $0.00 | $0.00 |

## The 3 variants

| Variant | What I see | Decision |
| --- | --- | --- |
| v1 | PixelLab kept the box from the guide: a rifle body with a black outline, a narrower barrel with a light inner edge and a light muzzle. The left hand touches the front of the body. The sleeve goes down along the side and turns in at the bottom. At 1× the rifle is a dark grey rectangle. | Selected (best of 3) |
| v2 | PixelLab removed most of the rifle. The body is a dark shape with no clear edge. A pink skin spot sits alone on the vest. | Rejected: no rifle at 1×. |
| v3 | PixelLab drew a side-view gun across the chest (horizontal, barrel to screen right). The stock is not at the screen-left shoulder. | Rejected: Forbidden 3 (the rifle is not at the shoulder and does not face the viewer). |

## What PixelLab did well

1. All pixels outside the mask stay identical in all 3 variants (0 changed pixels outside the mask). Head, shoulders, legs, boots and the canvas are safe.
2. The output is clean pixel art (alpha 0 or 255, no blur) in the style of the frame.
3. Pro Flash (v1) followed the guide sketch shapes: the rifle box, the step to a narrower barrel and the hand positions.
4. `reduce_colors` with the palette image fixed all off-palette colours in one cheap call.

## What PixelLab could not do (limits)

1. It does not draw a rifle that faces the viewer at this size. A front view of a rifle is a small box; PixelLab gives a box (v1), removes the rifle (v2) or turns it to a side view (v3). The side view is the shape that PixelLab "knows" as a gun.
2. It does not follow the elbow and forearm strokes in the guide. In v1 the sleeve became a wide band down the side; I do not see a clear elbow and a diagonal forearm.
3. It uses colours that are not in the palette (11 new colours in v1). A palette step is necessary after each inpaint.
4. The same prompt and the same guide give very different results from different seeds and models. 3 variants are necessary.
5. It does not keep sizes exactly: the rifle body moved 2.5 px, not 1–2 px (see check 3).

## Spec checks (selected frame v1)

| Check | Pass/fail | Measurement or view |
| --- | --- | --- |
| 1. Face, snout, ears, helmet | PASS | Outside the mask. 0 changed pixels. |
| 2. Shoulders and stock contact | PASS | Shoulders and the stock at x 26–30, y 45–50 are outside the mask, not changed. |
| 3. Rifle body and barrel 1–2 px to the centre | FAIL (narrow) | Body centre: x ≈ 31 → x 33.5 (+2.5 px). Barrel centre: x ≈ 32 → x 34 (+2 px). The body moved 0.5 px too far. |
| 4. Body side edge, narrower barrel, distinct muzzle | PASS at 4× | The black outline steps in at y 53–54 (body 8 px wide, barrel 5 px). The barrel has light `#a58e78` / `#bda692` pixels and a closed bottom at y 57. |
| 5. Right hand at grip, left hand at the body front | PASS at 4× | Right hand skin x 27–29, y 51–52 next to the body outline at x 30. Left hand skin x 38–39, y 51–52 touches the body outline at x 37. |
| 6. Forearm slopes up from one elbow to the hand, no wrist gap | FAIL | The sleeve goes down at x 45–49 and turns in at y 53–54. The forearm is short and almost horizontal. I cannot see one clear elbow. |
| 7. Body height, torso width, soles, ground point | PASS | Outside the mask; 0 changed pixels. |
| 8. Colours and shapes outside the mask | PASS | 0 changed pixels outside the mask; 185 changed pixels, all inside the mask. |
| Keep 5. Colours, transparency, 80 × 80 canvas | PASS | 80 × 80 RGBA, alpha 0 or 255. All new colours are in `palette-a-clean.png`. |
| Forbidden 1–5 | PASS | No new character, no #76 frame, no low rifle pose from the reference, the stock stays at the shoulder, no muzzle flash, no whole-frame recolour. |

## Appearance checks (1× first)

| Check | Pass/fail | What I see |
| --- | --- | --- |
| A1. Rifle recognisable at 1× | FAIL | At 1× I see a dark grey rectangle below the screen-left shoulder. It is better than the start, but it does not read as a rifle. |
| A2. Ready pose at 1× (towards the viewer, slightly down) | FAIL (narrow) | The stock is at the shoulder. The light barrel end shows at 4×; at 1× the direction is not clear. |
| A3. Bent arm in a sleeve at 1× and 4× | FAIL | At 4× the sleeve is a wide camouflage band with a round bottom. I do not see a clear elbow. |
| A4. Forearm thickness | PASS (narrow) | No long, thin strip. The forearm is short and as thick as the sleeve. |

## Summary

PixelLab protected all pixels outside the mask, but it could not draw a front-facing rifle and a bent forearm that pass the appearance checks at this size. v1 is the best of 3 and is better than v2 and v3, but I expect a REWORK. For a second try I recommend: a smaller mask only for the left arm (keep the v1 rifle), a guide with a clear V-shaped arm, and `inpaint_image_pro_flash` with 3 seeds.
