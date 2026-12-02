# Issue 123: armoured_recruit walk, attempt 1

PixelLab drew all the frames. The operator did not edit any pixel (0 cleanup pixels).

## Selected frames

| View | Selected variant | Seed | Frames |
|---|---|---|---|
| Straight (south) | v1 | 12301 | `straight-walk-01.png` to `straight-walk-08.png` = PixelLab images 1–8 |
| Front-left (south-west) | v2 | 12312 | `diagonal-walk-01.png` to `diagonal-walk-08.png` = PixelLab images 1–8 |

## Calls

All calls: `POST https://api.pixellab.ai/v2/animate-pixminimax`, 1 generation each.

| View | Variant | Seed | Job ID | Cost |
|---|---|---|---|---|
| straight | v1 | 12301 | 01196999-d942-4064-ad0b-6b3a8c4e2f16 | 1.0 |
| straight | v2 | 12311 | 2d0c58e6-e2ce-4ac6-bbd4-1d90a2f6cc08 | 1.0 |
| straight | v3 | 12321 | ad19c9bb-981e-4479-9e3b-4c256d2407e1 | 1.0 |
| diagonal | v1 | 12302 | 71bc1930-de08-4fc5-9f24-3996efcac434 | 1.0 |
| diagonal | v2 | 12312 | a4b8a2b2-e042-4c41-b81a-8e4c00795e63 | 1.0 |
| diagonal | v3 | 12322 | dd534416-f540-4d66-b3b1-a147efd2f4e5 | 1.0 |

Balance: 1474.80 generations before, 1468.80 after. The actual cost is 6 generations.

## Files

| Path | Content |
|---|---|
| `raw/<view>/variant-<v>-attempt-1-raw.png` | Raw PixelLab output. Strip of 9 frames: image 0 (input) and images 1–8 |
| `guide/<view>-guide.png` | Review guide only (not sent to PixelLab). Left: screen-left boot planted (red), right: screen-right boot planted. Blue = lifted boot. Yellow = belly |
| `preview/<view>-walk.gif` | Frames 01–08, 8 fps, 3×, background `#6b7a4a` |
| `compare.png` | Start, guides, v1/v2/v3 at 4× with join cell, recruit walk below, 1× strips, palette |
| `anchors.csv` | Ground point (fixed 46,84), head point (top helmet pixel), planted boot, body size |
| `REPORT-attempt-1.md` | Report and check table |

## Visible faults

1. Diagonal: the boots slide on the ground. In frames 05–08 the front boot moves approximately 5 px and the boots come together below the belly.
2. Diagonal: in frame 07 the front boot is a long wedge.
3. Diagonal: frame 08 does not lead smoothly into frame 01. The front boot jumps approximately 8 px.
4. Diagonal: in frames 02–03 the lowest pixel is on row 82. The source sole is on row 84 (2 px).
5. Image 0 of all 6 outputs is identical to the approved start file.
