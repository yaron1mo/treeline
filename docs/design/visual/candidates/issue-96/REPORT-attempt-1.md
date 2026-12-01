# Issue 96 — recruit walk, attempt 1 (operator report)

Writing standard: ASD-STE100 (short sentences, active voice).

## 1. Result

| View | Selected seed | Folder | Result |
|---|---|---|---|
| Straight | 9602 (v2) | `9602/straight-walk-01..08.png` | Appearance checks pass. Number checks 2 and 5 fail by approximately 1 px. Astra must decide. |
| Front-left | 9603 (v3) | `9603/diagonal-walk-01..08.png` | Appearance checks 2, 3, 5 pass. The stride timing is wrong: the widest steps are on frames 03–04 and 08, not on 01 and 05. Checks 2, 3, 6 fail. |

All 3 seeds have the full output in their own folder (`9601/`, `9602/`, `9603/`, frames and GIFs). Then Astra can select a different seed.

## 2. Budget

| Item | Value |
|---|---|
| Balance before (subscription generations) | 1561.7 |
| Balance after | 1555.1 |
| Used | **6.6 generations** (6 × 1.0 animation + 6 × 0.1 palette) |
| Step budget | 70 |
| Hand or script pixel cleanup | **0 px** |

## 3. PixelLab calls

I sent the request builders of the spec unchanged (code copied word for word to a local `spec.py`). I did not change a prompt.

### 3.1 Animation: `POST /v2/animate-pixminimax` (6 calls)

Common fields for each call:

- `first_frame` = `last_frame` = the approved key frame (base64 PNG, not resized).
- `frame_count`: 8. `no_background`: true. `enhance_prompt`: false.
- No mask. This route has no mask field (spec: "The leg region is a review boundary").
- The guide (section 5) was not sent. The spec tells me to send the key frame only.

| Call | View | Key file | Seed | Job | Charge |
|---|---|---|---:|---|---:|
| 1 | straight | `recruit/final/straight-ready-01.png` | 9601 | 0c77184e | 1 |
| 2 | straight | same | 9602 | fbf29a5f | 1 |
| 3 | straight | same | 9603 | 6d6af6c1 | 1 |
| 4 | diagonal | `recruit/final/diagonal-ready-01.png` | 9601 | a4d8e02d | 1 |
| 5 | diagonal | same | 9602 | 5c10dbc5 | 1 |
| 6 | diagonal | same | 9603 | a5b3405a | 1 |

Exact `description`, straight:

> Walks in place toward the viewer. The screen-right boot starts ahead. The other boot passes and plants halfway through the stride. The legs exchange places again. The upper body bobs one pixel. The head, rifle and both hands move together with the vest.

Exact `description`, diagonal:

> Walks in place toward the bottom-left of the screen. The screen-right boot starts ahead. The other boot passes and plants halfway through the stride. The legs exchange places again. The upper body bobs one pixel. The head, rifle and both hands move together with the vest.

Each call returned 9 images. Index 0 is identical to the key (pixel check: true, all 6). Index 8 is almost identical to the key (upper body difference 3–7 %). I cut index 8. Thus the seam 08 → 01 is the same step as index 7 → index 8. The seam has no jump and no pause.

### 3.2 Palette: `POST /v2/reduce-colors` (6 calls)

- `images`: indices 1–7 (output frames 02–08) of one variant, in one call.
- `palette_image`: `approved/palette-a-clean.png`. `dithering`: "none".
- Frame 01 was not in the call. Frame 01 is a file copy of the key.
- Charge: 0.1 generation per call. Result: 26–28 colours per variant, 0 colours outside the palette, alpha only 0 or 255.

## 4. Files

