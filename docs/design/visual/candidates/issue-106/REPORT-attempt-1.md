# Issue #106 — commander, straight key frame — attempt 1

Operator: Claude (pixel artist operator). Spec: "Art step spec (Astra)". Attempt 1. The issue sets 1 try with 3 variants.

## Result

- Selected frame: **variant 2, seed 10602**.
- File: `straight-ready-01.png` (80 × 80, transparent, 27 colours, 0 off-palette pixels, 0 semi-transparent pixels).
- Compare sheet (spec output): `compare.png`. Recruit on the left, commander on the right. Row 1 at 1×, row 2 at 4×, background `#6b7a4a`, nearest neighbour.
- Variant sheets (run rule 2): `compare-variants-attempt-1.png` (start | guide | v1 | v2 | v3, after `reduce-colors`) and `compare-variants-attempt-1-raw.png` (the same, with the raw PixelLab output). Each sheet has a 1× row and a 4× row.
- Raw PixelLab output: `variant-<v>-attempt-1-raw.png`. After the palette call: `variant-<v>-attempt-1-reduced.png`.
- Guide and mask: `guide.png`, `mask.png`.
- Scripts: `scripts/` (guide and mask, PixelLab calls, cleanup, sheets). The scripts read the token from the environment. They do not contain the token.
- No GIF. The spec says to omit it.
- I did not change `docs/log/CHANGELOG.md`. The run rule says to write output only in this folder. Claude must add the changelog line at review or merge.

## Files that I used

1. Start: `docs/design/visual/approved/recruit/final/straight-ready-01.png`.
2. Style (`context_image`): `docs/design/visual/approved/recruit/a-clean/straight-walk-01.png`.
3. Palette: `docs/design/visual/approved/palette-a-clean.png`.

## Guide and mask (made by script, flat blocks only)

**Guide** (`guide.png`): a copy of the start. I made all old pixels inside the mask transparent. Then I put flat blocks from the approved palette:

1. Cap: a broad olive crown (`#52523f`), rows 20–37, x 24–55 at the widest. Row 20 stays the top row. A light block (`#827666`) at the top left. A dark underside (`#444132`). A dark band (`#444132`) and a dark peak (`#262017`), x 33–47, rows 38–44. Pink head skin (`#ad594a`) beside the band and peak. A small gold diamond (`#b79239`), 2-4-2 px.
2. Tusks: 4 light pixels (`#ddc9b9`) at (34, 49–50) and (46, 49–50), outside the snout.
3. Jacket: olive block x 27–52, rows 46–60, darker on the right (light from the top left). Brown belt (`#6b5343`), rows 57–58, with a gold buckle. Brown trousers, rows 62–63, above the legs.
4. Screen-left arm: olive upper arm x 23–28, rows 47–56. A darker forearm goes up and in to a pink hand (`#cb877c`) beside the snout. Radio: grey body (`#625f5f`) with black sides, x 30–33, rows 42–47. Antenna: 1 black px column, x 31, rows 38–41.
5. Screen-right arm: olive sleeve x 53–57, rows 47–58, dark cuff on row 59, pink hand x 53–56, rows 60–62.

**Mask** (`mask.png`, 80 × 80, black and white, 1269 white px): white = the old helmet, vest, rifle and arms plus a 2 px margin, and every pixel where the guide differs from the start. White does not go above row 20. Black (protected): the pixels of the two ears (rows 34–46), the eyes row (row 45, x 34–47), the snout (x 35–45, rows 46–51), and all rows from 64 down (legs, boots, gap between the boots). The tusk sites are white, but they touch the jacket area, so they join the large white area.

## PixelLab calls

Balance before: **1505.5** generations. Balance after: **1475.4** generations. Spend: **30.1** generations (budget: 30.1).

| # | Tool | Settings | Cost |
|---|---|---|---|
| 1 | `POST /v2/inpaint-v3` | seed 10601 | 10 gen |
| 2 | `POST /v2/inpaint-v3` | seed 10602 | 10 gen |
| 3 | `POST /v2/inpaint-v3` | seed 10603 | 10 gen |
| 4 | `POST /v2/reduce-colors` | 3 raw frames in 1 call, `palette_image` = `palette-a-clean.png`, `dithering` = `"none"` | 0.1 gen |

Body of calls 1–3 (only `seed` changes). I sent the spec values without a change:

- `description`: "Pixel art, dark 1 px outline, 2–3 tones, pink boar officer, front view, slight top-down tilt. Broad dirty-olive peaked cap, diamond badge, two small tusks, wider olive jacket, brown belt. Screen-left hand holds a dark rectangular radio beside snout, short antenna upright. Screen-right arm hangs naturally, hand empty. Unarmed, clear silhouette at small size."
- `inpainting_image` = `frame(guide.png)` (80 × 80)
- `mask_image` = `frame(mask.png)` (80 × 80)
- `context_image` = `frame(a-clean/straight-walk-01.png)` (80 × 80). Note: the API schema marks `context_image` as "deprecated". The API accepted it.
- `seed` = 10601 / 10602 / 10603, `no_background` = true, `crop_to_mask` = true.
- No prompt enhancer. No init strength, no style weight, no negative description (the spec says "omit").

All 3 jobs completed. Each job reported 10 generations. The `reduce-colors` call returned 30 colours over the 3 frames.

## Cleanup after PixelLab (10 pixels, the limit)

All edits are in `scripts/cleanup.py`.

