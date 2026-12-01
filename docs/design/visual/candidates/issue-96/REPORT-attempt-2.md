# Issue 96 — recruit walk, attempt 2 (operator report)

Writing standard: ASD-STE100 (short sentences, active voice).

## 1. Result

| View | Selected seed | Folder | Result |
|---|---|---|---|
| Straight | 9604 (v1) | `9604/straight-walk-01..08.png` | Best straight loop of 6 seeds. Appearance checks 2–4 pass. Two faults remain: the planted boot lifts 1–2 rows on the frames after each contact (check 4, appearance 1), and frame 08 is 0.4 px wider than frame 05 (check 2). Astra must decide. |
| Front-left | 9606 (v3) | `9606/diagonal-walk-01..08.png` | FAIL. The upper body is the steadiest of all seeds (0–2 % difference after the bob). But the stride timing is wrong again: the widest step is on frames 03–04 (14.1 and 14.3 px), frame 05 is 10.2 px (minimum 10.5), and on frames 07–08 the pale lower leg is long again. By Astra fix 10, this view goes to a new issue. |

All 3 seeds have full output in their own folder (`9604/`, `9605/`, `9606/`: frames and GIFs). Astra can select a different seed.

## 2. Budget

| Item | Value |
|---|---|
| Balance before (subscription generations) | 1555.1 |
| Balance after | 1548.5 |
| Used in attempt 2 | **6.6 generations** (6 × 1.0 animation + 6 × 0.1 palette) |
| Used in the step (attempts 1 + 2) | 13.2 of 70 |
| Hand or script pixel cleanup | **0 px** |

## 3. PixelLab calls

I sent the request builders of the spec unchanged (the spec code is copied word for word into a local `spec.py`). I used `SEEDS[2]` = 9604, 9605, 9606 (Astra fix 1). I did not change a prompt. I used REST v2.

### 3.1 Animation: `POST /v2/animate-pixminimax` (6 calls)

Common fields of each call (from `animation_request(view, seed)`):

- `first_frame` = `last_frame` = the approved key frame (base64 PNG, not resized).
- `frame_count`: 8. `no_background`: true. `enhance_prompt`: false.
- Mask: none. The route has no mask field. The spec says: "The leg region is a review boundary".
- Reference: only the approved key frame. I did not send the guide (the spec says: "Send the approved key frame to PixelLab"). The guide is on the sheet beside the raw results.

| Call | View | Key file (`approved/…`) | Seed | Job | Charge |
|---|---|---|---:|---|---:|
| 1 | straight | `recruit/final/straight-ready-01.png` | 9604 | 4b7097b8 | 1.0 |
| 2 | straight | same | 9605 | 70221e67 | 1.0 |
| 3 | straight | same | 9606 | 649de8e1 | 1.0 |
| 4 | diagonal | `recruit/final/diagonal-ready-01.png` | 9604 | 3bc82e52 | 1.0 |
| 5 | diagonal | same | 9605 | a8f1eda4 | 1.0 |
| 6 | diagonal | same | 9606 | dbe39221 | 1.0 |

Exact `description`, straight:

> Walks in place toward the viewer. The screen-right boot starts ahead. The other boot passes and plants halfway through the stride. The legs exchange places again. The upper body bobs one pixel. The head, rifle and both hands move together with the vest.

Exact `description`, diagonal:

> Walks in place toward the bottom-left of the screen. The screen-right boot starts ahead. The other boot passes and plants halfway through the stride. The legs exchange places again. The upper body bobs one pixel. The head, rifle and both hands move together with the vest.

Each call returned 9 images (80 × 80). The returned seed is the seed that I sent.

- Index 0 is identical to the key in all 6 calls (0 % difference).
- Index 8 is almost identical to the key (0–2 % difference in the upper body, same legs). I inspected the seam, then I cut index 8. Thus the seam 08 → 01 is the step index 7 → index 8.

### 3.2 Palette: `POST /v2/reduce-colors` (6 calls)

