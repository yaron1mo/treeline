# Report: issue #92, attempt 2 (pixel artist operator)

## Summary

PixelLab drew 3 new variants with Pro inpaint (`/v2/inpaint-v3`), seeds 9204–9206 (`rework_only` of the spec).
The selected variant is **v3, seed 9206** (`straight-stock-9206.png`).
In v3 the stock is a straight 3 px bar (1 dark side pixel, 2 light top pixels) on rows 46–49. It continues into the receiver with one 1 px step on row 50. The old crooked stock is gone. The muzzle–receiver line crosses the stock on all its rows.
Known weak point: the stock runs straight down for 4 rows, but the receiver steps 1 px every 2 rows. Thus the stock is a little steeper than the receiver (see check 3).

## Rework points (Astra review, attempt 1) and what I did

| # | Astra point | What I did |
|---|---|---|
| 1 | Start the guide from `straight-ref-80.png`. Mask black over the helmet rim, hands, outer shoulder and original transparent pixels. | New `guide.png` is a copy of the start file. New `mask.png`: white only on rows 46–51, x 28–33 (rows 50–51: x 29–33), and only on pixels that are opaque in the start file. Rows 44–45 (helmet rim and the dark row under it), rows 52 and lower (hands), x ≤ 27 (outer shoulder outline) and all transparent pixels are black. 34 white pixels. |
| 2 | Restore transparency at (28,45), (27,46), (26,47). | These 3 pixels are black (protected) in the new mask. They are transparent in all 3 new results (I checked the alpha: 0). |
| 3 | Shift the whole stock about 1 px toward screen right on rows 46–47 of the guide. | Guide rows 46–47: side x 30, top x 31–32 (attempt 1: side x 29, top x 30–31). Rows 48–49: side x 30, top x 31–32. I also painted the old stock pixels outside the new block ((28,47), (29,47), (28,48), (29,48), (28,49), (29,49)) with the uniform brown (104,76,51), sampled at (27,48). Thus PixelLab does not see the old stock position. |
| 4 | Stock width = receiver width at the joint; regular steps through the joint. | The guide block is 3 px wide, the same as the receiver body on rows 50–51 (side x 31, top x 32–33). |
| 5 | Generate seeds 9204–9206 with the revised guide. | Done (calls 1–3 below). |
| 6 | Select a frame only if the clean 1× view shows one straight rifle; confirm at 4× that the line divides the stock through its middle. | v3 (9206) is the only variant that shows one straight rifle at 1×. At 4× the line goes through the stock on rows 46–49 (details in check 1). |

## Budget

| Item | Generations |
|---|---:|
| Balance before attempt 2 (`GET /v2/balance`) | 1712.2 |
| 3 × `inpaint-v3` (10 each) | 30 |
| 1 × `reduce-colors` (3 layers) | 0.1 |
| Balance after attempt 2 | 1682.1 |
| **Used in attempt 2** | **30.1** |
| **Used in the step (attempt 1 + attempt 2)** | **60.2 of 70** |

## Inputs

- Start and context image: `docs/design/visual/approved/recruit/yaroslav-ref/straight-ref-80.png` (80 × 80).
- Guide (`guide.png`, 80 × 80): see rework point 3. Flat blocks only: side colour (63,56,49) sampled at (31,52), top colour (136,124,117) sampled at (33,52). No outline, no shading. The blocks stop at the receiver (row 50).
- Mask (`mask.png`, 80 × 80): see rework point 1. The 32 × 32 work area is x 16–47, y 34–65; it contains protected black pixels.
- The attempt 1 guide and mask are kept as `guide-attempt-1.png` and `mask-attempt-1.png`.

## PixelLab calls

All calls used the REST v2 API, with the code of the spec "PixelLab plan". The field values are the values of the spec, not changed.

### Calls 1–3: `POST /v2/inpaint-v3`

- `description` (exact text):
  `Pixel art, 1 px dark outline, 2–3 tones, limited palette, zombie pig soldier, olive helmet, pink snout, front view, slight top-down tilt. Short grey buttstock at screen-left shoulder, centred on muzzle–receiver line, even pixel steps, clear at small size. Avoid bent or offset stock, shoulder bulge, moved muzzle, changed hands.`
- `inpainting_image`: `guide.png` (80 × 80)
- `mask_image`: `mask.png` (80 × 80)
- `context_image`: the start file (80 × 80)
- `crop_to_mask`: true, `no_background`: false
- `seed`: 9204 (call 1), 9205 (call 2), 9206 (call 3)
- Cost: 10 generations each (job `usage.generations` = 10).

