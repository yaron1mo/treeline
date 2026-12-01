# Issue #97, attempt 1: recruit normal death (fall + corpse)

Operator: Claude (pixel artist operator). Date: 2026-12-01. PixelLab draws all generated frames. Hand cleanup: 0 px.

## Selection

| View | Selected seed | Result |
|---|---|---|
| straight | **9702** (v2) | Best of 3. Not ready for approval: see faults F1–F3. |
| diagonal | **9701** (v1) | Best of 3. Usable candidate with known faults F4–F6. |

Files: `<seed>/<view>-fall-01..05.png`, `<seed>/<view>-corpse-01.png`, `<seed>/preview/*.gif` for all 3 seeds.
`compare.png` = selected seeds, `key | fall-01 … fall-05 | corpse` at 1×, 3× and 4×, plus `key | corpse` at 4×.
Red ticks in the margin = ground row (left) and ground column (below) of the key.
`compare-variants-1x.png` and `compare-variants-4x.png` = `start | guide | v1 | v2 | v3` for each view.
Raw PixelLab output (5 images, image 0 = echo of the input): `raw/<view>/variant-<v>-attempt-1-raw.png` (v1 = 9701, v2 = 9702, v3 = 9703).
Guide strips: `guide/<view>-guide-strip.png` (flat colour blocks, made by the operator, review only, not sent to PixelLab, as the plan says).

## PixelLab calls

Balance before: 1548.5 generations. Balance after: 1542.0. Total cost: **6.5 generations** (budget 20).

All animation calls: REST `POST /v2/animate-pixminimax`, fields from the spec plan without change:
`first_frame` = approved key PNG (base64), `frame_count` 4, `view` "low top-down", `no_background` true, `enhance_prompt` false, no `last_frame`.
No mask (this route animates the whole sprite). Reference = the `first_frame`.

Text, straight (exact):
> A hit from the front tips the pig stiffly backward toward the top of the screen. Both boots stay planted. Both hands let go of the rifle as the torso tips. The pig lands flat on its back with its helmet on. The rifle lands beside the body. Both lie still.

Text, diagonal (exact):
> A hit from the front tips the pig stiffly backward toward the top-right of the screen. Both boots stay planted. Both hands let go of the rifle as the torso tips. The pig lands flat on its back with its helmet on. The rifle lands beside the body. Both lie still.

| # | Tool | View | Seed | first_frame | Frames returned | Kept indices | Cost (gen) |
|---|---|---|---|---|---|---|---|
| 1 | animate-pixminimax | straight | 9701 | `approved/recruit/final/straight-ready-01.png` | 5 | 1,2,3,4 | 1.0 |
| 2 | animate-pixminimax | straight | 9702 | same | 5 | 1,2,3,4 | 1.0 |
| 3 | animate-pixminimax | straight | 9703 | same | 5 | 1,2,3,4 | 1.0 |
| 4 | animate-pixminimax | diagonal | 9701 | `approved/recruit/final/diagonal-ready-01.png` | 5 | 1,2,3,4 | 1.0 |
| 5 | animate-pixminimax | diagonal | 9702 | same | 5 | 1,2,3,4 | 1.0 |
| 6 | animate-pixminimax | diagonal | 9703 | same | 5 | 1,2,3,4 | 1.0 |
| 7 | reduce-colors | straight | 9701 | images 1–4, `palette_image` = `approved/palette-a-clean.png`, `dithering` none | 4 | – | 0.1 |
| 8 | reduce-colors | straight | 9702 | same | 4 | – | 0.1 |
| 9 | reduce-colors | straight | 9703 | same | 4 | – | 0.1 |
| 10 | reduce-colors | diagonal | 9701 | same | 4 | – | 0.1 |
| 11 | reduce-colors | diagonal | 9702 | same | 4 | – | 0.1 |

Diagonal 9703 had 0 colours outside A-clean, so it got no palette call (plan step 8).
Before the palette call, the straight frames had 51–76 colours outside A-clean; diagonal 9701 and 9702 had 6 and 14 (only in image 1). After: 0.
Image 0 was discarded. `fall-01` = file copy of the key. Corpse = file copy of `fall-05` (after the palette call).

## What PixelLab did well