From `palette_request(...)`: `images` = indices 1–7 (output frames 02–08) of one variant, in one call. `palette_image` = `approved/palette-a-clean.png`. `dithering` = "none". Frame 01 was not in the call; frame 01 is a file copy of the key.

| View | Seed | Charge | Colours in 02–08 | Outside palette | Alpha |
|---|---:|---:|---:|---:|---|
| straight | 9604 | 0.1 | 28 | 0 | 0 / 255 only |
| straight | 9605 | 0.1 | 28 | 0 | 0 / 255 only |
| straight | 9606 | 0.1 | 27 | 0 | 0 / 255 only |
| diagonal | 9604 | 0.1 | 27 | 0 | 0 / 255 only |
| diagonal | 9605 | 0.1 | 27 | 0 | 0 / 255 only |
| diagonal | 9606 | 0.1 | 27 | 0 | 0 / 255 only |

The palette call did not change a shape: the alpha mask of each frame is identical before and after the call.

## 4. Files

| File | Contents |
|---|---|
| `<seed>/straight-walk-01..08.png`, `<seed>/diagonal-walk-01..08.png` | 80 × 80, 1×, transparent. 01 = byte copy of the key (checked). 02–08 = PixelLab indices 1–7 after the palette call. |
| `<seed>/preview/straight-walk.gif`, `diagonal-walk.gif`, `diagonal-right-walk-mirror.gif` | 3×, nearest neighbour, background `#6b7a4a`, loop. Delays alternate 120 ms and 130 ms: 8 frames = 1000 ms (Astra fix 9). The mirror is a preview only. |
| `variant-<v>-attempt-2-raw.png` | Raw PixelLab output (before the palette call). Row 1 straight, row 2 diagonal, indices 0–8. v1 = 9604, v2 = 9605, v3 = 9606. |
| `guide-straight.png`, `guide-diagonal.png` | The 8-cell guides of attempt 1 (from the A-clean walk; not changed). Grey = vest height, red = thighs, blue = lower legs, yellow = boots. |
| `compare.png` | Part A: the selected loops (key + 01–08) at 1×, 3× and 4×. Each cell has ground ticks (yellow), a start-centre tick (cyan) and a planted-boot mark (red) under 01 and 05. **Under each row** (1×, 3× and 4×): sole distance at 01 and 05 with the target, the planted boot, the result of the key copy, and the palette result (Astra fix 9). Part B: start, guide, v1, v2, v3 (raw indices 0–8) at 4× and 1×, both views. |

Files of attempt 1 (`9601/`–`9603/`, `variant-*-attempt-1-raw.png`, `REPORT-attempt-1.md`) stay for the record. `compare.png` now shows attempt 2.

## 5. Measurements (final frames)

Method, at 1×:

- Sole distance: midpoint of the lowest row of each boot, straight-line distance. The method gives the spec targets on the A-clean files (straight 8.2 / 9.2, front-left 6.7 / 12.5).
- Lead boot: the boot with the lower sole (nearer the viewer).
- Torso centre: mean column of the opaque pixels in rows top+22 to top+33, before rounding, minus the key value (Astra fix 8).
- Upper body: part of the pixels in the top 34 rows that differ from the key after the best shift (x ±2, y ±3). This removes the bob (Astra fix 6). Helmet width is measured at top+3, top+6, top+9.

### Straight, seed 9604 (ground row 73, key centre 38.41, height 54)

| Frame | Top | Bottom | Height | Centre | Sole distance | Lead | Upper-body difference |
|---:|---:|---:|---:|---:|---:|---|---:|
| 01 | 20 | 73 | 54 | +0.00 | 8.5 | right (73) | 0 % |
| 02 | 19 | 72 | 54 | +0.09 | 7.3 | right (72) | 8 % |
| 03 | 18 | 71 | 54 | +0.09 | passing (one boot visible) | — | 8 % |
| 04 | 18 | 73 | 56 | +0.05 | passing | — | 17 % |
| 05 | 20 | 73 | 54 | +0.50 | 8.1 | left (73) | 18 % |
| 06 | 19 | 72 | 54 | +0.58 | 7.3 | left (72) | 21 % |
| 07 | 18 | 71 | 54 | +0.63 | passing | — | 30 % |
| 08 | 18 | 73 | 56 | +0.81 | 8.5 | right (73) | 12 % |

