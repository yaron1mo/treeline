# Issue 78: diagonal ready frame. Report, attempt 1

## Result

| File | What |
| --- | --- |
| `diagonal-ready-01.png` | 1 transparent frame, 80 × 80 px |
| `preview/diagonal-ready.gif` | 1 still frame, 3× (240 × 240), background `#6b7a4a`, nearest-neighbour, 125 ms (8 fps) |
| `compare.png` | 640 × 320. Left: start frame. Right: result. Both at 4× on `#6b7a4a`, nearest-neighbour, canvas edges aligned |
| `tools/edit-diagonal-ready.py` | The exact pixel edit. Run it from the repo root to make the frame again |

## Start files

1. `approved/recruit/a-clean/diagonal-walk-01.png`: I edited a copy of this file.
2. `approved/recruit/ready-south/south-walk-01.png`: I used it only to see where the stock meets the shoulder. I did not copy pixels or colours from it.
3. `approved/palette-a-clean.png`: all edited pixels use colours from this palette.

I did not use round 5, round 6 or the round 4 south-west view.

## Method

I did not use an AI generation. The spec keeps almost all pixels locked, so an AI edit can move face, helmet or boot pixels. I set each pixel by hand (the same operation as `pixelart_workbench edit` with `patch_pixels`), with a script:

1. Remove all pixels left of the body edge (x 0–31, rows 46–56). These are the old rifle and its outline.
2. Draw the stock (wood, 2 px high) at x 28–31, rows 44–45. The butt end is at x 31, beside the chin and on the right shoulder.
3. Draw the receiver (x 24–27, rows 45–46), the handguard (x 21–23, rows 46–47) and the barrel (x 17–20, row 47). Black outline on all sides.
4. Draw the right hand (skin) on the grip at x 27–28, rows 46–47. Draw the right sleeve (camo, 2 px high) from the hand to the shoulder at x 29–31.
5. Draw the left hand (skin) under the handguard at x 21–23, rows 48–49. Draw the left forearm (camo, 2 px high) from the hand to the body: x 23–27 on rows 49–50, x 28–34 on rows 50–51.

Prompts: none (no generation).

## Cost

| | Generations remaining |
| --- | --- |
| Before | 1949 |
| After | 1949 |
| Used | 0 of the budget of 6 |

## Measured facts

- 120 pixels changed. All of them are in x 16–34, rows 43–56.
- Pixels changed at x ≥ 32: only (32,50), (32,51), (33,50), (33,51), (34,50). These are the left forearm where it goes into the body.
- No changed pixel is in rows 0–42 or rows 57–79.
- Opaque rows: start 15–66, result 15–66.
- Colours not in the A-clean palette: 0. Alpha values: only 0 and 255.

## Checks (on `compare.png`)

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Face, ears and helmet match pixel for pixel | PASS | No changed pixel in rows 0–42. In rows 43–44 only pixels at x ≤ 31 changed, and these were transparent in the start frame |
| 2 | Helmet top and boot soles on the same rows | PASS | Opaque rows 15–66 in both panels |
| 3 | Boots match pixel for pixel, ground point the same | PASS | No changed pixel in rows 57–79 |
| 4 | Stock touches the right shoulder, end visible beside the face | PASS | Butt end at x 31, rows 44–45, next to the chin (x 32) and the shoulder (x 32, row 45) |
| 5 | Muzzle left of stock, drop visible and smaller than the distance left | PASS | Stock centre (30, 44.5), muzzle (17, 47): 13 px left, 2.5 px down |
| 6 | Right hand touches the grip, left hand supports the front | PASS | Right hand x 27–28 under the stock/receiver joint. Left hand x 21–23 directly under the handguard |
| 7 | Left arm has visible width, not a 1 px line | PASS | Forearm is 2 px high (camo, with outline) from the body to the hand |
| 8 | No old barrel below the new rifle | PASS | All old rifle pixels (x 23–31, rows 46–56) are removed. Only the new forearm outline is in row 52 |
| 9 | Pixels outside arm and rifle edits match the start | PASS | All changes are in the rifle and arm area listed above |

## Notes for the reviewer

- The old rifle was outside the body outline, so the move does not expose vest pixels. I did not restore vest pixels.
- The start frame has 2 light tan pixels in the body at (33,49) and (34,50). The left forearm now covers (34,50). I did not change (33,49), because it is outside the arm edit.
- I also added one line to `docs/log/CHANGELOG.md`, because the repo rules (`CLAUDE.md`) tell me to log every change.
