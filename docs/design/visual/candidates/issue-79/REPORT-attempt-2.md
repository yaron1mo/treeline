# Issue 79: art step report, attempt 2

## Result

| File | What |
| --- | --- |
| `south-ready-01.png` | 1 frame, 80 × 80 px, transparent (RGBA, alpha 0 or 255 only). Replaces the attempt 1 frame. |
| `compare.png` | 688 × 464 px, background `#6b7a4a`, nearest-neighbour scaling. Top row: start (left) and result (right) at 4×, aligned canvases. Bottom row: the same pair at 1×. The labels are above the frames, outside them. |

No GIF, as the spec says.

## Start files

1. I edited a new copy of `docs/design/visual/approved/recruit/ready-south/south-walk-01.png`. I did not start from the attempt 1 frame.
2. Arm thickness from `docs/design/visual/approved/recruit/a-clean/straight-walk-01.png`: 4 px of colour and a 1 px dark edge. I did not copy the arm pose or the rifle pose from this file.
3. All new pixel colours are from `docs/design/visual/approved/palette-a-clean.png` (measured: 0 new colours outside the palette).

## Fixes from the attempt 1 review

| Fix | What I did |
| --- | --- |
| 1. Diagonal bend; elbow slightly below the left hand | The upper arm goes from the shoulder (x 47–50, y 49) diagonally down and to the left to the elbow (x 46–47, y 54). The hand is at y 51–52. The elbow is 2–3 rows below the hand. The arm now has a V shape, not a square corner. |
| 2. Forearm from the elbow to the front of the rifle body; narrow wrist only in the last 1–2 px | The forearm goes up and to the left from the elbow to the wrist. It is 3 px high at x 42–45 and 2 px high only at x 40–41 (the wrist). The wrist touches the hand at x 39. |
| 3. Stock contact unchanged; visible side edge between body and narrower barrel | The stock is not changed (rows 45–48 identical, row 49–50 identical at x 25–29). The rifle body is 5 px wide (x 31–35, y 50–53). The barrel is 3 px wide (x 32–34, y 54–56). The black outline steps in by 1 px on both sides at y 54. |
| 4. Shorter bright stripe on the body; keep light barrel edge and pale tip | The body has only 2 light pixels (`#aaa48c`, x 32–33, y 50). The rest of the body is dark metal (`#827666`, `#625f5f`, `#52523f`). The barrel keeps a light left edge (`#aaa48c`, x 32, y 54–55) and a pale tip (`#d6d1a2`, y 56) with a dark bore pixel (`#18130e`) next to it. |
| 5. Check 1× first | I looked at the 1× pair first (see "Appearance checks"). |

## Method

1. I planned each pixel by hand in a script. The plan starts from the start frame. Each changed row is written as a row of colour letters.
2. I uploaded the start frame (`get_upload_url`).
3. I applied the plan with `pixelart_workbench edit`: one `patch_pixels` operation, layer `image`, frame 1, 124 pixels. Each pixel has a guard (the workbench sets it only if the pixel has the expected start colour). All 124 guards passed.
4. `pixelart_workbench lint --rules outline_gap,orphan_pixel`: 0 errors, 0 warnings.
5. I downloaded the workbench result. It is identical to the local plan, pixel for pixel.
6. I did not use an AI generation. A pixel edit gives exact control and does not touch the locked parts (face, helmet, shoulders, legs, boots).

### The edit (instruction given to the workbench)

Reason text: "Issue 79 attempt 2: V-bent left arm (elbow below hand), rifle body 5 px with side step to 3 px light barrel and pale muzzle, vest restored".

- **Stock:** not changed. It touches the screen-left shoulder at the same point.
- **Rifle body:** x 31–35, y 50–53. Outline: x 30 and x 36, top y 49. Colours: left column `#827666`, top light `#aaa48c` (2 px), then `#625f5f` and `#52523f`. Start body: x 30–32 (centre 31). New centre 33: +2 px.
- **Barrel:** x 32–34, y 54–56. Outline x 31 and x 35, bottom y 57. Light edge `#aaa48c` on the left, `#625f5f` and `#52523f`. Muzzle row y 56: `#d6d1a2`, `#18130e` (bore), `#aaa48c`. Start barrel: x 31–33 (centre 32). New centre 33: +1 px.
- **Right hand (screen left):** at the grip, x 27–29, y 51–52 (`#ac7a5d`, `#965e4b`, `#855849`). It touches the body outline at x 30.
- **Left hand (screen right):** at the front of the rifle body, x 37–39, y 51–52 (`#ac7a5d`, `#965e4b`, `#855849`). It touches the body outline at x 36.
- **Left arm:** upper arm 4 px wide at y 49–52 (x 47–50, then x 46–49), 3 px at y 53, 2 px at y 54 (the elbow). Outer edge steps in diagonally (x 51 → 50 → 49 → 48 → 47), so the elbow is round and has no bulge. Inner corner (crotch of the V) at x 44–45, y 51. Forearm x 40–45: top row light (`#977b62`, `#a58e78`), middle `#78654a`, bottom shade `#6b5343`. Upper arm: light inside (`#977b62`, `#a58e78`), shade outside (`#78654a`, `#6b5343`, `#5b443a`).
- **Vest:** the old diagonal arm, the old hand and the old barrel covered the vest at x 36–42, y 54–56. I filled these pixels with the dark vest tones `#262017`, `#383125`, `#444132`, `#5b443a`. The old barrel edge at x 29–30, y 54–57 is now transparent, because the barrel moved to the right.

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
| Changed pixels | 124, all in box x 28–50, y 49–57 |
| Rows 0–48 (helmet, ears, face, snout, shoulders, top of the stock) | identical |
| Rows 57–79 at x ≥ 36, and all rows 58–79 (legs, boots) | identical |
| Row 57 changes | only x 30 (old barrel outline, now transparent) and x 31 (new barrel outline) |
| New colours outside the A-clean palette | 0 |
| Sprite bounding box | start (21,16)–(55,66), result (21,16)–(55,66): same (inclusive) |
| Colours in the frame | start 28, result 29 (`#625f5f` from the palette is new) |