| Variant | Seed | Job ID | Raw file |
|---|---|---|---|
| v1 | 9204 | 2ede9828-35d5-41a6-ae0d-d3251212d073 | `variant-1-attempt-2-raw.png`, `raw/straight-stock-9204.png` |
| v2 | 9205 | 6b8234fc-7368-4bcc-b963-c3051fb1e88a | `variant-2-attempt-2-raw.png`, `raw/straight-stock-9205.png` |
| v3 | 9206 | 4525fcb0-195a-4504-ad7f-6fa35ffe0539 | `variant-3-attempt-2-raw.png`, `raw/straight-stock-9206.png` |

`raw-beside-guide.png` shows the guide, the mask and the 3 raw returns at 4×.

### Call 4: `POST /v2/reduce-colors`

- `images`: 3 layers in seed order (9204, 9205, 9206). Each layer is 80 × 80, transparent, with only the 34 white-mask pixels of the raw return. No white fill was in the mask this time (the mask has no transparent pixels), so I removed no pixels.
- `palette_image`: `docs/design/visual/approved/palette-a-clean.png`
- `dithering`: `none`
- Cost: 0.1 generations. Result: 13 colours.

I put each returned patch at its original coordinates on a copy of the start frame (`straight-stock-<seed>.png`). Pixels outside the mask: 0 changed in all 3 results.

### Cleanup by hand

1 pixel, on v3 only: (33,47) changed from (120,101,74) to (38,32,23), the dark outline colour that PixelLab used on the same stock. Reason: an outline gap. The light stock top touched the tan cheek with no outline on this row (the rows below have the outline at x 33). Total: 1 of the 10 allowed pixels.

## Result per variant (1× first, then 4×)

| Variant | What PixelLab drew | Decision |
|---|---|---|
| v1 (9204) | A light beige-grey blob, about 4 px wide on rows 47–49, with no clear side face. It does not continue the receiver line. At 1× it looks like a lump on the shoulder. | Reject (Appearance 1 and 2, Forbidden 4) |
| v2 (9205) | A dark grey wedge with a light patch, about 4 px wide on rows 47–49. The light top and the dark side are mixed. At 1× it reads as a dark patch on the shoulder. | Reject (Appearance 1 and 2) |
| v3 (9206) | A straight stock: dark side at x 30, light top at x 31–32 on rows 46–49, then the receiver at x 31 / 32–33 on rows 50–51. PixelLab put the uniform brown (107,83,67) on the old stock position (x 28–29). | **Selected** |

## Checks (on `compare.png`, v3, seed 9206)

Line: muzzle centre (36.5,60.5) to receiver middle (33.0,52.5), the same 2 points as attempt 1, on both copies. Line x by row: 46 → 30.2, 47 → 30.6, 48 → 31.0, 49 → 31.5. Stock body (side + top) is x 30–32 on these rows, middle x 31.

| # | Check | Result | Note |
|---|---|---|---|
| 1 | At 1×, the line from the muzzle centre through the receiver centre crosses the middle of the buttstock | PASS | The line crosses the stock body on all 4 rows. Distance from the stock middle: row 46 0.8 px, row 47 0.4 px, row 48 0.0 px, row 49 0.5 px. Attempt 1: the line crossed only the right (light) edge. |
| 2 | The marked 4× pair shows the same line on both rifles; the result brings the stock onto it | PASS | Same 2 points on both copies. Start: the stock is left of the line (light pixels at x 29–31 on row 47, x 30 on row 48, a black gap at (30,49)). Result: the stock sits on the line. |
| 3 | Regular edge steps through the joint; no sideways step where the stock meets the receiver | PASS (weak) | No sideways step: the light top goes x 31–32 (rows 46–49) → x 32–33 (rows 50–51) → x 33–34 (rows 52–53). But the stock run is 4 rows long and the receiver runs are 2 rows long, so the stock is a little steeper than the receiver. This comes from rework point 3 (rows 46–47 moved right, rows 48–49 already at x 30). |
| 4 | Muzzle at the same point beneath the snout; same pitch and visible faces | PASS | Outside the mask; 0 pixels changed. |
| 5 | Hands touch the same parts; elbows and outer shoulder keep their shapes | PASS | Outside the mask; 0 pixels changed. The shoulder outline (x 26–27, rows 47–48) is protected. |
| 6 | Helmet, face, ears, uniform: same shapes and colours by eye | PASS (note) | Helmet rim (row 44) and row 45 are protected. In the mask, (32,46) changed from tan (cheek edge) to light stock grey, and (33,47) from brown to outline, because the stock moved 1 px right. At 1× the face looks the same; at 4× the cheek edge under the helmet is 1 px narrower on rows 46–47. |
| 7 | Helmet top and boot soles on the same rows; same feet and ground point | PASS | Opaque bounding box x 22–57, y 20–73 in both frames (figure 36 × 54). |

