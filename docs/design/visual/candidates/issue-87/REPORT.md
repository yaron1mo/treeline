# Issue 87, attempt 1 (paid run): report (operator)

## Verdict: REWORK

No variant passes. PixelLab `inpaint-v3` returned the guide sketch almost without change. Variants v1 and v2 are identical to the guide after palette reduction (0 of 169 mask pixels differ). Variant v3 differs in 10 pixels at the bottom of the magazine only. Thus the "final pixels" are my flat guide blocks, not a PixelLab drawing. Hard rule 1 says the operator must not draw the final pixels. I do not save `straight-ready-01.png`.

The review candidate on the sheet is v1, labelled REWORK.

Earlier budget stops of this issue are in `REPORT-budget-stop-1.md` and `REPORT-budget-stop-2.md` (renamed, content not changed).

## Files

| File | Contents |
|---|---|
| `try-1/guide.png` | Corrected guide, 80 × 80 px (replaces the 39° guide of budget stop 2). |
| `try-1/mask.png` | Corrected mask, 80 × 80 px, 169 white px, x 32–50, rows 47–57. |
| `try-1/guide-sheet.png` | start, guide, mask at 4× and 1×. Saved before the paid calls. |
| `try-1/raw-01.png` … `raw-03.png` | Raw PixelLab frames, seeds 1187, 2187, 3187. |
| `variant-1-attempt-1-raw.png` … `variant-3-attempt-1-raw.png` | The same raw frames (operator naming rule). |
| `try-1/variant-01.png` … `variant-03.png` | Frames after `/v2/reduce-colors` with `palette-a-clean.png`. |
| `try-1/raw-vs-guide.png` | Each raw frame beside its guide, 4× and 1×. |
| `compare.png` | start, guide, v1, v2, v3 at 4× and 1× (unmarked). Below: marked copies with stock, muzzle, lines, turn, length, drop and the outside-mask count. |
| `preview/review-v1-REWORK.gif` | v1 at 3× (240 × 240) on `#6b7a4a`, one frame, 125 ms (8 fps). Not named `straight-ready` because it does not pass. |
| `REPORT.md` | Copy of this report (spec output name). |

## Guide correction (0 generations)

I made all guide edits with flat blocks of start-frame colours (script, not hand drawing of final pixels):

1. Old rifle front (gunmetal `#625f5f`, light `#aaa48c`, `#827666` at x ≥ 43, rows 47–53): rows 47–49 → vest `#444132`, rows 50–53 → sleeve `#6b5343`. Old barrel pixels at x 40–42 that are not on the new line → vest `#444132`. No dark rectangle.
2. New barrel: gunmetal `#625f5f`, 2 px thick, from (36, 48) to (42, 53). Dark tip `#000000` at (43, 53) and (43, 54).
3. Wrist path: sleeve block `#6b5343` x 44–48, rows 50–52, from the image-right sleeve to the hand. Old front hand pixel (44, 53) → sleeve.
4. Support hand: pink `#cb877c` 2 × 2 at x 42–43, rows 50–51, on top of the barrel front, joined to the sleeve block.
5. Mask = all changed pixels + old rifle metal + grip hand (34–35, 51–52), dilated by 2 px, clipped to x 32–50, rows 47–57 (snout above, legs below, image-right arm outline at x 51–52 outside).
6. The pixels (47, 57) and (46, 58) have their start colours (the old guide was replaced from the start frame).

### Guide checks (before the paid calls)

| # | Check | Result |
|---|---|---|
| 1 | Stock point does not move | Pass: (35, 48) |
| 2 | Turn 15–30° (target 22°) | Pass: 17.1° → 36.9° = **19.8°** |
| 3 | Projected length 9–11 px | Pass: **10.0 px** |
| 4 | Muzzle drop ≤ 6 px, clear end | Pass: **6 px**, dark tip |
| 5 | Continuous sleeve, wrist, hand path on image right | Pass: sleeve block touches the hand block |
| 6 | Changed pixels outside the mask = 0 | Pass: **0** (34 changed px, all inside) |

All 6 passed, so I sent the batch in the same run (spec plan step 7).

## PixelLab calls

Prompt text, sent unchanged for all 3 seeds:

> pixel art, 1 px dark outline, 2–3 tone shading, olive-helmeted zombie pig recruit, front view, slight top-down tilt, gunmetal rifle across chest, stock at image-left shoulder, muzzle shifted left toward viewer along guide angle, slightly below stock, visible barrel and magazine, both hands touching rifle, natural bent forearms, clear at small size

