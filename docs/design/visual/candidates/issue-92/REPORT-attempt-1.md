# Report: issue #92, attempt 1 (pixel artist operator)

## Summary

PixelLab drew 3 variants with Pro inpaint (`/v2/inpaint-v3`). The selected variant is **v3, seed 9203** (`straight-stock-9203.png`).
v3 makes the light top edge of the stock a regular staircase into the receiver. The stock body stays about 1 px to the left of the muzzle–receiver line.
Thus check 1 (the main check) does not fully pass. Use the `rework_only` seeds with a changed guide (see "Proposal").

## Budget

| Item | Generations |
|---|---:|
| Balance before (`GET /v2/balance`) | 1742.3 |
| 3 × `inpaint-v3` (10 each) | 30 |
| 1 × `reduce-colors` (3 layers) | 0.1 |
| Balance after | 1712.2 |
| **Used in attempt 1** | **30.1 of 70** |

## Inputs

- Start and context image: `docs/design/visual/approved/recruit/yaroslav-ref/straight-ref-80.png` (80 × 80).
- Guide (`guide.png`): a copy of the start frame. I put flat blocks on rows 45–48: 1 side pixel (colour (63,56,49), sampled at (31,52)) and 2 top pixels (colour (136,124,117), sampled at (33,52)). Row 48: side x 30, top x 31–32. Rows 47 and 46: side x 29, top x 30–31. Row 45: side x 28, top x 29–30. The blocks stop at the receiver (row 49). No outline, no shading.
- Mask (`mask.png`): black 80 × 80. White (60 px): row 44 x 28–32, rows 45–46 x 27–33, row 47 x 26–33, rows 48–49 x 26–34, row 50 x 27–34, row 51 x 28–34. The work area of 32 × 32 px is x 16–47, y 34–65. The muzzle (rows 58–61), the hands (x 28–29 rows 52–56, and the lower hand), the snout (x ≥ 35) and the outer shoulder (x ≤ 25) are black.

## PixelLab calls

All calls used the REST v2 API. The field values are the values of the spec, not changed.

### Calls 1–3: `POST /v2/inpaint-v3`

- `description` (exact text):
  `Pixel art, 1 px dark outline, 2–3 tones, limited palette, zombie pig soldier, olive helmet, pink snout, front view, slight top-down tilt. Short grey buttstock at screen-left shoulder, centred on muzzle–receiver line, even pixel steps, clear at small size. Avoid bent or offset stock, shoulder bulge, moved muzzle, changed hands.`
- `inpainting_image`: `guide.png` (80 × 80)
- `mask_image`: `mask.png` (80 × 80)
- `context_image`: the start file (80 × 80). Note: the OpenAPI schema marks this field "deprecated", but the API accepted it.
- `crop_to_mask`: true, `no_background`: false
- `seed`: 9201 (call 1), 9202 (call 2), 9203 (call 3)
- Cost: 10 generations each (job `usage.generations` = 10).

| Variant | Seed | Job ID | Raw file |
|---|---|---|---|
| v1 | 9201 | 157aa513-e528-453f-b72a-8dc9edf36a21 | `variant-1-attempt-1-raw.png`, `raw/straight-stock-9201.png` |
| v2 | 9202 | bddb66ab-9152-4362-81c3-874cae2116bf | `variant-2-attempt-1-raw.png`, `raw/straight-stock-9202.png` |
| v3 | 9203 | 6dd9ce21-5e22-4846-9ba8-a4e64289e41e | `variant-3-attempt-1-raw.png`, `raw/straight-stock-9203.png` |

### Call 4: `POST /v2/reduce-colors`

- `images`: 3 layers in seed order (9201, 9202, 9203). Each layer is 80 × 80, transparent, with only the white-mask pixels of the raw return. I removed pure white (255,255,255) pixels where the start frame is transparent (background fill from `no_background: false`).
- `palette_image`: `docs/design/visual/approved/palette-a-clean.png`
- `dithering`: `none`
- Cost: 0.1 generations. Result: 13 colours.

I put each returned patch at its original coordinates on a copy of the start frame (`straight-stock-<seed>.png`).

### Cleanup by hand

