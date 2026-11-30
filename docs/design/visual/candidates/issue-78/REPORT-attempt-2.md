# Issue 78: diagonal ready frame. Report, attempt 2

## Result

| File | What |
| --- | --- |
| `diagonal-ready-01.png` | 1 transparent frame, 80 × 80 px |
| `preview/diagonal-ready.gif` | 1 still frame, 3× (240 × 240), background `#6b7a4a`, nearest-neighbour, 8 fps setting (125 ms; GIF stores 120 ms) |
| `compare.png` | 640 × 320. Left: start frame. Right: result. Both at 4× on `#6b7a4a`, nearest-neighbour, canvas edges aligned |
| `tools/edit-diagonal-ready.py` | The exact pixel edit (replaces the attempt 1 script). Run it from the repo root to make the frame again |

## Start files

1. `approved/recruit/a-clean/diagonal-walk-01.png`: I edited a copy of this file.
2. `approved/recruit/ready-south/south-walk-01.png`: I used it only to see where the stock meets the shoulder. I did not copy pixels or colours from it.
3. `approved/palette-a-clean.png`: all edited pixels use colours from this palette.

I did not use round 5, round 6 or the round 4 south-west view.

## Method

I did not use an AI generation. The spec locks the face, helmet, legs and boots. An AI edit can move these pixels. I set each pixel by hand with a script (the same operation as `pixelart_workbench edit` with `patch_pixels`). I started again from the approved start frame, not from the attempt 1 frame.

Prompts: none (no generation).

## Changes for the REWORK points of attempt 1

1. **Stock end.** The stock is now 5 px long and 2 px high (x 28–32, rows 45–46). The end is a grey butt plate, 3 px high, at x 33, rows 45–47, with a black edge at x 34. It goes into the right shoulder. It is directly below the chin outline (row 44), so it is visible beside the face at 4×.
2. **Left arm.** I removed the old hanging forearm and hand (x 48–50, rows 50–57). The arm now starts at the shoulder sleeve on the right side of the image (rows 45–48, kept). The upper arm goes down (x 43–46, rows 49–52). The elbow bend is at x 43–46, rows 53–55. The forearm goes up and to the left across the vest in 4 steps (rows 53–54, 52–53, 51–52, 50–51) to the left hand.
3. **Forearm width.** The forearm is 2 px of camo with a black edge above and below on all steps. The elbow block is 4 px wide. The vest edge is closed with a black outline at x 47, rows 49–57. The old arm pixels outside the vest are transparent now.
4. **Hands.** The right hand (skin, x 27–29, rows 47–49) is on the grip, below the stock and the receiver. It has a black edge on the left (x 26) and below (row 50). The left hand (skin, x 19–22, rows 49–50) is directly under the handguard, with a black edge on the left (x 18) and below (row 51).

The rifle: muzzle and barrel at row 48 (x 13–18), handguard x 19–22 (rows 47–48), receiver x 23–26 (rows 46–47), stock x 28–33 (rows 45–47).

## Cost

| | Generations remaining |
| --- | --- |
| Before | 1949 |
| After | 1949 |
| Used | 0 of the budget of 6 |

## Measured facts

- 254 pixels changed. All of them are in x 13–50, rows 44–57.
- No changed pixel is in rows 0–43. In row 44 only x 28–31 changed (transparent before).
- All pixels at x ≥ 32 in rows 0–44 (face, ears, helmet, chin outline) are the same as in the start frame.
- Changed pixels in row 57: only (47,57), (48,57), (49,57). These were the bottom edge of the old hand.
- All pixels in rows 58–79 (legs, boots, ground) are the same as in the start frame.
- Opaque area: start x 22–55, rows 15–66; result x 13–55, rows 15–66.
- Colours not in the A-clean palette: 0. Alpha values: only 0 and 255.

## Checks (on `compare.png`)

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Face, ears and helmet match pixel for pixel | PASS | No changed pixel in rows 0–43, and no changed pixel at x ≥ 32 in row 44 |
| 2 | Helmet top and boot soles on the same rows | PASS | Opaque rows 15–66 in both panels |
| 3 | Boots match pixel for pixel, ground point the same | PASS | Rows 58–79 are equal. Boots are not changed |
| 4 | Stock touches the right shoulder, end visible beside the face | PASS | Grey butt plate at x 33, rows 45–47, in the shoulder, directly below the chin |
| 5 | Muzzle left of stock, drop visible and smaller than the distance left | PASS | Stock centre (31, 46), muzzle (13, 48): 18 px left, 2 px down |
| 6 | Right hand touches the grip, left hand supports the front | PASS | Right hand x 27–29 on the grip, with black edge left and below. Left hand x 19–22 under the handguard |
| 7 | Left arm has visible width from sleeve to hand, not a 1 px line | PASS | 2 px camo plus black edges on every step; 4 px at the elbow |
| 8 | No old barrel below the new rifle | PASS | All old rifle pixels (x 13–31, rows 45–57) are removed. Below the rifle there is only background and the new left arm |
| 9 | Pixels outside arm and rifle edits match the start | PASS | All changes are in the rifle and arm area. Legs and boots are equal |
| Keep 5 | Palette, pixel density, light from the upper left | PASS | 0 colours outside the palette. 1 px = 1 px. Light colours on the top rows of the arm and stock |
| Forbidden 1–5 | | PASS | No text generation; no round 4 SW, 5 or 6 files; stock is at the shoulder, not at the hip or chest centre; rifle points forward-left with a small drop; no south-reference colours or thin arm |

## Notes for the reviewer

- The left forearm crosses the vest. The vest pixels under it are covered; this is part of the arm edit.
- The 2 light tan pixels at (33,49) and (34,50) in the start frame are now covered by the right sleeve and its outline.
- I added one line to `docs/log/CHANGELOG.md`, because the repo rules (`CLAUDE.md`) tell me to log every change.
