# Report: issue 123, attempt 1 (armoured_recruit walk)

## 1. Summary

PixelLab made 3 variants for each view. The straight walk (v1) passes the checks. The front-left walk (v2) does not pass. Its boots slide, and the loop jumps from frame 08 to frame 01. The diagonal view needs a rework.

## 2. Deviation from the spec

1. The spec says "variants = 1 per view per try" and a ceiling of 4 calls. The operator rules say "3 PixelLab variants for each try". We followed the operator rule. We sent 6 calls (6 generations). This is 2 generations more than the spec ceiling.
2. Variant 1 of each view uses the spec seed (12301, 12302). Variants 2 and 3 use new seeds (12311, 12321 and 12312, 12322). We did not use the rework seeds 12303 and 12304. They stay available for attempt 2.
3. All other field values are as in the spec, without change.
4. PixMiniMax has no mask input. The spec says "mask_image = unsupported; omit". Thus no mask protects the face, helmet and armour. The model kept them by itself. The "mask region" (boots, legs, lower belly) is only on the review guide.
5. The guide was not sent to PixelLab. The spec says: "Use the guides for review beside the raw results."

## 3. PixelLab calls

Tool: REST v2 `POST https://api.pixellab.ai/v2/animate-pixminimax`. 6 calls. Each call cost 1.0 generation.

Request body (identical for all calls, except `first_frame`, `direction` and `seed`):

| Field | Value |
|---|---|
| `first_frame` | `docs/design/visual/approved/armoured_recruit/v2/straight.png` or `diagonal.png`, base64, not changed |
| `description` | "Walks slowly in place. One boot plants and carries the weight. The belly sways slightly over that boot as the other takes a short step. The boots exchange roles. The next step flows into the first." |
| `subject_description` | "Heavy unarmed zombie pig, broad belly, dirty olive helmet, brown armour, pink snout, dark pixel outline" |
| `initial_pose` | "Standing on two boots with empty hands beside the belly" |
| `view` | `low top-down` |
| `direction` | `south` (straight), `south-west` (diagonal) |
| `frame_count` | 8 |
| `no_background` | true |
| `enhance_prompt` | false |
| `seed` | see table below |
| mask / reference | No mask (not supported). The first frame is the reference. |
| `last_frame`, `drift_threshold` | omitted |

| View | Variant | Seed | Job ID | Cost |
|---|---|---|---|---|
| straight | v1 (selected) | 12301 | 01196999-d942-4064-ad0b-6b3a8c4e2f16 | 1.0 |
| straight | v2 | 12311 | 2d0c58e6-e2ce-4ac6-bbd4-1d90a2f6cc08 | 1.0 |
| straight | v3 | 12321 | ad19c9bb-981e-4479-9e3b-4c256d2407e1 | 1.0 |
| diagonal | v1 | 12302 | 71bc1930-de08-4fc5-9f24-3996efcac434 | 1.0 |
| diagonal | v2 (selected) | 12312 | a4b8a2b2-e042-4c41-b81a-8e4c00795e63 | 1.0 |
| diagonal | v3 | 12322 | dd534416-f540-4d66-b3b1-a147efd2f4e5 | 1.0 |

Balance (`get_balance`): 1474.80 generations before. 1468.80 generations after. Total cost: 6.0 generations.

Cleanup by the operator: 0 pixels.

## 4. Variant selection (appearance checks at 1×, then 4×)

| Variant | Result |
|---|---|
| straight v1 | Screen-right boot steps in frames 01–03. Screen-left boot steps in frames 05–07. Frames 04 and 08 are neutral. The planted boot stays on its column. Clear and heavy. **Selected.** |
| straight v2 | Boots alternate, but frame 08 has the screen-right boot forward and frame 01 has the screen-left boot forward. The loop jumps. |
| straight v3 | The motion is very small. The body sways from side to side, but the steps are almost not visible at 1×. |
| diagonal v1 | The front boot slides approximately 9 px to the right. In frames 05–06 the boot becomes a long stick. Rejected. |
| diagonal v2 | Both boots take visible steps. The rear boot steps out in frames 02–04. The front boot moves in below the belly in frames 05–08. Some slide. **Selected (best of 3, but not good).** |
| diagonal v3 | The front boot slides approximately 10 px. The helmet top moves 2 px. Rejected. |

## 5. Check table (selected frames)

| # | Check | Straight v1 | Diagonal v2 |
|---|---|---|---|
| 1 | 8 frames in order, join cell on sheet | PASS | PASS |
| 2 | Snout faces viewer / stays front-left | PASS | PASS |
| 3 | Each boot carries the weight once; planted boot moves ≤ 2 px | PASS (0–1 px) | FAIL (front boot moves approximately 5 px in frames 05–08) |
| 4 | Same stride and contact timing in both views; 08 leads into 01 | PASS (straight) | FAIL (different timing; front boot jumps approximately 8 px from 08 to 01) |
| 5 | Ground ticks align; helmet top and sole within 1 px of source rows | PASS (top 11–12, sole 84–85) | FAIL (top 11–12 is PASS; lowest row 82 in frames 02–03, 2 px above sole row 84) |
| 6 | Source scale beside recruit; height and width differ ≤ 5 % between views | PASS (w 64–65, h 74–75) | PASS (w 65, h 71–75; mean height 73.0 vs 74.1 = 1.5 %) |
| 7 | 0 colours outside start palette; no soft edge pixels | PASS (0 colours, 0 semi-transparent pixels) | PASS (0 colours, 0 semi-transparent pixels) |
| 8 | Face, helmet markings, armour match; hands empty | PASS | PASS |
| A1 | Heavy weight settles over each boot; both feet step | PASS | FAIL (boots slide and come together) |
| A2 | Belly sways as one mass; no new lump | PASS | PASS |
| A3 | Arms hang naturally; believable limb lengths | PASS | FAIL (frame 07: front boot is a long wedge) |
| A4 | Same angry zombie pig | PASS | PASS |

Result: straight = candidate for approval. Diagonal = REWORK. The spec rework body for the diagonal is seed 12304.

## 6. What PixelLab did well

1. It kept the face, snout, helmet markings, armour plates and empty hands in all 48 frames. The identity did not change.
2. It used only the colours of the start files. It made 0 new colours and 0 semi-transparent pixels. The de-flicker step holds the palette.
3. It kept the body size. Width stayed 64–65 px. Height stayed 71–75 px.
4. Image 0 is the input frame without change, as the API says.
5. In the straight view it made a clear left-right weight shift with short steps.

## 7. What PixelLab could not do (limits)

1. PixMiniMax has no mask, no strength and no negative prompt. The operator cannot lock the feet or the ground row.
2. In the 3/4 (front-left) view, the boots are small and partly hidden by the belly. The model makes the boots slide on the ground instead of lift and plant.
3. The model does not always end the cycle on the start pose. Then frame 08 does not lead into frame 01 (straight v2, diagonal v2).
4. The same request with a different seed gives very different motion size (straight v3 is almost static). 3 variants are necessary to get one good result.
5. The model cannot use a pose guide in this endpoint. The guide is only for review.

## 8. Suggestions for attempt 2 (for Astra)

1. Diagonal only. The straight view can stay.
2. Option: send `last_frame` = the approved `diagonal.png`. This can force frame 08 to lead into frame 01. The spec now says "last_frame = omit". Astra must approve this change.
3. Option: a description that says "lifts each boot clearly off the ground; the planted boot does not slide".
