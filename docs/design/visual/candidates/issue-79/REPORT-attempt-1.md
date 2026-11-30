# Issue 79: art step report, attempt 1

## Result

| File | What |
| --- | --- |
| `south-ready-01.png` | 1 frame, 80 × 80 px, transparent (RGBA, alpha 0 or 255 only). The rifle body and barrel are 1–2 px closer to the torso centre. The barrel is light metal with a visible tip. The left arm has a bent elbow. |
| `compare.png` | 688 × 464 px, background `#6b7a4a`, nearest-neighbour scaling. Top row: start (left) and result (right) at 4×, aligned canvases. Bottom row: the same pair at 1×. The labels are above the frames, outside them. |

No GIF, as the spec says.

## Start files

1. Edited a copy of `docs/design/visual/approved/recruit/ready-south/south-walk-01.png`.
2. Arm thickness from `docs/design/visual/approved/recruit/a-clean/straight-walk-01.png`: the sleeve has 4 px of colour and a 1 px dark edge. I did not copy the arm pose or the rifle pose from this file.
3. All new pixel colours are from `docs/design/visual/approved/palette-a-clean.png` (measured: 0 new colours outside the palette).

## Method

1. I planned each pixel by hand in a script. The plan starts from the start frame.
2. I uploaded the start frame (`get_upload_url`).
3. I applied the plan with `pixelart_workbench edit` (one `patch_pixels` operation, 128 pixels, layer `image`, frame 1). Each pixel has a guard: the workbench sets it only if the pixel has the expected old colour. All 128 guards passed.
4. `pixelart_workbench lint --rules outline_gap,orphan_pixel`: 0 errors, 0 warnings.
5. I downloaded the workbench result. It is identical to the local plan, pixel for pixel.
6. I did not use an AI generation. A pixel edit gives exact control and does not touch the locked parts (face, helmet, legs, boots).

### The edit (instruction given to the workbench)

Reason text: "Issue 79: rifle body and barrel 1-2 px to torso centre, light metal barrel, bent left arm, vest restored".

- **Stock:** not changed. Dark block at x 25–31, y 45–50, with its light top-left edge. It touches the screen-left shoulder at the same point.
- **Rifle body:** 4 px wide at x 31–34, y 50–53. Black edge at x 30 and x 35, top edge at y 49. Metal tones from left to right: `#827666`, `#aaa48c`, `#625f5f`, `#383125`. Start body: x 30–32. Centre moves +1.5 px.
- **Barrel:** 2 px wide at x 33–34, y 54–56. `#aaa48c` (light edge) and `#625f5f`. Black edge at x 32 and x 35, bottom edge at y 57. The tip at y 56 is `#d6d1a2` / `#aaa48c`. Start barrel: x 31–33. Centre moves +1.5 px. The barrel is narrower than the body, so the stock, the body and the barrel have 3 different shapes.
- **Right hand (screen left):** stays at the grip, at x 27–29, y 51–52 (`#ac7a5d`, `#965e4b`, `#855849`). It touches the left edge of the rifle body at x 30.
- **Left hand (screen right):** moved up from the barrel tip to the front of the rifle body, at x 36–38, y 51–52 (`#ac7a5d`, `#965e4b`, `#855849`). It touches the body edge at x 35. Black edge above (y 50) and below (y 53).
- **Left arm:** upper arm goes straight down from the shoulder, 4 px of colour at x 47–50, y 47–52. Inner edge `#000000` at x 46, outer edge `#000000` at x 51 (the start outer edge, extended by 2 rows). Elbow at x 46–50, y 52–53, rounded at the bottom-outer corner (x 49–51, y 53–54). The forearm goes to the left, across the vest, to the wrist at x 39. It has 2 rows of colour near the elbow (y 52–53) and 1 row at the wrist (y 52). Thus it narrows to the wrist. Colours: `#5b443a`, `#6b5343`, `#977b62`, `#a58e78` (light on top and on the outer side, the light comes from the top-left).
- **Vest:** the old diagonal arm and the old left hand covered the vest at y 54–56, x 36–42. I filled these pixels with the dark vest tones `#262017`, `#383125`, `#444132`, `#5b443a`. The old barrel pixels at x 30–31, y 55–57 and x 31, y 58 are now transparent, because the barrel moved to the right.

## Cost

| | Before | After |
| --- | --- | --- |
| Generations used | 51 | 51 |
| Generations remaining | 1949 | 1949 |
| Credits | $0.00 | $0.00 |

PixelLab generations used in this step: **0 of 6**. The upload, workbench edit and lint tools are free.

## Automatic measurements

