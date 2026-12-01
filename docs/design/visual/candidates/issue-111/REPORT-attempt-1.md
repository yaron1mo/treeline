# Issue #111, attempt 1: clean the approved armoured recruit key frames

Operator: Claude. Date: 2026-12-01. Branch: `art/issue-111`.

## Result

| File | Content |
|---|---|
| `straight-key-01.png` | Straight view, 96 × 96, RGBA. It is variant 1, raw PixelLab output. No hand edits. |
| `diagonal-key-01.png` | Front-left view, 96 × 96, RGBA. It is variant 1, raw PixelLab output. No hand edits. |
| `compare.png` | Columns: start, guide, v1, v2, v3. Each at 4× (nearest) and 1×. Field `#6b7a4a`. Ticks: yellow = helmet top row, cyan = boot bottom row (from the start file), red = centre x = 48. Right side: palette swatches and the swatches that the chosen result uses. |
| `variant-<v>-<view>-attempt-1-raw.png` | The raw PixelLab output of each run (v = 1, 2, 3). |

Hand edits: 0 pixels. PixelLab supplied every sprite pixel.

## PixelLab calls

I sent the spec values unchanged through REST v2. The spec sequence is PowerShell; I sent the same JSON bodies from Python (same endpoints, same fields, same values). The two tools do not take a text prompt or a mask, so there is no prompt text. The "Description for the operator" is not an API field.

One run = 2 calls:

1. `POST /v2/correct-pixelart`
   - `images`: [`straight-concept.png`, `diagonal-concept.png`] (original files, base64)
   - `strength`: `0.1`
   - Prompt: none (the tool has no prompt field). Mask: none. Reference: none.
2. `POST /v2/reduce-colors`
   - `images`: the 2 images from call 1
   - `palette_image`: `docs/design/visual/approved/palette-a-clean.png`
   - `dithering`: `"none"`
   - Prompt: none. Mask: none.

I did 3 runs (v1, v2, v3) with the same values, because the operator rules ask for 3 variants. The spec said "1 per view"; the 3 runs give the variants for the compare sheet.

| Run | correct-pixelart | reduce-colors |
|---|---|---|
| v1 | 0.1 generations | 0.1 generations |
| v2 | 0.1 generations | 0.1 generations |
| v3 | 0.1 generations | 0.1 generations |

Balance before: 1475.4 generations. Balance after: 1474.8 generations. Cost: **0.6 generations** (the spec planned 0.2; the extra 0.4 is for the 2 extra variants).

The guide in `compare.png` is a temporary overlay that I made with a script: flat colour blocks for helmet (blue), armour (grey), skin = snout, fists, belly (pink) and boots (brown). I used it only to compare shapes. I did not send it to PixelLab.

## Choice of variant

The 3 runs are almost the same (about 550 of 9 216 pixels differ per view). I chose **v1 for both views**:

- Straight v2 has a red pixel near the left eye.
- Diagonal v3 has a red spot on the snout bridge.
- v1 has neither. The eyes stay clear under the helmet rim.

## What PixelLab did well

- It kept the shape exactly. The silhouette, the helmet row, the boot row and the width of each row are the same as in the start file (the alpha channel did not change).
- `reduce-colors` put all colours on the attacker palette: 23 colours (straight) and 20 colours (diagonal), 0 colours outside the palette. The start files had about 2 700 colours.
- No dither pattern. The shading is now in flat colour groups.
- It did not redesign the pig: helmet, ears, eyes, snout, plates, belly, fists and boots stay in their positions.

## What PixelLab could not do (limits)

1. **Soft edges stay.** Both tools keep the alpha channel of the input unchanged. The start files have only about 120 fully opaque pixels; about 3 400 body pixels have alpha 250–254 and about 350 edge pixels have alpha 1–191. The results have the same alpha. The body looks solid at 1×, but the outer edge is a soft, partly transparent ring, not a crisp 1-pixel outline. `correct-pixelart` at strength 0.1 did not remove it. Neither tool has a setting for alpha.
2. **Contrast dropped a little.** The palette snap moved some mid tones to darker swatches. The armour is slightly darker and less separated than in the start, and the dark outline is less distinct against the dark armour.
3. `correct-pixelart` at 0.1 changed little by itself (the colour count after it was still about 2 650). Nearly all the clean-up came from `reduce-colors`.

## Checks (spec "Checks")

| # | Check | Straight | Diagonal | Note |
|---|---|---|---|---|
| 1 | Snout direction | PASS | PASS | Straight snout faces the viewer; diagonal points down and to screen-left. |
| 2 | Helmet top row within 1 px | PASS | PASS | Same row (straight 20, diagonal 21). |
| 3 | Boots on the same bottom row; centre between boots | PASS | PASS | Row 95 in both. Centre tick x = 48 is between the boots. |
| 4 | Shoulder and belly width within 1 px | PASS | PASS | Rows 45, 60, 75, 90: same left and right edge as the start. |
| 5 | Rim, snout, plates, belly, fists distinct at 4× | PASS | PASS | Plates are a little darker (limit 2). |
| 6 | Swatches in palette; clear groups, no dither | PASS (RGB) | PASS (RGB) | All RGB values are palette colours. The edge pixels are semi-transparent, so on the field they blend to colours outside the palette (limit 1). |
| 7 | Field shows around the body; no pale fringe or filled rectangle | PASS | PASS | No rectangle, no pale fringe. The edge is soft (dark, partly transparent), not pale. |
| Change 1 | Clean soft edges | FAIL | FAIL | Alpha soft edge stays (limit 1). |
| Change 3 | Crisp dark outer edge | PARTIAL | PARTIAL | Dark edge is present, but it is soft (alpha), not crisp. |

## Appearance checks

| # | Check | Straight | Diagonal |
|---|---|---|---|
| 1 | Low helmet and pink snout identify the same pig at 1×; eyes visible under the rim at 4× | PASS | PASS |
| 2 | Heavy, stands firmly on both boots at 1×; belly keeps its curve at 4× | PASS | PASS |
| 3 | Fists read as empty hands at 1×; arms join shoulders without a lump at 4× | PASS | PASS |
| 4 | Front-left pose clear at 1×; face, chest and boots face the same way at 4× | n/a | PASS |

## Known faults (visible at 4× only)

1. Soft, partly transparent outer edge (about 350 pixels per view). It comes from the approved concept. To fix it, a later step can set alpha to 0 or 255 (threshold), but that changes more than 10 pixels, so it is not an operator cleanup. Astra or Claude must decide.
2. Armour plates are slightly darker than in the start; the plate seams are less clear.
3. Small single-pixel colour noise on the belly scars and the shoulder plates.

None of these faults is in my opinion visible at 1× in motion.
