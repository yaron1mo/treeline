# Issue #102 — armoured recruit, straight key frame — attempt 1

Operator: Claude (pixel artist operator). Spec: "Art step spec (Astra)". Attempt 1 of 1 (the issue sets one attempt).

## Result

- Selected frame: **variant 2, seed 10202**.
- File: `armoured_recruit/straight-ready-01.png` (80 × 80, transparent, 28 colours, 0 off-palette pixels).
- Compare sheet: `armoured_recruit/compare.png`.
- Other files in `armoured_recruit/`: `guide.png`, `mask.png`, `variant-<v>-attempt-1-raw.png` (raw PixelLab output), `variant-<v>-attempt-1-converted.png` (after the mask merge and the palette conversion).
- Scripts: `scripts/` (guide and mask, PixelLab calls, compare sheet). The scripts read the token from the environment. They do not contain the token.
- No walk. No GIF. The spec does not ask for them in this step.

## Files that I used

1. Start: `docs/design/visual/approved/recruit/final/straight-ready-01.png`.
2. Palette: `docs/design/visual/approved/palette-a-clean.png`.

## Guide and mask (made by script, no final pixels)

- **Guide** (`guide.png`): a copy of the start. I removed all old torso, rifle and rifle-hand pixels in rows 47–63 (not the snout). Then I put flat blocks from the approved palette:
  - olive ellipse (82,82,63) for the belly, x 18–61, rows 45–61 (widest just above the hips);
  - dull metal blocks (98,95,95) on the shoulders, x 14–23 and 56–65, rows 46–52;
  - brown sleeve blocks (138,109,76) with a step at row 56 (elbow);
  - pink hand blocks (203,135,124) outside each hip, x 12–16 and 63–67, rows 60–63;
  - brown groin plate (107,83,67), x 35–45, rows 58–62; leg blocks (91,68,58) above the boots.
  - The full guide figure is 56 px wide (x 12–67). The head and boots stay as in the start. No outline, no shading.
- **Mask** (`mask.png`, 80 × 80, black and white): white = old rifle, rifle hands, sleeves, torso, new plates and blocks, plus a 2 px margin. The protected parts are cut out of the white area: all start pixels in rows 20–46 (helmet, ears, eyes), the pink snout pixels (rows 44–51, x 35–46), and the boots (rows 64–73, x 31–48).

## PixelLab calls

Balance before: **1535.6** generations. Balance after: **1505.5** generations. Spend: **30.1** generations (budget: 30.1).

| # | Tool | Settings | Cost |
|---|---|---|---|
| 1 | `POST /v2/inpaint-v3` | seed 10201 | 10 gen |
| 2 | `POST /v2/inpaint-v3` | seed 10202 | 10 gen |
| 3 | `POST /v2/inpaint-v3` | seed 10203 | 10 gen |
| 4 | `POST /v2/reduce-colors` | 3 frames in 1 call, `palette_image` = `palette-a-clean.png`, `dithering` = `"none"` | 0.1 gen |

Body of calls 1–3 (only `seed` changes). I sent the values of the spec without a change:

- `description`: "Pixel art, 1 px dark outline, 2–3 tones, dirty helmeted pig recruit facing the viewer, slight top-down tilt, upper-left light. A broad olive carrier curves over a very fat belly. Dull shoulder plates end above bent elbows. Empty pink hands hang beside the hips. A short groin plate hangs below the belly. Heavy forward stance, clear at small size, unarmed."
- `inpainting_image` = `guide.png` (80 × 80)
- `mask_image` = `mask.png` (80 × 80)
- `context_image` = approved `straight-ready-01.png` (80 × 80). Note: the API schema marks `context_image` as "deprecated". The API accepted it.
- `crop_to_mask` = true, `no_background` = true
- No prompt enhancer. No `init_image_strength`, no style weight, no negative description (the spec says "unsupported; omit").

After calls 1–3, I put each returned edit on a copy of the start, inside the white mask area only. Transparent pixels in the edit stay transparent. Then I sent the 3 full frames to call 4.

Hand or script cleanup after PixelLab: **0 pixels**.

## The 3 variants (after conversion)