Helmet width: 17 / 24 / 26 px in all 8 frames (the same as the key).

### Front-left, seed 9606 (ground row 66, key centre 41.57, height 52)

| Frame | Top | Bottom | Height | Centre | Sole distance | Lead | Upper-body difference |
|---:|---:|---:|---:|---:|---:|---|---:|
| 01 | 15 | 66 | 52 | +0.00 | 6.7 | right (66) | 0 % |
| 02 | 14 | 64 | 51 | −0.16 | 10.0 | right (64) | 1 % |
| 03 | 13 | 64 | 52 | −0.96 | 14.1 | left (64) | 1 % |
| 04 | 14 | 66 | 53 | −0.92 | 14.3 | left (66) | 1 % |
| 05 | 15 | 64 | 50 | −1.00 | 10.2 | left (64) | 0 % |
| 06 | 14 | 64 | 51 | **−1.12** | 10.3 | left (64) | 1 % |
| 07 | 13 | 66 | 54 | −0.29 | 5.8 | left (66) | 2 % |
| 08 | 14 | **67** | 54 | +0.00 | 11.1 | left (67) | 1 % |

Helmet width: 20 / 24 / 28 px in all 8 frames. The muzzle column moves 19–20, with the body (the upper body difference after the shift is 0–2 %).

### Other seeds (short)

| Seed | Straight | Front-left |
|---|---|---|
| 9605 | Centre moves −1.64 px (frame 04). Boot goes to row 74 (frames 04, 08). Frame 03 is wider (9.0) than 01. Rejected. | 05 = 10.0 px (fail). 03–04 wider (13.6, 14.4). 08 reaches row 68. Muzzle column 19–21. Rejected. |
| 9606 | Helmet width changes on 04 and 08 (16/21/26). The snout changes on 08 at 4×. Centre +1.00. Rejected (Astra fix 6). | Selected (see above). |
| 9604 | Selected (see above). | 05 is a passing pose (one boot visible). Centre −1.26 on 06. A hair tuft appears on the helmet on 06. Rejected. |

## 6. Spec checks (selected seeds)

| # | Check | Straight 9604 | Front-left 9606 |
|---:|---|---|---|
| 1 | 8 distinct frames in order, 01 = key file | PASS (byte copy, printed under 01) | PASS (byte copy, printed under 01) |
| 2 | Right boot leads on 01, left on 05; widest in each half | **FAIL (marginal).** Leads correct. Half 01–04: 01 widest. Half 05–08: 08 (8.5) is 0.4 px wider than 05 (8.1). On 08 the right boot already plants again. | **FAIL.** Leads correct. 03–04 (14.1, 14.3) are wider than 05 (10.2). |
| 3 | Sole distance at 01 / 05 (target ±2) | PASS: 8.5 (8.2), 8.1 (9.2) | 01 PASS: 6.7 (6.7). 05 **FAIL**: 10.2 (minimum 10.5). |
| 4 | Planted sole on the ground tick, no slide | **FAIL.** 01, 04, 05, 08 touch row 73. The planted boot keeps its column (35.5 → 36.0), but it rises with the body: row 72 on 02/06, row 71 on 03/07. | **FAIL.** 05 lowest sole is row 64 (2 rows above). 08 is row 67 (1 row below). |
| 5 | Centre within 1 px before rounding; bob ≤ 2 px | PASS: +0.81 max. Bob 2 px. | **FAIL**: −1.12 on 06. Bob 2 px PASS. |
| 6 | Height in range, all in cell | PASS (54–56, limit 52–56) | PASS (50–54, limit 50–54). All in cell. |
| 7 | Head, arms, hands, rifle keep position on the vest; diagonal hand | PASS at 1× and 4×. Helmet width constant. Difference after the bob 8–30 % (shading of the sleeves and vest; at 4× the shapes stay). | PASS. Difference 0–2 % after the bob. Muzzle moves with the body only. Forward hand keeps the approved outline. |
| 8 | Seam 08 → 01 continues the stride | PASS. 08 → 01: the right boot stays at row 73; the body drops 2 px. No repeated frame (index 8 cut). | **FAIL.** No pause, but the long pale lower leg on 07–08 shortens on 01 (lowest boot 67 → 66, 2.5 columns). Astra fix 5 is not met. |
| 9 | Approved swatches, dark outline, straight 01 exception on the sheet | PASS. 28 colours, 0 off-palette. Exception printed under each row. | PASS. 27 colours, 0 off-palette. |