| # | Tool | Inputs | Seed | Cost (generations) |
|---|---|---|---|---|
| 1 | `get_balance` (MCP) | – | – | 0 (1772.40 left) |
| 2 | `POST /v2/inpaint-v3` | `inpainting_image` = `try-1/guide.png`, `mask_image` = `try-1/mask.png`, `context_image` = `approved/recruit/a-clean/straight-walk-01.png` (all 80 × 80), `no_background` = true, `crop_to_mask` = true | 1187 | 10 |
| 3 | `POST /v2/inpaint-v3` | same | 2187 | 10 |
| 4 | `POST /v2/inpaint-v3` | same | 3187 | 10 |
| 5 | `POST /v2/reduce-colors` | `images` = raw-01, raw-02, raw-03; `palette_image` = `approved/palette-a-clean.png`; `dithering` = "none" | – | 0.1 |
| 6 | `get_balance` (MCP) | – | – | 0 (1742.30 left) |

Total: **30.1 generations** (cap 70). Balance 1772.40 → 1742.30.

The REST schema has no prompt-enhancer field for `inpaint-v3`, so "prompt enhancer off" = field omitted. I also omitted init strength, style weight and `negative_description`, as the spec says. The jobs ran as background jobs (`/v2/background-jobs/{id}`), all "completed".

## What PixelLab did

| Variant | Raw px that differ from the guide | Largest channel change | After palette reduction: mask px that differ from the guide |
|---|---|---|---|
| v1 (1187) | 13 | 10 / 255 | **0** |
| v2 (2187) | 25 | 10 / 255 | **0** |
| v3 (3187) | 17 | 107 / 255 | 10 (rows 55–56, magazine bottom, x 39–45) |

- Good: the pixels outside the mask did not change (0 in every raw and reduced frame). The palette call put every frame on the A-clean palette.
- Limit: with this guide, `inpaint-v3` treats `inpainting_image` under the mask as almost final. It did not redraw the flat blocks. It did not add shading to the barrel, an outline to the hand, or a sleeve shape. The changes in v1 and v2 are colour noise (≤ 10 per channel) that palette reduction removes.
- Limit: 3 seeds gave nearly the same frame. The seed has almost no effect when the guide fills the mask with solid colours.
- Limit: the price is per canvas (10 generations for 80 × 80), also when PixelLab changes almost nothing.

## Spec checks (best = v1; v2 is the same frame; v3 differs only at the magazine bottom)

| Check | v1 | v2 | v3 | Note |
|---|---|---|---|---|
| 1. Stock at the same point | Pass | Pass | Pass | (35, 48) |
| 2. Turn 15–30°, new tip left of old tip | Pass | Pass | Pass | 19.8°, tip (48, 52) → (43, 54) |
| 3. Length 9–11 px, drop ≤ 6 px | Pass | Pass | Pass | 10.0 px, 6 px |
| 4. Dark tip, metal body, magazine distinct; old tip area follows sleeve and vest | Fail | Fail | Fail | Barrel is one flat grey band that runs into the magazine. The old tip area is one flat brown block, not sleeve shading. |
| 5. Right hand on grip; sleeve → wrist → support hand → rifle | Fail | Fail | Fail | The path exists, but it is a flat rectangle with no outline. The hand reads as a pink spot, not a hand. |
| 6. Helmet top, soles, ground point | Pass | Pass | Pass | Outside the mask, unchanged |
| 7. Face, helmet, gear; 0 changed px outside the mask | Pass | Pass | Pass | 0 |

## Appearance checks (1× first, then 4×)

| Check | v1 | v2 | v3 | Note |
|---|---|---|---|---|
| 1. Soldier with a rifle at the ready; shoulder and hands support it | Fail | Fail | Fail | At 1× the rifle and magazine read as one dark "Y" shape that goes down between the legs. |
| 2. Rifle points more toward the player, only a little down; distinct end | Fail | Fail | Fail | At 1× the rifle reads as "down", not "toward us". At 4× the tip is in the black outline next to the magazine. |
| 3. Arms fit the body; natural elbows; no bulges | Fail | Fail | Fail | The flat brown block makes the image-right forearm a wide slab. |
| 4. Support hand belongs to the arm; wrist joins the sleeve | Fail | Fail | Fail | No wrist shape; flat colour only. |

## Recommendation for Astra (decision needed before try-2)

Try-2 (30.1 more generations, total 60.2 of 70) is allowed by the spec, but I did not send it. A corrected guide with the same tool will very likely be copied again, because `inpaint-v3` keeps the guide colours under the mask. To make PixelLab draw, the plan must change. Possible changes (Astra decides):

1. Give PixelLab less fixed colour in the mask: for example a guide where the edit area is only a thin line for the barrel and the rest is a neutral or transparent fill, so that PixelLab must draw the arm and rifle.
2. Use a PixelLab tool that accepts `init_image` with `init_image_strength` (Astra to choose it from the REST schema), with a low strength, so PixelLab can change the guide more.
3. Use a bigger canvas (upscale the 80 × 80 frame 2× before inpaint, then downscale), so that the rifle has more pixels to draw. Same price (10 generations up to 256 px).
