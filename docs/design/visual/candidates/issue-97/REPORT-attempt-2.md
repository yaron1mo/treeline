# Issue #97, attempt 2: recruit normal death, straight view retry

Operator: Claude (pixel artist operator). Date: 2026-12-01. PixelLab draws all generated frames. Hand cleanup: 0 px.

## Scope

Astra review of attempt 1 = REWORK. Fix 1: retry only the straight view. Keep diagonal seed `9701` (attempt 1, no change).
Attempt 2 uses the try-2 seeds of the plan: `9704`, `9705`, `9706` (v1, v2, v3). `frame_count` = 4 (plan step 6: the fault is a pose jump, not abrupt timing).

## Selection

| View | Selected seed | Result |
|---|---|---|
| straight | **9706** (attempt 2, v3) | Best of 3. Still has the pose jump at `fall-02`. Not ready for approval. |
| diagonal | **9701** (attempt 1) | Kept from attempt 1, as Astra said. |

## Files

| File | Contents |
|---|---|
| `9704/`, `9705/`, `9706/` | `straight-fall-01..05.png`, `straight-corpse-01.png`, `preview/straight-fall.gif` (3×, 8 fps, corpse held 1 s, `#6b7a4a`) |
| `raw/straight/variant-<v>-attempt-2-raw.png` | Raw PixelLab output, 5 images side by side (image 0 = echo of the input). v1 = 9704, v2 = 9705, v3 = 9706. |
| `compare.png` | Selected seeds: straight 9706 and diagonal 9701. `key \| fall-01..05 \| corpse` at 1×, 3×, 4×, plus `key \| corpse` at 4×. Red ticks = ground row (left margin) and ground column (below). |
| `compare-variants-attempt-2-1x.png`, `-4x.png` | `start \| guide \| v1 \| v2 \| v3` for the straight view. |
| `compare-attempt-1.png`, `compare-variants-attempt-1-*.png` | Attempt 1 sheets (renamed, no change). |
| `guide/straight-guide-strip.png` | Flat colour guide from attempt 1. Review only. Not sent to PixelLab (plan: "Keep the guide separate from the request"). |

## PixelLab calls

Balance before: 1542.0 generations. Balance after: 1538.7. Cost of attempt 2: **3.3 generations**. Total for the step (attempt 1 + 2): **9.8** of 20.

Animation calls: REST `POST /v2/animate-pixminimax`. Fields from the spec plan without change:
`first_frame` = `approved/recruit/final/straight-ready-01.png` (base64), `frame_count` 4, `view` "low top-down", `no_background` true, `enhance_prompt` false, no `last_frame`.
No mask (this route animates the full sprite). Reference = `first_frame`.

Text (exact):
> A hit from the front tips the pig stiffly backward toward the top of the screen. Both boots stay planted. Both hands let go of the rifle as the torso tips. The pig lands flat on its back with its helmet on. The rifle lands beside the body. Both lie still.

| # | Tool | View | Seed | Input | Images returned | Kept indices | Cost (gen) |
|---|---|---|---|---|---|---|---|
| 1 | animate-pixminimax | straight | 9704 | approved straight key | 5 | 1,2,3,4 | 1.0 |
| 2 | animate-pixminimax | straight | 9705 | same | 5 | 1,2,3,4 | 1.0 |
| 3 | animate-pixminimax | straight | 9706 | same | 5 | 1,2,3,4 | 1.0 |
| 4 | reduce-colors | straight | 9704 | images 1–4, `palette_image` = `approved/palette-a-clean.png`, `dithering` none | 4 | – | 0.1 |
| 5 | reduce-colors | straight | 9705 | same | 4 | – | 0.1 |
| 6 | reduce-colors | straight | 9706 | same | 4 | – | 0.1 |

Before the palette call, each generated frame had 50–62 colours outside A-clean. After: 0. No semi-transparent pixels.
Image 0 was discarded. `fall-01` = file copy of the key. Corpse = file copy of `fall-05` (after the palette call).

## Astra fixes (attempt 1 REWORK)

| # | Fix | Result (straight 9706) |
|---|---|---|
| 1 | Retry only straight; keep diagonal 9701 | DONE |
| 2 | Boots stay on row 73 through the first tip | FAIL. `fall-02` bottom row = 66 (7 px up). `fall-04/05` bottom row = 74. All 3 seeds lift the boots in image 1. |
| 3 | Tip starts in `fall-02`; helmet near start size | FAIL. `fall-02` is a tall front pose, top row 6 (key: 20). The head is larger. Same in 9704 (top 7) and 9705 (top 5). |
| 4 | Release from the ready grip; no rifle at the hip | PARTIAL. In `fall-02` the rifle is in the right hand, low beside the hip. It is released in `fall-03`. 9704 and 9705 do the same. |
| 5 | Face colour close to the key; clear gap beside the rifle | PARTIAL. Face is pink-red, near the key snout tone, but darker than the key helmet-shadowed face. Rifle gap is clear (PASS). |