| Measurement | Result |
| --- | --- |
| Canvas | 80 × 80, RGBA, alpha 0 or 255 only |
| Changed pixels | 128, all in box x 28–51, y 47–58 |
| Rows 0–46 (helmet, ears, face, snout, shoulders) | identical |
| Stock x 25–31, y 45–49 and x 25–29, y 50 | identical (x 30–31, y 50 was the top of the old rifle body) |
| Rows 57–79 at x ≥ 36, and all rows 59–79 (legs, boots) | identical |
| Row 57–58 changes | only x 30–31, y 57 and x 31, y 58 (old barrel tip and its edge, now transparent) |
| Lower vest y 55–56, x ≥ 43 | identical |
| New colours outside the A-clean palette | 0 |
| Sprite bounding box | start (21,16)–(55,66), result (21,16)–(55,66): same |
| Colours in the frame | start 28, result 29 (`#625f5f` from the palette is new) |

## Checks (on `compare.png`)

| # | Check | Result | Proof |
| --- | --- | --- | --- |
| 1 | Face, snout, ears and helmet: same pixels on the same rows | PASS | Rows 0–46 identical |
| 2 | Shoulders stay. The stock touches the same point on the screen-left shoulder | PASS | Rows 0–46 identical; stock block x 25–31, y 45–49 identical |
| 3 | Rifle body and barrel 1–2 source px closer to the torso centre | PASS | Body x 30–32 → x 31–34; barrel x 31–33 → x 33–34. Each centre moves +1.5 px |
| 4 | Lighter metal edge separates the barrel from the vest. The barrel has a visible tip | PASS | `#aaa48c` light edge on the barrel and the body; tip `#d6d1a2` at y 56 with a black edge below |
| 5 | Right hand touches the grip. Left hand touches the front of the rifle body | PASS | Right hand x 27–29 next to the body edge x 30; left hand x 36–38 next to the body edge x 35 |
| 6 | Left sleeve meets the forearm at one elbow. Wrist meets the hand without a gap | PASS | One bend at x 46–50, y 52–53; wrist pixel x 39, y 52 touches the hand pixel x 38, y 52 |
| 7 | Legs and boots match pixel for pixel. Boot soles on the original rows | PASS | Leg and boot area identical; bounding box bottom y 66 in both |
| 8 | Outside the rifle, hands, left arm and exposed vest: pixel for pixel the same | PASS | All 128 changes are rifle, hand, arm or exposed vest pixels (box x 28–51, y 47–58) |

## Appearance checks (my own look at `compare.png`)

| # | Check | Result | What I see |
| --- | --- | --- | --- |
| 1 | At 1×, a player can see a rifle against the vest | PASS | The light grey body and barrel show as a short light bar below the dark stock. In the start frame the rifle is dark on the dark vest |
| 2 | At 1×, the recruit looks ready: rifle at the shoulder, barrel forward | PASS | Stock at the screen-left shoulder, barrel points down (toward the viewer) |
| 3 | At 4×, the left arm looks like a bent arm in a sleeve. No bulge at the elbow | PASS | Straight upper arm, one rounded elbow, the outer edge moves out by 1 px only. No added lump |
| 4 | Forearm in proportion to the upper arm; hand reaches the rifle with no stretched wrist | PASS | Upper arm 4 px wide, forearm 2 px, wrist 1 px. The forearm is across the vest; the hand is on the rifle body |

## Keep and Forbidden

| Item | Result |
| --- | --- |
| Keep 1–3: face, south view, shoulders, torso size, legs, boots, ground point | Kept (see measurements) |
| Keep 4: rifle forward and a little down, both hands on it | Kept |
| Keep 5: start colours and transparency outside the edit, transparent 80 × 80 canvas | Kept |
| Forbidden 1: new character from text, rejected #76 frame | Not used. Start: approved round 4 frame only |
| Forbidden 2: rifle pose from the arm reference | Not copied. Only the sleeve width |
| Forbidden 3: stock at the chest centre, rifle lower, pointing at the ground | No. Stock did not move. Barrel tip on the same row as before (y 56–57) |
| Forbidden 4: lump on the sleeve | No |
| Forbidden 5: recolour of the frame, muzzle flash | No |

## Known limits

1. The forearm goes across the vest almost horizontally. At 4× it can look like a strap if the reviewer looks only at the colours. The light top row (`#977b62`) and the elbow corner show that it is an arm.
2. `docs/log/CHANGELOG.md` was not changed, because this task permits files only in `docs/design/visual/candidates/issue-79/`. Claude adds the log line when the candidate is approved.