1. The fall reads at 1×: hit, tip, landing, lying still. Each of the 6 runs ends in a stable pose (images 3 and 4 are nearly the same).
2. In 5 of 6 runs, the hands release the rifle and the rifle lands next to the body as one rifle. Rifle shape and gunmetal stay clear at 1×.
3. The helmet stays on the head in all runs. No flying helmet.
4. Diagonal: the body falls away to the screen right, opposite the facing. The scale and palette stay close to the key.
5. Cost: 1 generation per animation call, as in #96.

## What PixelLab could not do (limits)

1. **Identity jump at image 1.** The key frames show the head down, with the helmet over the face. In every run, image 1 lifts the head and shows a big front face with eyes. In the straight view the head also becomes larger and the body stands taller (top row 20 → 5). At 1× in motion this shows as a "pop" between `fall-01` and `fall-02`.
2. **Straight view: no real tip toward the top.** PixelLab draws the corpse as a top view of a pig lying spread-eagle, feet toward the viewer. The body does not tip; it changes to the lying pose. The boots leave row 73 in images 1–2 (bottom row 65–70), then come back.
3. **Straight colour shift.** The straight key has 911 colours (904 outside A-clean, see spec Assumption 1). The generated frames use other skin tones. After the palette call, the face becomes darker red than the key (visible colour change after `fall-01`).
4. **Blood, not asked for.** Diagonal 9702 image 1 adds a red blood burst. The text did not ask for it and the route has no negative field. Seed 9702 diagonal is rejected.
5. **Feet slide in the diagonal.** The legs end to the screen left of the start point (ground column), not planted.
6. The rifle is lowered toward the hip in image 1 in most runs before it is released (spec Forbidden 4).

## Checks (selected seeds)

| # | Check | Straight 9702 | Diagonal 9701 |
|---|---|---|---|
| 1 | `fall-01` identical to key | PASS (file copy) | PASS (file copy) |
| 2 | 5 fall frames; last fall = corpse | PASS | PASS |
| 3 | Boots stay at the ground marks | FAIL (boots rise to row 66 in fall-02, back to 73 at fall-04) | FAIL (bottom row stays 63–66, but the legs move left of the ground column) |
| 4 | Torso tips toward screen-top / top-right | FAIL (pose change to a top view, no tip) | PARTIAL (tips to the right; the head goes right, not up) |
| 5 | Both hands release one rifle; rifle beside body at the end | PASS | PASS |
| 6 | One helmet on the head; recruit identifiable | PARTIAL (helmet on; face and head size change at fall-02) | PARTIAL (helmet on; face shown from fall-02) |
| 7 | Clear margin, nothing touches an edge | PASS (min 5 px) | PASS (min 5 px) |
| 8 | Scale, colours, outline; no colour flash | FAIL (taller body at fall-02, darker red face after fall-01) | PASS (A-clean, same scale; small face colour change) |

## Appearance checks (1× in motion)

| # | Check | Straight 9702 | Diagonal 9701 |
|---|---|---|---|
| 1 | Hit, backward tip, landing; footing kept | FAIL (pop to a new pose, no tip) | PASS with fault (feet slide left) |
| 2 | Believable limbs, no bulge or thin line | PASS | PASS |
| 3 | Rifle reads as a rifle in hands and on ground | PASS | PASS |
| 4 | Last pose = dead recruit on its back, open hands, separate rifle | PASS | PASS |
| 5 | Slightly comic or neutral tone | PASS (sad face, comic spread-eagle) | PASS |

Other seeds: straight 9701 and 9703 have the same faults as 9702 (9703 keeps the rifle near the hand). Diagonal 9703 keeps the rifle close to the hand at the end; diagonal 9702 has blood (forbidden).

## Known faults (selected seeds)

- F1 straight: identity and size pop at fall-02 (head lifts, face shown, body taller).
- F2 straight: boots leave the ground row in fall-02/03.
- F3 straight: face colour darker red than the key after the palette call.
- F4 diagonal: head and face pop at fall-02 (face shown under the helmet).
- F5 diagonal: legs slide to the screen left of the ground column.
- F6 diagonal: the body goes right, not up-right; the rifle is lowered before release (fall-02).

## Suggestion for attempt 2 (for Astra)

The faults F1 and F4 come from the route: PixMiniMax re-reads the head-down key frame as a new front pose. `frame_count` 8 does not fix this. A distinct `last_frame` (an approved corpse frame) or an `initial_pose` / `subject_description` caption could keep the head down; these fields are not in the current plan, so I did not use them.
