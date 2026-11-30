# Issue 79: art step report, run 2, attempt 2

This report replaces the run 1 attempt 2 report (that report is in the git history). Run 2 uses the last "Art step spec (Astra)" comment. PixelLab draws the change. I made 3 variants for this try.

## Result

| File | What |
| --- | --- |
| `south-ready-01.png` | The selected frame (v2, after the palette step). 80 × 80 px, transparent, alpha 0 or 255 only. |
| `compare.png` | 1360 × 472 px, background `#6b7a4a`, nearest-neighbour scaling. Columns: start, v1, v2 (result), v3. Top row at 4×, bottom row at 1×. All canvases are aligned. The labels are above the frames. |
| `guide-attempt-2.png` | The rough guide sketch. It is the input image for PixelLab. |
| `mask-attempt-2.png` | The inpaint mask (white = PixelLab draws, black = keep). 207 px. |
| `variant-v1-attempt-2-raw.png`, `variant-v2-attempt-2-raw.png`, `variant-v3-attempt-2-raw.png` | The 3 PixelLab outputs, not changed. |

No GIF, as the spec says. The attempt 1 files (`guide-attempt-1.png`, `mask-attempt-1.png`, `variant-v*-raw.png`) stay for reference.

## Fixes from the attempt 1 review

| Fix | What I did |
| --- | --- |
| 1. Stock contact fixed; body and barrel centres 1–2 px inward | The mask does not include the stock (x 25–31, y 45–49) or the stock contact. In the guide, the body interior is x 31–35 (centre 33, start 31: +2). The barrel interior is x 32–34 (centre 33, start 32: +1). PixelLab kept these positions. |
| 2. Stepped outline from the stock to a short barrel, not a square | In the guide, the body (5 px interior) has a black outline. At y 54 the outline steps in by 1 px on each side to the barrel (3 px interior, y 54–56). |
| 3. Dark muzzle opening inside a short light metal edge | Guide: light `#d6d1a2` rim at y 55, one black opening pixel at (33, 56) with light pixels on its left and right. |
| 4. Elbow slightly below the support hand; forearm diagonal up to the rifle front | Guide: left hand x 37–39, y 50–52; elbow x 45–48, y 53–54; forearm stroke 3 px thick, from the elbow up and to the left to the wrist at x 40. |
| 5. Forearm thickness like the arm reference; taper only at the wrist | Guide: upper arm 4 px, forearm 3 px, wrist 2 px only at x 40. |
| 6. 3 PixelLab variants, rifle and arm in the mask, no hand-drawn final pixels | 3 `inpaint_image_pro_flash` jobs, same guide, same mask, same prompt, seeds 11, 12, 13. |
| 7. Look at 1× first | I looked at the 1× row of `compare.png` first. See "Appearance checks". |

## Method

1. Start file: a copy of `docs/design/visual/approved/recruit/ready-south/south-walk-01.png`.
2. Mask (207 px): x 32–50 at y 47–49; x 30–50 at y 50–54; x 27–29 at y 51–53 (right hand at the grip); x 30–47 at y 55; x 30–40 at y 56; x 30–36 at y 57. The stock, the stock contact, both shoulder outlines, the head, the legs and the boots are outside the mask.
3. Guide sketch: the start frame with flat palette blocks inside the mask only (vest `#383125`, black outlines, rifle body `#52523f` with `#827666` side edge, barrel `#625f5f` / `#aaa48c`, muzzle `#d6d1a2` and `#000000`, skin `#ac7a5d` / `#965e4b`, sleeve `#78654a` / `#977b62` / `#6b5343`). The guide is a rough plan for PixelLab. It is not the final art.
4. I uploaded the guide, the mask and the palette with `get_upload_url`.
5. I started 3 inpaint jobs. PixelLab drew all pixels inside the mask.
6. I selected v2 by the appearance checks at 1×.
7. Palette step: v2 had 15 colours that are not in `palette-a-clean.png` (110 px). I gave only the changed pixels (a layer, transparent elsewhere) to PixelLab `reduce_colors` with `palette-a-clean.png` as the palette. Then I put the result back on the v2 frame. Result: 0 off-palette pixels.
8. Cleanup by script: 1 pixel. The guide had 1 black pixel at (48, 55), outside the mask. PixelLab copies the input outside the mask, so this pixel came through in all 3 variants. I set it back to the start value (transparent). Total cleanup: 1 of the 10 permitted pixels.