## Checks (on `compare.png`)

| # | Check | Result | Proof |
| --- | --- | --- | --- |
| 1 | Face, snout, ears and helmet: same pixels on the same rows | PASS | Rows 0–48 identical |
| 2 | Shoulders stay. The stock touches the same point on the screen-left shoulder | PASS | Rows 0–48 identical; stock x 25–29, y 49–50 identical |
| 3 | Rifle body and barrel 1–2 source px closer to the torso centre | PASS | Body centre x 31 → 33 (+2); barrel centre x 32 → 33 (+1) |
| 4 | Lighter metal edge separates the barrel from the vest. The barrel has a visible tip | PASS | `#aaa48c` edge at x 32, y 54–55; pale tip `#d6d1a2` and bore at y 56, black edge below at y 57 |
| 5 | Right hand touches the grip. Left hand touches the front of the rifle body | PASS | Right hand x 27–29 next to the body edge x 30; left hand x 37–39 next to the body edge x 36 |
| 6 | Left sleeve meets the forearm at one elbow. Wrist meets the hand without a gap | PASS | One elbow at x 46–47, y 54; one inner corner at x 44–45, y 51. Wrist x 40 touches hand x 39 on rows 51–52 |
| 7 | Legs and boots match pixel for pixel. Boot soles on the original rows | PASS | Leg and boot area identical; bounding box bottom y 66 in both |
| 8 | Outside the rifle, hands, left arm and exposed vest: pixel for pixel the same | PASS | All 124 changes are rifle, hand, arm or exposed vest pixels |

## Appearance checks (my own look at `compare.png`, 1× first)

| # | Check | Result | What I see |
| --- | --- | --- | --- |
| 1 | At 1×, a player can see a rifle against the vest | PASS | A grey metal shape hangs below the dark stock, on the screen-left half of the torso. It is a different colour from the brown vest. The shape is small, because the sprite is small. |
| 2 | At 1×, the recruit looks ready: rifle at the shoulder, barrel forward | PASS (weak) | The stock is at the shoulder and both hands hold the rifle. In a south view the barrel points at the viewer, so it is short. The light muzzle with the dark bore shows that the barrel points forward. This is the weakest point of the frame. |
| 3 | At 4×, the left arm looks like a bent arm in a sleeve. No bulge at the elbow | PASS | The upper arm goes down diagonally, the elbow is round and below the hand, the forearm goes up to the rifle. The outer edge steps in by 1 px per row, so there is no lump. |
| 4 | Forearm in proportion to the upper arm; hand reaches the rifle with no stretched wrist | PASS | Upper arm 4 px wide, forearm 3 px, wrist 2 px for only 2 px of length. Upper arm and forearm have almost the same length (about 7 px). |

## Keep and Forbidden

| Item | Result |
| --- | --- |
| Keep 1–3: face, south view, shoulders, torso size, legs, boots, ground point | Kept (see measurements) |
| Keep 4: rifle forward and a little down, both hands on it | Kept |
| Keep 5: start colours and transparency outside the edit, transparent 80 × 80 canvas | Kept |
| Forbidden 1: new character from text, rejected #76 frame | Not used. Start: approved round 4 frame only |
| Forbidden 2: rifle pose from the arm reference | Not copied. Only the sleeve width |
| Forbidden 3: stock at the chest centre, rifle lower, pointing at the ground | No. The stock did not move. The barrel tip is 1 row higher than before (y 56, start y 57) |
| Forbidden 4: lump on the sleeve | No |
| Forbidden 5: recolour of the frame, muzzle flash | No. The pale tip stays inside the barrel outline |

## Known limits

1. In a south view the barrel points at the viewer. At 1× it can only be short. The light muzzle and the dark bore are the only signs of "forward".
2. There are internal black lines above the left hand (y 50) and below it (y 53). They separate the hand from the vest, but they are heavy at 4×.
3. `docs/log/CHANGELOG.md` was not changed, because this task permits files only in `docs/design/visual/candidates/issue-79/`. Claude adds the log line when the candidate is approved.