1 pixel, on v3 only: (31,49) changed from (38,32,23) to (130,118,102), the colour PixelLab used at (31,48). Reason: a dark pixel broke the light top line at the joint. Total: 1 of the 10 allowed pixels.

## Result per variant (1× first, then 4×)

| Variant | What PixelLab drew | Decision |
|---|---|---|
| v1 (9201) | A wide, flat, light-grey slab (about 5 px wide) with no outline. It covers the black edge under the helmet on row 44. It looks like a shoulder bulge. | Reject (Forbidden 4, Appearance 2) |
| v2 (9202) | A white blob in the full mask. No stock. | Reject |
| v3 (9203) | A narrow stock with a dark outline and a light top edge. The top edge steps regularly into the receiver. | **Selected** |

## Checks (on `compare.png`, v3)

| # | Check | Result | Note |
|---|---|---|---|
| 1 | At 1×, the muzzle–receiver line crosses the middle of the buttstock | **FAIL** | The line crosses the stock, but on its right (light) edge. The stock middle is about 1 px left of the line on rows 46–47 (stock x 28–31, line at x ≈ 30.4–30.8). The start frame has almost the same offset. |
| 2 | The marked 4× pair shows the same line; the result brings the stock onto it | **PARTIAL** | Same line on both (muzzle centre (36.5,60.5), receiver middle (33.0,52.5)). The light top edge now follows the line. The stock body does not move onto it. |
| 3 | Regular edge steps through the joint, no sideways step | PASS | Top edge: x 29 (row 45), 29–30, 30–31, 31, 31, 32–33 (row 50). Needs the 1 px cleanup at (31,49). |
| 4 | Muzzle at the same point, same pitch and visible faces | PASS | Muzzle is outside the mask; pixels are the same. |
| 5 | Hands, elbows and outer shoulder keep their shapes | PASS | Outside the mask; pixels are the same. |
| 6 | Helmet, face, ears, uniform look the same | PASS | Row 44 (helmet bottom edge, in the mask margin) is now palette dark brown (44,37,28) in place of near-black. It looks the same at 1× and 4×. |
| 7 | Helmet top and boot soles on the same rows; same feet and ground point | PASS | Outside the mask; pixels are the same. |

### Appearance checks (v3)

| # | Check | Result | Note |
|---|---|---|---|
| 1 | One straight rifle at 1× | PASS (weak) | The stock and receiver read as one object. The stock is a little darker and bluer than the receiver because the A-clean palette has no match for the receiver grey. |
| 2 | Stock rests on the shoulder; no gap, lump or dark patch | PASS | No gap. The stock is 4 px wide at row 47, the same as the start. |
| 3 | Soldier holds the rifle with both hands; no stretched arm | PASS | Arms are outside the mask. |
| 4 | Pose reads as facing the viewer | PASS | The muzzle and short rifle body did not change. |

**Total: attempt 1 does not fully pass.** Check 1 fails and check 2 is partial.

## What PixelLab did well

- Pro inpaint kept every opaque pixel outside the mask exactly the same (0 changed pixels).
- v3 followed the guide: a narrow stock with an outline and a regular light top edge.
- The cost was as planned (10 per image).

## What PixelLab could not do (limits)

- With `no_background: false`, PixelLab fills transparent pixels with opaque white, also in the mask. In v2 the full mask became a white blob. In v1 and v3, 2–3 transparent mask pixels became white. The patch step removes them.
- The flat guide blocks are not a strong instruction. v1 ignored the 3 px width and drew a 5 px slab. v3 kept the old stock body position and only moved the light top edge.
- The model draws the stock from the old stock pixels in the mask, so the body stays near its old position (about 1 px left of the line).
- `reduce-colors` to A-clean changes the stock greys (the receiver grey (136,124,117) is not in A-clean), so the stock and receiver do not have the exact same grey.

## Proposal for the rework (for Astra)

1. Use `rework_only` seeds 9204–9206.
2. Make the guide stock body 1 px further right (side x 30, top x 31–32 on rows 46–47) and paint the old stock pixels at x 27–28 (rows 46–48) with the sleeve colour in the guide, so the model does not redraw the old position.
3. Use `no_background: true`, or keep the transparent pixels out of the mask, to stop the white fill.