### Exact prompt (all 3 jobs)

> Keep the stock at the screen-left shoulder. Show a wider rifle body and a short, lighter barrel facing the viewer and slightly down. Bend the screen-right forearm naturally to the front of the rifle.

### PixelLab calls

| # | Tool | Input image | Mask or palette | Seed | Cost | Job |
| --- | --- | --- | --- | --- | --- | --- |
| v1 | `inpaint_image_pro_flash` | `guide-attempt-2.png` | `mask-attempt-2.png` (207 px) | 11 | 5 generations | `8e624596-b6d8-4a56-b8e2-ce2ae25f3b07` |
| v2 | `inpaint_image_pro_flash` | `guide-attempt-2.png` | `mask-attempt-2.png` (207 px) | 12 | 5 generations | `09c7d2f9-cfed-4ef2-9e0c-f4550f7329af` |
| v3 | `inpaint_image_pro_flash` | `guide-attempt-2.png` | `mask-attempt-2.png` (207 px) | 13 | 5 generations | `614e1709-de98-45d0-9c71-41049f31118c` |
| fix | `reduce_colors` | v2 changed pixels only | palette `palette-a-clean.png` | — | 0.1 generations | `78900e33-a88f-4523-87db-d0654d0eec82` |

I used Pro Flash for all 3 jobs. In attempt 1, Pro Flash followed the guide better than `inpaint_image`, and it costs half as much.

Spec budget: 6 of 6 AI generations used (attempt 1: 3, attempt 2: 3). The budget is now empty.

### Balance

| | Before | After |
| --- | --- | --- |
| Generations used | 71.10 | 86.20 |
| Generations remaining | 1928.90 | 1913.80 |
| Credits | $0.00 | $0.00 |

Cost of this attempt: 15.1 generations.

## The 3 variants

| Variant | What I see | Decision |
| --- | --- | --- |
| v1 | The rifle body became a wide olive-green patch with no clear outline. The barrel and the muzzle are lost in the vest. The left hand is a small skin patch below the sleeve. | Rejected: no rifle shape at 1×. |
| v2 | PixelLab kept the light side edge of the body, the step to the narrower barrel and the dark muzzle with light pixels around it. The left hand is a skin shape that goes from the sleeve end up and to the left. The sleeve hangs straight down on screen right. | Selected (best of 3). |
| v3 | The rifle became a long dark vertical column down to the legs, with a grey tip at the bottom. It looks like a rifle that points at the ground. The left arm is a skin and camouflage patch. | Rejected: Forbidden 3 (the rifle looks lowered). |

## What PixelLab did well

1. All pixels outside the mask stay identical in all 3 variants (except the 1 guide pixel, see step 8). The head, shoulders, legs, boots and the canvas are safe.
2. The output is clean pixel art (alpha 0 or 255, no blur) in the style of the frame.
3. In v2, PixelLab kept the rifle positions from the guide (body centre +2 px, barrel centre +1 px), the step in the outline and the dark muzzle pixel.
4. `reduce_colors` with the palette image fixed all off-palette colours in one cheap call.

## What PixelLab could not do (limits)

1. It does not follow the arm strokes of the guide. In all 3 variants it replaced the sleeve-coloured forearm with skin or camouflage. It drew no distinct forearm in a sleeve and no clear elbow.
2. It moves the support hand away from the rifle. In v2 the hand is at x 39–45. The front edge of the rifle body is at x 36. 2 px of vest are between them.
3. A front-facing rifle at this size is a small box. With the same guide, PixelLab gives a dark patch (v1), a box with a muzzle (v2) or a long vertical column (v3). It gives no stronger rifle signal at 1×.
4. It uses colours that are not in the palette (9–15 new colours in each variant). A palette step is necessary after each inpaint.
5. It copies guide pixels outside the mask as they are. Each guide pixel outside the mask must equal the start frame.
6. The same prompt, guide and mask give very different results with different seeds.