1. 5 px outline (`#262017`) at the sides of the screen-right hand, where PixelLab left no outline: (57,59), (57,60), (57,61), (52,60), (52,61).
2. 4 px to round the lower corners of that hand: (53,62), (56,62) to outline; (53,63), (56,63) to transparent.
3. 1 px tusk (`#ddc9b9`) at (34,48). PixelLab left the left tusk at 1 px and the right tusk at 4 px.

## The 3 variants (after `reduce-colors`)

| Variant | Seed | What PixelLab made | Decision |
|---|---|---|---|
| v1 | 10601 | Broad crown. The peak and the band are almost the same dark as the crown, so the cap reads as a dome at 1×. The eyes show under the brim, as on the recruit. The radio and the hand are clear. Small pink hand under the right cuff. | Reject: at 1× the cap looks like a helmet (Appearance check 1, Check 4). |
| v2 | 10602 | Broad crown, a clear dark peak and band, badge on the band. Pink forehead under the peak. Grey radio with a black antenna on pink skin. The hand wraps the radio below. | **Selected.** Best match to the Appearance checks. |
| v3 | 10603 | Clear cap and peak. PixelLab drew a second pair of eyes and a new frown on the forehead, above the kept eyes. | Reject: the face is redrawn and the expression changes (Forbidden 1, Check 2). |

## Spec checks (selected frame v2, seed 10602, after cleanup)

| # | Check | Result | Note |
|---|---|---|---|
| 1 | Cap top and helmet top align; boot soles align; gap between boots in place | PASS | Start: rows 20–73. Result: rows 20–73. Rows 64 and below are outside the mask. |
| 2 | Faces the viewer; eyes, snout, ears, expression match the recruit | PASS | Eyes, snout and ears are outside the mask. The new forehead has small dark brow pixels. The expression is a little sterner. |
| 3 | Two small tusks flank the snout; radio leaves both nostrils visible | PASS | Left tusk 2 px (1 px is cleanup), right tusk 4 px. The tusks are small. The nostrils are outside the mask. |
| 4 | Broad olive crown, dark peak, 1 plain diamond badge | PASS (weak) | Crown and peak are clear. The badge is 2-4-2 px. At 4× it can look like a small plus sign. At 1× it is a gold dot. |
| 5 | Jacket wider than the recruit's torso; belt across the waist; no armour plates | PASS | Total width 36 px (x 22–57), the same as the recruit because the ears set the width. The jacket is wider. |
| 6 | Screen-left hand holds the radio beside the snout; antenna above the hand | PASS | Antenna: black, x 31, rows 36–41, on pink skin. |
| 7 | Screen-right arm hangs; empty hand meets the sleeve at the wrist | PASS (weak) | The hand starts at the cuff. The hand is a flat 4 × 3 block. PixelLab did not reshape it (see limits). |
| 8 | Belt and hands free of weapons, rifle parts, holsters | PASS | No rifle pixel is left. |
| 9 | At 4×, new outlines, colour blocks and highlights match the recruit's style | PARTIAL | Outline and tones match. The new cap and jacket are flatter and cleaner than the recruit's noisy camo texture. The screen-right arm has almost no shading. |

Frame data: 80 × 80, transparent, 27 colours, 0 off-palette pixels, 0 semi-transparent pixels.

## Appearance checks (at 1× and 4×)

| # | Question | Answer | Note |
|---|---|---|---|
| 1 | Cap and hand beside the snout read as an officer speaking? | YES | The peaked cap is the largest shape. The raised hand at the snout reads as "talks into a radio". |
| 2 | Radio body and antenna visible at 1×; looks unarmed? | YES (weak) | The radio is a dark mark beside the snout at 1×. The antenna is 1 px wide. It is clear at 2× and 4×, but it is hard to see at 1×. Risk: a dark object raised to the face can look like a small pistol to some players. |
| 3 | Face still the recruit's kind of pig; tusks leave the expression clear? | YES | Same eyes, snout, ears and snot. |
| 4 | Both arms natural; bent elbow close; no swollen, long or thin arm? | YES (weak) | The bent arm is good. The hanging arm is straight and stiff, with a square hand. It is not swollen or thin. |
| 5 | Wider jacket sits naturally above the original boots; balanced? | YES | The jacket ends at the belt. The trousers join the original legs. |

## What PixelLab did well

- It kept every protected pixel. 0 pixels changed outside the mask in all 3 raw outputs.
- It turned the flat cap blocks into a shaded peaked cap with a dark peak and band (v2, v3). It put the badge on the band by itself.
- It drew a hand that wraps the radio and added a forehead under the cap.
- `inpaint-v3` with `crop_to_mask` kept the top row (20) and the bottom row (73).

## What PixelLab could not do (limits)

- It follows the guide blocks very closely. 78–89 % of the masked pixels stay near the guide colour. Only 138–285 of 1269 masked pixels changed strongly. The result is only as good as the guide.
- It did not reshape the flat screen-right arm and hand (all 3 seeds). The hand stayed a 4 × 3 block without side outline. I fixed the outline with cleanup pixels.
- It does not keep a face that is partly in the mask. In v3 it drew a second pair of eyes above the kept eyes.
- It made the tusks uneven (1 px and 4 px in v2).
- It did not copy the recruit's noisy texture from the `context_image` to the new cap and jacket.
- `reduce-colors` snapped the protected recruit pixels to the palette too (355 pixels outside the mask changed colour a little). They look the same at 1× and 4×.

## Questions for Astra and Claude

1. The badge is a 2-4-2 px diamond. At 4× it can look like a plus sign. Is this acceptable, or must a later step make it a clear rhombus?
2. The 1 px antenna is hard to see at 1×. A later step can make it 2 px wide or 1 px longer, if you want it.
