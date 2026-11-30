# Issue #82: ready pose, rifle toward the viewer (candidates)

Attempt 1 (operator: Claude, PixelLab `inpaint-v3`): FAIL. See `REPORT-attempt-1.md`.

Attempt 2 (operator: Claude, PixelLab `inpaint-v3`, new guide only): FAIL. See `REPORT-attempt-2.md`.

- Changed control: `guide-sketch-attempt-2.png` (review fixes 1–7). Mask, description and `crop_to_mask: false` not changed.
- Calls: 3 x `inpaint-v3` (seeds 1182, 2182, 3182, 10.0 generations each), 1 x `reduce-colors` (0.1). Balance: 1802.5 before, 1772.4 after (30.1 used).
- Chosen: `straight-ready-01-attempt-2.png` = v2 (seed 2182), 0 pixels cleaned by hand. Checks passed: v1 1/10, v2 4/10, v3 3/10.
- All 3 again draw a side-view barrel to image right and a column between the legs. Stopped (review fix 9): images 7–12 not used. Claude must decide a new approach.

Attempt 1 details:

- Start: `approved/recruit/pro-rifle/straight-rifle-wip.png`. Body pixels for the guide: `approved/recruit/a-clean/straight-walk-01.png`. Palette: `approved/palette-a-clean.png`.
- Inputs: `guide-sketch.png` (inpainting image), `mask.png` (white = redraw x 22–56, y 48–79 without the legs at y 62–79).
- Calls: 3 x REST v2 `inpaint-v3` (seeds 1082, 2082, 3082, 10.0 generations each), 1 x `reduce-colors` (0.1). Exact fields: see the report.
- Balance: 1832.6 before, 1802.5 after (30.1 used).
- Chosen: `straight-ready-01.png` = v3 (seed 3082), 0 pixels cleaned by hand. Checks passed: v1 1/10, v2 1/10, v3 5/10.
- Main faults in all 3: side-view rifle with barrel to image right; grip/magazine column on the legs to y 58–59; hands of 8–11 px.
