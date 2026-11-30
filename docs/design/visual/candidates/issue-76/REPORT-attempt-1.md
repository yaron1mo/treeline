# Issue 76 — art step report, attempt 1

## Result

| File | What |
| --- | --- |
| `south-ready-01.png` | 1 frame, 80 × 80 px, transparent (RGBA). The recruit's left arm (on the viewer's right) has a thicker sleeve and a bend at the elbow. |
| `compare.png` | 640 × 320 px. Left: start frame. Right: result. Both frames are 4× with nearest-neighbour scaling on `#6b7a4a`. |

No GIF, as the spec says.

## Method

1. Start file: `docs/design/visual/approved/recruit/ready-south/south-walk-01.png` (a copy, not changed in place).
2. Reference for the sleeve thickness and colours: `approved/recruit/a-clean/straight-walk-01.png`. The A-clean sleeve is 3–4 px of colour with a 1 px dark edge.
3. I planned each pixel by hand. I sent the start frame to PixelLab (`get_upload_url`). Then I applied the plan with `pixelart_workbench edit` (one `patch_pixels` operation, 98 pixels, each pixel guarded by its expected old colour).
4. `pixelart_workbench lint --rules outline_gap,orphan_pixel`: 0 errors, 0 warnings.
5. I did not use an AI generation. A pixel edit gives exact control and does not touch the protected parts.

### The edit (instruction given to the workbench)

"Thicker left sleeve with elbow bend (issue 76)": 
- Upper arm: from the shoulder (x 48–51, y 47–50) down and out to the elbow (x 50–53, y 51–54). Width 4 px.
- Forearm: from the elbow to the left hand (x 37–49). Height 3 px. 
- Outline: 1 px `#000000` on the outer edge. Dark `#262017` line on the inner side of the upper arm, so the bend is visible.
- New colours (all from `palette-a-clean.png`): `#000000`, `#262017`, `#444132`, `#5b443a`, `#6b5343`, `#78654a`, `#8a6d4c`, `#977b62`, `#a58e78`.
- The old thin arm pixels that the new arm does not cover became `#262017` (dark vest).

## Cost

| | Before | After |
| --- | --- | --- |
| Generations used | 51 | 51 |
| Generations remaining | 1949 | 1949 |
| Credits | $0.00 | $0.00 |

PixelLab generations used in this step: **0 of 6**. The workbench, lint and upload tools are free.

## Automatic measurements

| Measurement | Result |
| --- | --- |
| Canvas | 80 × 80, RGBA |
| Changed pixels | 98, all in box x 37–54, y 47–56 (the left arm area) |
| New pixels outside the A-clean palette | 0 |
| Rows 0–45 (helmet, ears, face, snout) | identical to the start frame |
| Columns 0–36 (rifle, stock, right hand, muzzle) | identical |
| Rows 57–79 (legs, boots) | identical |
| Left hand pixels (x 34–36, y 55–56) | identical |
| Sprite bounding box | start (21,16)–(56,67), result (21,16)–(56,67): same |

## Checks (on `compare.png`)

| # | Check | Result | Proof |
| --- | --- | --- | --- |
| 1 | The left sleeve has visible width from the shoulder to the elbow | PASS | Upper arm is 4 px of colour (was 2 px) |
| 2 | The upper arm and forearm meet at a visible bend | PASS | Elbow points out to the viewer's right at x 50–53; dark inner corner at x 47–48, y 51 |
| 3 | The left hand touches the underside of the rifle without a gap | PASS | Hand pixels not changed; they touch the rifle edge at y 54 as before |
| 4 | The stock touches the same point on the right shoulder in both panels | PASS | Columns 0–36 identical |
| 5 | The right hand and muzzle occupy the same positions in both panels | PASS | Columns 0–36 identical |
| 6 | The face, snout, ears, helmet and vest match in both panels | PASS, with one note | Rows 0–45 identical. Vest is identical outside the arm. Under the new arm, 98 px changed; about 20 of them were vest pixels at the arm's edges (x 41–47, y 51 and 55) that the thicker arm now covers |
| 7 | The helmet top and both boot soles align across the panels | PASS | Same bounding box; rows 0–45 and 57–79 identical |
| 8 | The edited sleeve has a crisp, dark outer edge with the same pixel size as the other sleeve | PASS | 1 px `#000000`, the same as the right sleeve; lint finds no outline gap |

## Notes

- Keep rule 4 ("canvas 80 × 80, body 50 px, ground point") is unchanged because the rows of the helmet and boots are identical.
- I did not write to `docs/log/CHANGELOG.md`, because this step must write only to this folder (rule 4 of the operator task). Claude can add the log line when the candidate is approved.