| Variant | Seed | What PixelLab made | Decision |
|---|---|---|---|
| v1 | 10201 | Round olive belly, good fat shape. No shoulder plates. Arms are thin brown strips with a small fist. Camo fabric below the belly, groin plate is weak. | Reject: no shoulder plates (Change 4, Check 6); thin-strip arms (Forbidden 4). |
| v2 | 10202 | Wide olive plate carrier with seams, metal shoulder plates, brown sleeves, pink hands at the hips, dark groin plate. | **Selected.** Best match to the Appearance checks. |
| v3 | 10203 | Round belly. Arms are very large pink lumps with no sleeve. No shoulder plates. | Reject: lump arms (Forbidden 4), no shoulder plates. |

## Spec checks (selected frame v2, seed 10202)

| # | Check | Result | Note |
|---|---|---|---|
| 1 | Facing the viewer; helmet, ears, snout keep the source shapes | PASS | These pixels are outside the mask. Only the palette conversion changed their colour a little. |
| 2 | Same helmet top and lowest sole (rows 20–73) | PASS | Start: rows 20–73. Result: rows 20–73. |
| 3 | Ground marks coincide; boots and sole contacts match | PASS | Ground point x 39.5, row 73 in both. Boots are outside the mask. |
| 4 | Width 55–60 px (source 36) | PASS | 56 px (x 12–67). |
| 5 | Hands empty at 1×; no rifle fragment at 4× | PASS | No rifle pixel at the cheek, chest, or between the hands. |
| 6 | Belly plate, shoulder plates, groin plate distinct at 1×; each shoulder plate ends above its elbow at 4× | PASS (weak) | Plates are distinct at 1×. The plates end at row ~52, above the sleeve. The elbow bend is small (see known faults). |
| 7 | 80 × 80, transparent, ≤ 31 colours, 0 off-palette | PASS | 80 × 80, transparent background, 28 colours, 0 off-palette pixels, 0 semi-transparent pixels. |

## Appearance checks (at 1× and 4×)

| # | Question | Answer | Note |
|---|---|---|---|
| 1 | Round belly makes the pig look fat without the shoulder plates? | YES (weak) | The carrier is about 44 px wide with a curved lower edge. It looks wide and heavy. It looks more like a wide vest than a round belly. v1 and v3 have a rounder belly, but they fail other checks. |
| 2 | Each arm from shoulder to elbow to empty hand, no lump, no thin stick? | YES (weak) | The sleeve is 3–4 px wide and goes down and out to the hand. The elbow bend is very small. |
| 3 | Armour rests on the belly, enough leg to support the weight? | YES | Short legs are visible between the groin plate and the boots. |
| 4 | Ready to push forward slowly, weight over the boots? | YES | Wide, low stance. The boots are the same as the start. |
| 5 | Low helmet, floppy ears, dirty pink snout read as the recruit? | YES | These parts are protected by the mask. |

## Known faults (for Astra and Yaroslav)

1. The two pink hands have no dark outline on their outer and lower edges. The sides of the carrier also have only a dark olive edge, not a black outline. This is against Keep 5 ("1 px dark outline"). A fix needs more than 10 pixels, so I did not fix it by hand.
2. The elbow bend is small. The arms read as one slanted line from the plate to the hand.
3. The belly reads as a wide, flat-fronted carrier. It reads less round than in v1 and v3.
4. The start file has 911 colours and 1212 off-palette pixels (spec Assumption 3). The palette conversion changed the colours of the protected head and boots a little. At 1× and 4× they look the same.

## What PixelLab did well

- It followed the guide blocks well: position, width (56 px) and the main parts (plates, sleeves, hands, groin plate).
- It kept the style of the recruit: the same dirty olive tones, the same pixel density, light from the upper left.
- It removed all rifle parts. No variant has a weapon.
- The mask kept the head and boots safe. The ground point and the rows did not move.
- `reduce-colors` put all 3 frames on the approved palette in one call (0.1 gen), with 0 off-palette pixels.

## PixelLab limits that I saw

- With the same prompt and guide, the 3 seeds gave very different arms: thin strips (v1), good sleeves (v2), large pink lumps (v3). The arm shape is not stable.
- It did not always add a black outline at the new outer edges (hands and carrier sides).
- It did not draw a clear bend at the elbow, although the guide has a step at row 56 and the prompt says "bent elbows".
- Two of 3 seeds ignored the grey shoulder blocks and the prompt text "Dull shoulder plates".
- The Pro inpaint has no strength or negative-description field. Thus, I cannot tell it to stay nearer to the guide.

## Next step

Astra review, then Yaroslav decides. No second attempt and no walk call in this step.