### Appearance checks (1× first, then 4×, then the GIF)

| # | Check | Straight 9604 | Front-left 9606 |
|---:|---|---|---|
| 1 | Weight is visible; no hop, skate, or stiff legs | **FAIL (weak).** The legs step clearly, but on the passing frames the whole body, with both boots, rises 1–2 rows. It reads as a small bounce. | **FAIL.** Long step on 03–04, short on 05; the leg on 07–08 is too long. |
| 2 | Same pig; face and helmet steady | PASS | PASS |
| 3 | Natural rifle carry; elbows bend; no lump | PASS | PASS |
| 4 | Believable forearm and lower-leg size | PASS | **FAIL** on 07–08 (long pale lower leg; the other boot is behind it). |
| 5 | Rifle reads at 1×; stock, magazine, muzzle stay | **PARTIAL.** The rifle stays the same in all frames. At 1× it blends into the vest between the hands, as in the approved key. I kept frame 01 (Astra fix 7). Yaroslav must decide about the rifle. | PASS |

## 7. What PixelLab did well

1. PixMiniMax kept the character in all 54 frames: face, snout, ears, helmet, vest, rifle and hands. No new limb, no flash, no head turn.
2. Front-left 9606 holds the upper body almost exactly (0–2 % after the bob). The rifle moves with the vest.
3. With `last_frame` = key, index 8 comes back equal to the key. The loop closes without a pause.
4. The leads are correct in all 6 variants: right boot ahead at 01, left boot ahead at 05.
5. `reduce-colors` put every frame on the A-clean palette with hard alpha for 0.1 generation per 7 frames, and it did not change a shape.

## 8. What PixelLab could not do (limits)

1. **Front-left timing is systematic.** In 6 of 6 front-left variants (attempts 1 and 2), the widest step is on frames 03–04 and frame 05 is 9.0–10.3 px. A new seed does not fix it. The key frame has the boots almost together (6.7 px). With the key as first and last frame, the model treats 01 as a near-passing pose and puts the contact one or two frames early.
2. **Front-left 07–08 leg.** In 6 of 6 variants, the near lower leg becomes long and pale on 07–08 while the far boot hides behind it. The model makes this "reach" to return to the key pose.
3. **No fixed ground row.** The route moves the whole sprite for the bob. Both boots rise with the body. The route has no mask, so I cannot hold the planted boot.
4. **Sideways drift.** The torso moves up to 1.1–1.6 px sideways in 4 of 6 variants. The text "move together with the vest" keeps the shape, not the column.
5. The route has no mask, no init strength and no negative text. I can only check the upper body, not protect it.

## 9. For Astra

1. Straight 9604 fails check 2 by 0.4 px and check 4 by the body bob (1–2 rows). All other checks pass. Accept or reject?
2. Front-left fails after 2 attempts. By fix 10, it goes to a new issue. Proposal for that issue (not done here): use a different `last_frame` or a contact key frame with wider boots, because the near-together key frame causes the early contact (limit 1).
3. The straight rifle at 1× (fix 7): unchanged from the approved key. Yaroslav must decide.