### Appearance checks (v3)

| # | Check | Result | Note |
|---|---|---|---|
| 1 | One straight rifle at 1× | PASS | The light top line goes from the shoulder to the muzzle without a break. The stock and the receiver read as one object. The stock grey (130,118,102) after A-clean is very near the receiver grey (136,124,117). |
| 2 | Stock rests on the shoulder; no gap, lump or dark patch | PASS | The stock is 3 px wide, the same as the receiver. The old stock position is uniform brown, so there is no lump. No transparent gap. |
| 3 | Soldier holds the rifle with both hands; no stretched or swollen arm | PASS | Arms and hands are outside the mask. |
| 4 | Pose reads as facing the viewer | PASS | The muzzle and the short rifle body did not change. |

### Keep and Forbidden

| Item | Result | Note |
|---|---|---|
| Keep 1–7 | PASS | Outside the mask 0 pixels changed; the 3 pixels of rework point 2 are transparent. Keep 1: see check 6 note (2 cheek-edge pixels in the mask). |
| Forbidden 1 (new recruit from text) | PASS | Inpaint from the start file. |
| Forbidden 2–3 (muzzle moved, rifle across chest or at hip) | PASS | Muzzle and receiver below row 51 are outside the mask. |
| Forbidden 4 (wider stock, shoulder bulge, longer arm) | PASS | Stock 3 px wide; shoulder outline unchanged. |
| Forbidden 5 (hand-painted correction, copied guide) | PASS (note) | PixelLab drew the stock, the brown fill and the outlines. v3 keeps the guide block position and colours closely (the side pixel became (56,49,37), the top (130,118,102) after palette reduction). The 1 cleanup pixel is the only hand edit. |

**Total: attempt 2 passes all checks.** Check 3 and check 6 have notes (see above).

## What PixelLab did well

- With a mask that has no transparent pixels, Pro inpaint made no white background fill (attempt 1 problem solved).
- Outside the mask, 0 pixels changed in all 3 variants.
- When the old stock position was painted over in the guide, v3 followed the new stock position and filled the old position with the uniform brown.
- v3 kept the 3 px width and kept a dark outline right of the stock on rows 48–49.

## What PixelLab could not do (limits)

- 2 of 3 seeds ignored the guide shape: v1 drew a light blob, v2 a dark wedge. The flat guide is a weak control at this small mask size (34 pixels).
- PixelLab did not make the stock steps more regular than the guide. It copied the 4-row straight run of the guide. It does not correct the perspective by itself.
- PixelLab did not add an outline between the stock top and the tan cheek on row 47 (1 cleanup pixel).
- `reduce-colors` to A-clean changes the stock greys a little (A-clean has no (136,124,117)). The difference to the receiver is small at 1×.

## Files

| File | Content |
|---|---|
| `straight-stock-9204.png`, `straight-stock-9205.png`, `straight-stock-9206.png` | Attempt 2 results (80 × 80, transparent). Selected: `straight-stock-9206.png`. |
| `raw/straight-stock-920<4–6>.png`, `variant-<v>-attempt-2-raw.png` | Raw PixelLab returns. |
| `guide.png`, `mask.png` | Attempt 2 guide and mask. |
| `compare.png` | Start (left) and selected result (right): 1×, 4× clean, 4× with the centre line. |
| `compare-attempt-2.png` | start, guide, v1, v2, v3 at 1×, 4× clean and 4× with the centre line. |
| `raw-beside-guide.png` | Guide, mask and the 3 raw returns of attempt 2 at 4×. |
| Attempt 1 files | `REPORT-attempt-1.md`, `compare-attempt-1.png`, `compare-9203-attempt-1.png`, `raw-beside-guide-attempt-1.png`, `guide-attempt-1.png`, `mask-attempt-1.png`, `straight-stock-920<1–3>.png`. |