## What PixelLab did well

1. All 3 seeds end in a clear corpse: the pig lies on its back, arms open, helmet on, one rifle beside the body.
2. 9705 and 9706 put the rifle clearly apart from the hands. The rifle keeps its shape and gunmetal colour at 1×.
3. No blood, no wounds, no flash, no flying helmet in any seed. Tone: sad, slightly comic face.
4. The scale of the lying body stays close to the key width. The canvas margin is at least 5 px.
5. Cost stays at 1 generation per animation call and 0.1 per palette call.

## What PixelLab could not do (limits)

1. **Pose jump at image 1 (all 6 straight seeds in attempts 1 and 2).** The key shows the head down with the helmet over the face. PixMiniMax always reads image 1 as a new tall front pose with the face up and the body lifted. The text "Both boots stay planted" does not stop it. The route has no mask and no negative field, so the operator cannot hold the boots or the head size.
2. **No real backward tip.** The straight body changes from standing to a top view of a pig lying spread-eagle. It does not rotate around the feet toward the top of the screen.
3. **Rifle low before release.** The rifle moves down beside the hip in image 1 in all seeds before the hands let go.
4. **Colours.** The generated frames use 50–62 colours outside A-clean. The palette call fixes this but makes the face a little darker than the key.

## Checks (straight 9706; diagonal 9701 is unchanged from attempt 1)

| # | Check | Straight 9706 | Diagonal 9701 |
|---|---|---|---|
| 1 | `fall-01` identical to key | PASS (file copy) | PASS (file copy) |
| 2 | 5 fall frames; last fall = corpse | PASS | PASS |
| 3 | Boots stay at the ground marks | FAIL (row 66 in fall-02) | FAIL, non-blocking (Astra: slight drift) |
| 4 | Torso tips toward screen-top / top-right | FAIL (pose change, no tip) | PASS (Astra) |
| 5 | Both hands release one rifle; rifle beside body | PASS (one rifle, clear gap) | PASS |
| 6 | One helmet on the head; recruit identifiable | PARTIAL (helmet on; face and head size jump at fall-02) | PASS |
| 7 | Clear margin, nothing touches an edge | PASS (min 5 px) | PASS (min 6 px) |
| 8 | Scale, colours, outline; no colour flash | FAIL (taller body at fall-02; face colour change) | PASS |

## Appearance checks (1× in motion)

| # | Check | Straight 9706 | Diagonal 9701 |
|---|---|---|---|
| 1 | Hit, backward tip, landing; footing kept | FAIL (jump up to a front pose, then a lying pose) | PASS |
| 2 | Believable limbs, no bulge or thin line | PASS | PASS |
| 3 | Rifle reads as a rifle in hands and on ground | PASS | PASS |
| 4 | Last pose = dead recruit on its back, open hands, separate rifle | PASS | PASS |
| 5 | Slightly comic or neutral tone | PASS | PASS |

Other straight seeds: 9704 keeps the rifle close to the left hand at the end and has the same jump (top row 7). 9705 has the same jump (top row 5) and an angry face in `fall-03`. 9706 is best: its boots come back nearest to row 73 at the end, and the rifle gap is clear.

## Known faults (selected seeds)

- F1 straight: pose and size jump at `fall-02` (head up, face shown, body taller, boots 7 px up). This blocks approval.
- F2 straight: rifle low beside the hip in `fall-02` before release.
- F3 straight: face a little darker than the key after the palette call.
- F4–F6 diagonal: as in attempt 1 (head turn at fall-02, slight boot drift left, rifle lowered before release). Astra: not blocking.

## Result and next step

This was try 2 of 2. Per the spec ("After 2 tries, deliver each view that passes"):
- **Deliver diagonal 9701** for Yaroslav's review.
- **Straight view: refer to Claude for a new issue.** The PixMiniMax text-only route cannot keep the boots and the head-down pose in image 1. Possible fixes for a new spec (not used here, because they are not in the plan): a `last_frame` (an approved straight corpse), `initial_pose` / `subject_description` text that says "head down, helmet hides the face", or a crop that keeps only images 2–4 with `frame_count` 8.
