# Treeline unit art | Stage 0 | 2026-12-14

Astra, Codex. Exact model ID **`gpt-6.3-astra`**. I checked the `-m` argument of this running Codex process.

**Start with M1. Test M5 against it.** Keep the approved diagonal as the control. The hard test is a left profile that still looks like the same recruit. Then change only the helmet and gear for the regular.

## Ranking for Treeline

These are predictions. I made no images or models. Stage 0 cost $0 in generation fees.

| Rank | Method | Reason |
| --- | --- | --- |
| 1 | [M1 · 2D layers](M1.md) | It keeps approved pixels and reuses the same body under each new item. The side view needs proof. |
| 2 | [M5 · 3D guide and 2D paint](M5.md) | One rig fixes the views and motion. Small edits can restore the face and helmet if the guide fits. |
| 3 | [M2 · Mesh to pixels](M2.md) | One model gives the most repeatable views and layers, but the small input hides shapes that the render needs. |
| 4 | [M3 · Voxels](M3.md) | Parts fit well across units. At 40°, cube edges can break the small curved shapes that identify this recruit. |
| 5 | [M4 · Image redraw](M4.md) | A good single drawing gives little control over the next view or the pixels under a removable helmet. |

I rank consistency with the recruit above consistency within a new style. M5 moves ahead if M1 loses the profile or needs a new drawing for each walk frame. M2 moves ahead of M5 if the plain render passes the same blind test.

## What I checked

I read the [test](../../../unit-style-test.md), [vision](../../../vision.md), [art proposal](../../../art-pipeline.md) and [approval notes](../../../visual/approved/README.md).
I inspected both ready images and all 16 walk PNGs in [final](../../../visual/approved/recruit/final/).
I counted pixels in the original PNGs. Coordinates start at 0. Bounds include all visible pixels, including gear.

| File | Visible columns | Visible rows | Visible pixels | RGB colours | Pixels outside A-clean |
| --- | --- | --- | ---: | ---: | ---: |
| [Diagonal](../../../visual/approved/recruit/final/diagonal-ready-01.png) | 20–55 | 15–66 | 1,152 | 27 | 0 |
| [Straight](../../../visual/approved/recruit/final/straight-ready-01.png) | 22–57 | 20–73 | 1,263 | 911 | 1,212 |

- Both files measure 80 × 80 px. Each matches its walk frame 01 byte for byte. All 18 PNGs have only clear or opaque pixels.
- The [A-clean file](../../../visual/approved/palette-a-clean.png) has 32 opaque swatches. The notes say 31. Use the 27 diagonal colours for the first recruit pass. All 27 occur in the file. Keep the file as the limit for later parts.
- All other walk PNGs use only A-clean colours. Use the straight view for shape. Do not sample its 911 colours for the palette.
- Both [walk previews](../../../visual/approved/recruit/final/walk/) use 8 frames at 120 ms each. The diagonal bottom row varies from 64 to 67. The straight bottom row varies from 71 to 73.
- The helmet takes much of the upper half. A dark rim separates it from the pink face. Small warm marks break up the olive and brown areas. The legs move under a much steadier upper body.
- The diagonal has 30 opaque pixels on row 26 and 33 on row 34. This gives a quick check on the dome. The olive colours `#444132` and `#52523F` cover 357 of 1,152 pixels (31%). Use these numbers to spot drift in a new diagonal. Do not force the profile to have the same counts.

## Same checks for all methods

1. Keep the originals unchanged. Use a copy with the feet at row 74 for the new work. I count row 74 from 0. The ready diagonal needs 8 px down if the lowest boot marks contact. Check the boot before shifting. Keep one ground point through the walk. Do not align each frame to its lowest pixel.
2. Reject a wrong view, size, camera or ready pose before scoring. Use 45° front-left and 90° left. Check the face, ear overlap, shoulders and both hands. Keep the camera about 40° above ground. Keep the light at the top left.
3. Save body, head, helmet, gear and weapon on the same grid. Give each visible pixel one owner. Split a part into front and back masks where necessary. Keep hidden surfaces for swaps. Check the 1 px dark outer edge on the complete unit.
4. Remove the helmet. Check the head for holes and old shadows. Put the helmet back. Require 0 changed visible pixels and 0 changes to transparency against that method’s finished composite. Ignore RGB in clear pixels. Check the bare head separately. A perfect rebuild can still hide a hole.
5. Compare at 1×, 4× and on a phone. Set the **body** to 6.5 mm with a ruler. A 50 px body then has 0.13 mm per source pixel. The 80 px canvas spans 10.4 mm. Do not size the whole canvas to 6.5 mm.
6. Hide method names. Score views and layers separately on the test scale of 1–5. Leave unit consistency open until Stage 2. Compare the regular with the recruit on the same base. Flag changes outside the new item masks and their contact shadows.
7. For the walk, play the last frame into the first. Check each contact foot and the helmet rim. Use the original walk for timing. For deaths, keep defenders whole. Test separate attacker parts later under the vision rules.

## Budget and time

All figures are estimates for planning. No generation or production timing test took place.
Each method file gives the time from a cold start. **The 4 h limit covers all 5 methods for this agent.** Even the low estimates total 10 h before reuse.

| Method | Stage 1 alone | 30 units with walk | Extra service cost for 30 units |
| --- | ---: | ---: | ---: |
| M1 | 1–2 h | 124–232 h | $0 with available subscription capacity |
| M5 | 3–6 h | 136–256 h | $0–4.80 plus existing subscription |
| M2 | 2–5 h | 100–190 h | $0–4.80 |
| M3 | 3–6 h | 130–250 h | $0 |
| M4 | 1–2.5 h | 190–352 h | $3.60–14.40 for the hosted plan |

I assume 3 body families, 10 units per family, 8 real directions and 8 walk frames per direction.
That gives 192 base frames and 1,920 final frames. Frame 01 also serves as ready where the poses match.
Each estimate includes 16 h for a final check at 30 s per composite. It excludes deaths, game integration, wages and new hardware.
The family estimate includes the first base, tools and walk. Each unit also has a cost for fitting parts.
For example, M1 allows 2–4 h per unit. That leaves only 15–30 min per direction for all 8 frames together.
If the regular takes 1 h per direction, the item work alone rises to 240 h for 30 units.
For 30 unique bodies, replace 3 with 30 in each family estimate. Time the first family and the regular before ordering the rest.

**Proposed Stage 1 schedule.** Allow 15 min for common checks and 20 min for final review. Use 40 min for M1, 55 min for M2, 45 min for M3, 30 min for M4 and 35 min for M5.
Start any slow mesh job early. Reuse the M2 source for M5. Save a progress file before 45 min pass.
These limits are for tests. Record a failure if a method cannot meet the rules. Do not submit a lower standard.
For M2, M3 and M5, include the model and a screenshot with any result.

Use free tools first. Reserve at most 2 fal mesh calls at $0.80 and 12 redraws at up to 2 billed MP each at $0.03/MP.
That gives **$2.32** in planned paid calls across the stage. Stop before the $5 limit. Count actual charges, including retries.
Reserve up to 20 PixelLab generations for M1 and 12 for M5. Count actual generations against the shared limit of 100.
Log the service, exact model ID, input, settings, seed if available, price and running total. Save the scripts and licence evidence.
Use the [test output rules](../../../unit-style-test.md) for all deliverables. No paid call took place in this research.