## Spec checks (selected frame v2)

| Check | Pass/fail | Measurement or view |
| --- | --- | --- |
| 1. Face, snout, ears, helmet | PASS | Outside the mask. 0 changed pixels. |
| 2. Shoulders and stock contact | PASS | Both shoulder outlines and the stock (x 25–31, y 45–49) are outside the mask. 0 changed pixels. |
| 3. Body and barrel 1–2 px to the centre | PASS | Body interior x 31–35, centre 33 (start 31: +2). Barrel x 32–34, centre 33 (start 32: +1). |
| 4. Body side edge, narrower barrel, distinct muzzle | PASS at 4× | Light side edge `#827666` at x 31, y 50–53. Black step at y 54 (x 29–31). Barrel light edge `#a58e78` at x 32, y 54–56. Dark muzzle pixel at (33, 56) with light pixels at (32, 56), (33, 55) and (34, 56). |
| 5. Right hand at the grip, left hand at the body front | FAIL | Right hand: skin at x 28–29, y 51–52, next to the body edge at x 30–31: PASS. Left hand: skin at x 39–45, y 50–53; the body front is at x 36; 2 px of vest (x 37–38) are between them: FAIL. |
| 6. Forearm slopes up from one elbow to the hand; no wrist gap | FAIL | The sleeve hangs down at x 46–48 to y 53–54. The skin shape slopes up and to the left from (45, 53) to (42, 51), with no gap at the sleeve. But it is a hand, not a forearm in a sleeve. I see no distinct elbow. |
| 7. Body height, torso width, soles, ground point | PASS | Outside the mask. Bounding box (21, 16)–(56, 67) in both frames. |
| 8. Colours and shapes outside the mask | PASS | 177 changed pixels, all inside the mask. 0 changed pixels outside the mask. |
| Keep 5. Colours, transparency, 80 × 80 canvas | PASS | 80 × 80 RGBA, alpha 0 or 255. All new colours are in `palette-a-clean.png`. |
| Forbidden 1–5 | PASS | No new character, no #76 frame, no low rifle pose from the reference, the stock stays at the shoulder, the muzzle ends at its start row (y 57 outline), no muzzle flash, no whole-frame recolour. |

## Appearance checks (1× first)

| Check | Pass/fail | What I see |
| --- | --- | --- |
| A1. Rifle recognisable at 1× | FAIL | At 1× I see a lighter grey shape below the stock with a small light point at the bottom. It is a little clearer than the start, but I cannot say "rifle" without the 4× view. |
| A2. Ready pose at 1× (towards the viewer, slightly down) | FAIL (narrow) | The stock is at the shoulder and the rifle does not point at the ground. The muzzle shows at 4×. At 1× the direction is not clear. |
| A3. Bent arm in a sleeve at 1× and 4× | FAIL | At 4× the sleeve goes straight down and ends in a skin shape. I see no elbow and no sleeve-coloured forearm. |
| A4. Forearm thickness | PASS (narrow) | No long, thin strip. The skin shape is 3 px high, as thick as the sleeve end. |

## Summary

Attempt 2 is better than attempt 1 on Check 3 (now 1–2 px) and keeps the stepped rifle outline and the dark muzzle. But it fails Check 5, Check 6, A1 and A3. I expect a REWORK. The spec budget (6 generations) is now used. I did not start more generations.

My recommendation for the next step: PixelLab inpaint at 80 × 80 px does not draw a readable front-facing rifle or a sleeve forearm from a rough guide. Two options:

1. Permit a larger cleanup budget (for example 30 px) so that the operator can fix the arm and the hand contact on the best PixelLab variant.
2. Change the pose: a rifle at a small diagonal (stock at the shoulder, muzzle down and to screen right). PixelLab draws a diagonal rifle better than a front view (see attempt 1 v3), and a diagonal is easier to see at 1×. This needs a new spec from Astra, because Forbidden 2 and Change 1 now prevent it.

The log line in `docs/log/CHANGELOG.md` is not added here, because this task permits output only in `docs/design/visual/candidates/issue-79/`. Claude adds it when a candidate is approved.