| File | Contents |
|---|---|
| `<seed>/straight-walk-01..08.png`, `<seed>/diagonal-walk-01..08.png` | 80 × 80, 1×, transparent. 01 = key copy. 02–08 = PixelLab indices 1–7 after the palette call. |
| `<seed>/preview/straight-walk.gif`, `diagonal-walk.gif`, `diagonal-right-walk-mirror.gif` | 3×, nearest neighbour, 8 fps (125 ms), background `#6b7a4a`, loop. The mirror is a preview only. |
| `variant-<v>-attempt-1-raw.png` | Raw PixelLab output (before the palette call). Row 1 straight, row 2 diagonal, indices 0–8. v1 = 9601, v2 = 9602, v3 = 9603. |
| `guide-straight.png`, `guide-diagonal.png` | 8-cell guide from the A-clean walk. Flat blocks: grey = vest height, red = thighs, blue = lower legs, yellow = boots. |
| `compare.png` | Part A: the selected loops (key + 01–08) at 1×, 3×, 4×, with ground ticks (yellow), start-centre tick (cyan), sole distance and planted boot under 01 and 05, palette result. Part B: start, guide, v1, v2, v3 (raw indices 0–8) at 4× and 1×, both views. |

## 5. Measurements (selected seeds, final frames)

Method: at 1×. Sole = midpoint of the lowest row of each boot. Torso centre = mean column of the opaque pixels in rows top+22 to top+33. Upper-body match = part of the pixels in the top 34–36 rows that differ from the key after the best shift of ±3 px.

### Straight, seed 9602 (ground row 73, key centre 38.4, height 54)

| Frame | Top | Bottom | Height | Centre | Sole distance | Lead boot (lower) |
|---:|---:|---:|---:|---:|---:|---|
| 01 | 20 | 73 | 54 | 38.4 | 8.5 | screen-right |
| 02 | 19 | 72 | 54 | 37.6 | 7.8 | screen-right |
| 03 | 18 | 72 | 55 | 36.9 | 9.0 | screen-left |
| 04 | 19 | 74 | 56 | 36.8 | 9.6 | screen-left |
| 05 | 20 | 73 | 54 | 37.4 | 8.5 | screen-left |
| 06 | 19 | 72 | 54 | 38.7 | 8.2 | screen-left |
| 07 | 18 | 72 | 55 | 39.5 | 9.0 | screen-right |
| 08 | 19 | 74 | 56 | 39.0 | 9.6 | screen-right |

Upper-body difference after shift: 6–34 % (shift ≤ 1 px x, ≤ 2 px y).

### Front-left, seed 9603 (ground row 66, key centre 41.6, height 52)

| Frame | Top | Bottom | Height | Centre | Sole distance | Lead boot (lower) |
|---:|---:|---:|---:|---:|---:|---|
| 01 | 15 | 66 | 52 | 41.6 | 6.7 | screen-right |
| 02 | 13 | 64 | 52 | 41.6 | 11.0 | level |
| 03 | 13 | 65 | 53 | 40.6 | 16.3 | screen-left |
| 04 | 15 | 66 | 52 | 40.6 | 16.2 | screen-left |
| 05 | 15 | 65 | 51 | 40.6 | 9.0 | screen-left |
| 06 | 13 | 66 | 54 | 40.8 | boots overlap | — |
| 07 | 13 | 66 | 54 | 41.7 | 5.7 | screen-right |
| 08 | 15 | 69 | 55 | 41.5 | boots overlap | screen-right |

Upper-body difference after shift: 4–12 % (shift ≤ 1 px x, ≤ 2 px y).

## 6. Spec checks

