# Issue 76: art step report, attempt 2

## Result

| File | What |
| --- | --- |
| `south-ready-01.png` | 1 frame, 80 × 80 px, transparent (RGBA). The recruit's left arm (on the viewer's right) has a wider upper sleeve. The elbow points out to the viewer's right. The forearm turns back down and to the left, to the hand. |
| `compare.png` | 640 × 320 px. Left: start frame. Right: result. Both frames are 4× with nearest-neighbour scaling on `#6b7a4a`. |

No GIF, as the spec says.

## Fixes from the Astra review (attempt 1)

| # | Fix | What I did |
| --- | --- | --- |
| 1 | Protect the visible vest pixels before the sleeve edit | I made a mask of the old arm pixels (rows 47–55, the diagonal band from the shoulder to the hand). The edit can change only pixels in this mask or transparent pixels. A script stops if a planned pixel is outside these two groups. Each pixel in the workbench edit also has a guard: the edit sets it only if the pixel has the expected old colour. |
| 2 | Restore every changed vest pixel, including `x=43–47` at `y=55` | I started again from the start frame, not from attempt 1. Thus all vest pixels are the start pixels. Row 55, `x=43–47`: identical to the start frame. |
| 3 | Add sleeve width at the outer elbow, keep the hand contact | The upper arm goes down and out into the empty area at the viewer's right (x 49–54, y 46–53). It has 4–5 px of colour and a 1 px `#000000` edge. The forearm stays on the old diagonal band, so the hand and its contact point do not move. |
| 4 | Height conflict (50 px against fixed helmet and boots) | **Open. Yaroslav must decide.** I did not resize the frame. The start frame occupies rows 16–66 (51 rows). The result occupies the same rows. If the body must be exactly 50 px, a row must go from the helmet, the body or the boots. That change is not in this step. |
| 5 | Rebuild `compare.png`, changed vest pixels = 0 | Done. Changed vest pixels: **0** (measured, see below). |

## Method

1. Start file: `docs/design/visual/approved/recruit/ready-south/south-walk-01.png`. This folder is not on branch `art/issue-76`, so I took the file from commit `72f63e9` (the approved base). I edited a copy.
2. Reference: `approved/recruit/a-clean/straight-walk-01.png` (sleeve: 4 px of colour, 1 px dark edge). Palette: `approved/palette-a-clean.png`.
3. I planned each pixel by hand. I uploaded the start frame (`get_upload_url`). Then I applied the plan with `pixelart_workbench edit` (one `patch_pixels` operation, 40 pixels, layer `image`, each pixel guarded by its expected old colour).
4. `pixelart_workbench lint --rules outline_gap,orphan_pixel`: 0 errors, 0 warnings.
5. I did not use an AI generation. A pixel edit gives exact control and does not touch the protected parts.

### The edit (instruction given to the workbench)

Reason text: "Issue 76 attempt 2: left sleeve bent out at elbow; vest untouched".

- Upper arm: from the shoulder (x 49–51, y 47–49) down and out to the elbow (x 50–53, y 50–52). Colour width 4–5 px. Light side `#977b62` / `#a58e78` on the outer side, dark side `#5b443a` on the inner side.
- Elbow: points out to the viewer's right at x 53–54, y 50–51. Bottom edge `#000000` at y 53, x 49–52.
- Inner bend: `#262017` at x 47, y 50–51, under the old black line at y 49 (x 46–48). This makes the bend visible.
- Forearm: the old diagonal band from the elbow to the hand (y 51–55). Only its old lower black edge at y 52 (x 47–49) became sleeve colour, because the elbow now continues there.
- Outer edge: 1 px `#000000` (x 51, y 46 to x 54, y 51, then down to y 53).
- New colours (all from `palette-a-clean.png`): `#000000`, `#262017`, `#5b443a`, `#6b5343`, `#78654a`, `#977b62`, `#a58e78`.

## Cost

| | Before | After |
| --- | --- | --- |
| Generations used | 51 | 51 |
| Generations remaining | 1949 | 1949 |
| Credits | $0.00 | $0.00 |

PixelLab generations used in this step: **0 of 6** (attempt 1 also used 0). The workbench, lint and upload tools are free.

## Automatic measurements

| Measurement | Result |
| --- | --- |
| Canvas | 80 × 80, RGBA |
| Changed pixels | 40, all in box x 47–54, y 46–53 |
| Changed pixels that were opaque | 18, all in the old arm mask |
| Changed pixels that were transparent | 22 (the new upper sleeve and elbow) |
| Changed opaque pixels outside the old arm (vest and all other parts) | **0** |
| Row 55, x 43–47 (the vest pixels from the review) | identical to the start frame |
| New pixels outside the A-clean palette | 0 |
| Rows 0–45 (helmet, ears, face, snout) | identical |
| Columns 0–44 (rifle, stock, right hand, muzzle, left hand) | identical |
| Rows 54–79 (lower vest, legs, boots) | identical |
| Sprite bounding box | start (21,16)–(55,66), result (21,16)–(55,66): same |

## Checks (on `compare.png`)

| # | Check | Result | Proof |
| --- | --- | --- | --- |
| 1 | The left sleeve has visible width from the shoulder to the elbow | PASS | Upper arm has 4–5 px of colour (start: 2–3 px) |
| 2 | The upper arm and forearm meet at a visible bend | PASS | Upper arm goes down and out; the elbow points out at x 53–54; the forearm goes down and in. Dark inner bend at x 46–48, y 49–51 |
| 3 | The left hand touches the underside of the rifle without a gap | PASS | Columns 0–44 identical; hand pixels and their contact did not change |
| 4 | The stock touches the same point on the right shoulder in both panels | PASS | Columns 0–44 identical |
| 5 | The right hand and muzzle occupy the same positions in both panels | PASS | Columns 0–44 identical |
| 6 | The face, snout, ears, helmet and vest match in both panels | PASS | Rows 0–45 identical; 0 vest pixels changed |
| 7 | The helmet top and both boot soles align across the panels | PASS | Same bounding box; rows 0–45 and 54–79 identical |
| 8 | The edited sleeve has a crisp, dark outer edge with the same pixel size as the other sleeve | PASS | 1 px `#000000`, as on the right sleeve; lint finds no outline gap |

## Keep and Forbidden

| Rule | Result |
| --- | --- |
| Keep 1: face, snout, ears, helmet, vest, legs pixel for pixel | PASS |
| Keep 2: rifle, angle, right hand, stock | PASS |
| Keep 3: A-clean pixel density, 1 px dark edge | PASS |
| Keep 4: 80 × 80 canvas, 50 px body, ground point | Canvas and ground point PASS. Body height: 51 rows, the same as the start frame. **Open question for Yaroslav** (see fix 4) |
| Keep 5: colours outside the left arm | PASS (0 changed) |
| Forbidden 1–5 | PASS: no text generation, the rifle pose is from the start frame, the stock stays at the right shoulder, the muzzle does not move, no round 5, shoot or round 4 south-west art |

## Notes

- I did not write to `docs/log/CHANGELOG.md`, because this step must write only to this folder (rule 4 of the operator task). Claude can add the log line when the candidate is approved.