| # | Check | Straight 9602 | Front-left 9603 |
|---:|---|---|---|
| 1 | 8 distinct frames, 01 = key file | PASS (file copy, pixel check true) | PASS (file copy, pixel check true) |
| 2 | Right boot leads 01, left boot leads 05, widest in each half | FAIL (marginal). Leads are correct. Frame 04 (9.6) and 08 (9.6) are 1.1 px wider than 05 and 01. | FAIL. Leads are correct. The widest steps are 03–04 (16.3) and 08, not 01 and 05. |
| 3 | Sole distance: 01 / 05 vs target ±2 | PASS: 8.5 (8.2), 8.5 (9.2) | 01 PASS: 6.7 (6.7). 05 FAIL: 9.0 (12.5, minimum 10.5). |
| 4 | Planted sole on the ground tick, no slide | PARTIAL. 01 and 05 contact row 73. The planted boot keeps its column (±0.5 px), but it moves 1 row up on the next frame (in-place walk). Frames 04 and 08: the lead boot is 1 row below the tick. | FAIL. 01 and 04 contact row 66. 05 contacts row 65. Frame 08: the lead boot is 3 rows below the tick. |
| 5 | Centre within 1 px, bob ≤ 2 px | FAIL (marginal). Centre 36.8–39.5 (−1.6 / +1.1). Bob 2 px: PASS. | PASS. Centre 40.6–41.7 (−1.0). Bob 2 px. |
| 6 | Height in range, all in cell | PASS (54–56, limit 52–56) | FAIL (marginal). 51–55; frame 08 is 55 (limit 50–54). All in cell. |
| 7 | Head, arms, hands, rifle keep position on the vest; diagonal hand | PASS at 1× and 4×. Rifle direction, stock at right shoulder, both hands stay. | PASS. The forward hand keeps the approved shape (no wrist, as in the key). |
| 8 | Seam 08 → 01 continues the stride | PASS (index 8 ≈ key, cut) | PASS (index 8 ≈ key, cut) |
| 9 | Approved swatches, dark outline, straight 01 colour exception on the sheet | PASS. 27 colours, 0 off-palette. I see no colour flash at 01 on the 3× sheet. A human must confirm it in the GIF. | PASS. 27 colours, 0 off-palette (the diagonal key is also on the palette). |

### Appearance checks (1× first, then 4×)

| # | Check | Straight 9602 | Front-left 9603 |
|---:|---|---|---|
| 1 | Weight is visible; no hop, skate, or stiff legs | PASS. The legs step clearly. | PARTIAL. The legs step clearly, but the timing is not even: a long step on 03–04, a short one on 05. |
| 2 | Same pig; face and helmet steady | PASS | PASS |
| 3 | Natural rifle carry; elbows bend; no lump | PASS | PASS |
| 4 | Forearms and lower legs keep believable size | PASS | PASS. On 07–08 the front lower leg is long and light, but it is not a strip. |
| 5 | Rifle reads at 1×; stock, magazine, muzzle stay | PASS | PASS. In seed 9602 the muzzle changes on frame 06; seed 9603 has no such change. |

### Other seeds (short)

- Straight 9601: the clearest step, but the lead boot goes 2 rows below the tick (row 75) and the height reaches 57 (limit 56). Frame 04 is wider than 05.
- Straight 9603: all numbers near the targets, but the step is small. At 1× the legs look stiff (appearance check 1 is weak).
- Diagonal 9601 and 9602: frame 05 is a passing pose (boots level at row 64, 2 rows above the tick). The widest step is on 03 and 06–08.

## 7. What PixelLab did well

1. PixMiniMax kept the character in all 48 frames: face, snout, ears, helmet, vest, rifle and hands. No new limbs, no flash, no head turn.
2. The rifle stayed at the right shoulder with both hands on it in every frame. This is the main fault of earlier issues (#76–#79), and it did not occur.
3. With `last_frame` = key, index 8 came back almost equal to the key. The loop closes without a jump.
4. The leg cycle is real (boots exchange places). The screen-right boot leads at the start and the screen-left boot leads at the half, as the prompt says.
5. `reduce-colors` put every frame on the A-clean palette with hard alpha, for 0.1 generation per 7 frames.

## 8. What PixelLab could not do (limits)

1. PixMiniMax does not hit exact frame timing. The prompt says "plants halfway through the stride", but the widest step comes on index 2–3 in 5 of 6 variants, not on index 4.
2. It does not hold an exact ground row. The forward boot often goes 1–3 rows below the key ground row, because the model draws depth (the forward foot is lower on screen).
3. It moves the upper body sideways by up to 1–1.5 px. The text "move together with the vest" keeps the shape, but not the column.
4. The diagonal key has the legs almost together (A-clean 01 sole distance is 6.7). The model treats this frame as a passing pose, so the contact frames move away from 01 and 05. This is a conflict between the key pose and check 2, not a prompt fault. Astra must decide.
5. The route has no mask, no init strength and no negative text. I cannot protect the upper body; I can only check it.

## 9. Questions for Astra

1. Straight 9602 fails checks 2 and 5 by approximately 1 px. Accept, or retry with seeds 9604–9606?
2. Front-left: the key frame is closer to a passing pose than to a wide contact. Do you want a retry with the same prompt (seeds 9604–9606), or a changed prompt or contact rule for the diagonal?
