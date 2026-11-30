# Issue #82, attempt 2: report (operator)

Result: **FAIL**. No variant passes the spec. The chosen frame is `straight-ready-01-attempt-2.png` (v2, seed 2182). It passes 4 of 10 Checks and 2 of 5 Appearance checks (both marginal).

**Stop (review fix 9).** All 3 variants draw a side-view rifle again: the barrel goes to image right (x 50–52) and a grip and magazine column goes down between the legs (to y 59–61). This occurred although the guide had no old column, no horizontal metal past x 43, and a clear diagonal barrel with a muzzle. I did not spend images 7–12. Claude must decide a new approach.

## Start files

- Start frame: `approved/recruit/pro-rifle/straight-rifle-wip.png`.
- Body pixels for the guide: `approved/recruit/a-clean/straight-walk-01.png`.
- Palette: `approved/palette-a-clean.png`.

## The one control change: the guide sketch

The mask, the description and `crop_to_mask: false` are the same as in attempt 1. Only the guide changed. New file: `guide-sketch-attempt-2.png`. I started from the attempt-1 guide (spec steps 1–9) and applied the review fixes 1–7:

1. x 38–43, y 52–57: pixels of `straight-walk-01.png` (old column and its top removed).
2. x 42–49, y 48–53: pixels of `straight-walk-01.png` (right end of the old receiver removed). Pixels (50, 54) and (51, 54) stay transparent, as in attempt 1.
3. Barrel: a diagonal 2 px wide `#625f5f` band from (42, 51) to (45, 53), with a `#aaa48c` pixel on the upper-right edge of each row and a `#262017` outline. Muzzle: `#000000` 2 x 2 at x 46–47, y 54–55, with a `#262017` outline (x 45–48, y 53–56). The muzzle is 5 px lower than the stock end (y 50 → y 55).
4. Magazine stub: `#444132` 2 x 2 at x 39–40, y 54–55, `#262017` outline at x 38–41, y 53–56 (bottom y 56). Walk-01 leg pixels are below it.
5. Hands: 1 x 2 `#cb877c`. Right hand at x 33, y 52–53 (outline below at y 54; `#444132` grip at x 34). Left hand at x 45, y 56–57, under the muzzle, with a `#262017` outline. Left forearm `#6b5343` at x 46–48, y 56–57, outline at x 49 and y 58.
6. Image-left arm: outline `#262017` at x 26, y 48–53. Upper arm `#6b5343` at x 27–28, y 48–50 and x 27–29, y 51–53. Lighter tone `#78654a` at (28, 53), (29, 53), (30, 54). Elbow corner outline at x 27–30, y 54–55. Forearm `#6b5343` 2 px high at x 30–32, y 53–54, outline at y 55. Stock `#444132` 3 x 3 at x 29–31, y 48–50 stays on top, outline at y 51.
7. Extra: (49, 51) was a walk-01 `#aaa48c` pixel. I changed it to `#827666` to get 0 metal pixels at x 48 or more.

Check before the calls (step 10 and review fix 7):

| Item | Result |
| --- | --- |
| Colours outside the palette | 0 |
| Pixels changed outside the white mask | 0 |
| Rightmost opaque pixel at y 54–57 | x 49 |
| Leftmost opaque pixel at y 48–53 | x 26 |
| Metal pixels (`#625f5f`, `#aaa48c`) at x 48 or more | 0 |
| Rifle grey or black pixels at y 57 or lower | 0 rifle pixels. Note: 10 dark pixels from the approved body files stay at y 58–66 (leg shadows and the gap between the legs from `straight-walk-01.png`, and kept boot pixels). They are not rifle pixels, and the spec says to copy walk-01 pixels unchanged. |

## PixelLab calls

I checked the field names in the live OpenAPI (`https://api.pixellab.ai/v2/openapi.json`) before the first call. `InpaintV3Request` has `description`, `inpainting_image`, `mask_image`, `context_image`, `bounding_box`, `seed`, `no_background`, `crop_to_mask`. All fields of the plan exist. I sent the field values unchanged. Only `seed` changed.

| # | Tool | Seed | Job id | Cost (API `usage`) |
| --- | --- | --- | --- | --- |
| 1 | REST v2 `POST /v2/inpaint-v3` | 1182 | 9071312c-cfbd-4f99-ac1c-2b4a7ed2696d | 10.0 generations |
| 2 | REST v2 `POST /v2/inpaint-v3` | 2182 | 8c777696-27d2-4a4d-a71a-413b7ad62417 | 10.0 generations |
| 3 | REST v2 `POST /v2/inpaint-v3` | 3182 | 1e5a9f1c-2f4e-4ccb-94bb-196951c2aec3 | 10.0 generations |
| 4 | REST v2 `POST /v2/reduce-colors` (3 outputs in 1 call) | – | – | 0.1 generations |

Fields of calls 1–3:

- `inpainting_image`: `guide-sketch-attempt-2.png` (base64 PNG, size 80 x 80)
- `mask_image`: `mask.png` (base64 PNG, size 80 x 80, the attempt-1 file, not changed)
- `no_background`: `true`
- `crop_to_mask`: `false`
- `seed`: 1182 / 2182 / 3182
- `description` (exact text):

  > pixel art game sprite, 1 px dark outline, 2-3 tone shading, zombie pig soldier in brown camo, front view, slight top-down tilt, compact gunmetal grey assault rifle at low ready, pointing toward the viewer and slightly down, stock tucked into his right shoulder (image left), short foreshortened barrel, dark round muzzle opening in front of his belly, short curved magazine, right arm bent close to his side, small hands on grip and forend, rifle inside the body outline, readable at small size

- Not sent (the route has no such field): `init_image`, `init_image_strength`, style image, `negative_description`, prompt enhancer. Not sent (not in the plan): `context_image`, `bounding_box`.

Fields of call 4: `images` = the 3 raw outputs, `palette_image` = `palette-a-clean.png`, `dithering` = `"none"`. The API returned 26 colours.

Balance (subscription generations): before **1802.5**, after **1772.4**. Used: **30.1** (limit for this run: 60.2). Images: 3 in this attempt, 6 for the issue. Images 7–12 not used (review fix 9).

## Files (attempt 2; the attempt-1 files are kept)

- Guide: `guide-sketch-attempt-2.png`. Mask: `mask.png` (same file as attempt 1).
- Raw outputs: `straight-ready-01-v1-attempt-2-raw.png`, `-v2-`, `-v3-` (the same files also as `variant-<v>-attempt-2-raw.png`).
- After `reduce-colors`: `straight-ready-01-v1-attempt-2.png`, `-v2-`, `-v3-`.
- Chosen: `straight-ready-01-attempt-2.png` = `straight-ready-01-v2-attempt-2.png`. Pixels cleaned by hand: **0**. The faults are too large for a 10-pixel clean-up.
- `compare-attempt-2.png` (start | result, 4x and 1x), `variants-attempt-2.png` (start | guide | v1 | v2 | v3, 4x and 1x, seed under each), `preview/straight-ready-attempt-2.gif` (still, 3x, `#6b7a4a`).

## Pixels changed outside the mask (review fix 8)

| Variant | Pixels | Where | Effect |
| --- | --- | --- | --- |
| v1 (1182) | 49 | x 25–50, y 42–47 | Visible: shoulders under the ears and the lower snout edge changed. |
| v2 (2182) | 17 | x 30–38, y 44–47 | Visible at 4x: the lower-left edge of the snout is darker and shorter. Not clear at 1x. |
| v3 (3182) | 9 | x 26–31, y 44–47 | Image-left shoulder under the ear. Not visible at 1x. |

These changes are not the main fault. The main fault is the rifle direction (see below), so `crop_to_mask: true` alone is not a sufficient fix.

## Measurement table (Checks)

Coordinates are canvas pixels at 1x. P = pass, F = fail. Skin = `#cb877c`, `#e78f8b`, `#dfa395`, `#b45855`, `#e06f6f`.

| Check | v1 (1182) | v2 (2182, chosen) | v3 (3182) |
| --- | --- | --- | --- |
| 1. Helmet top y 17 and boot sole y 67 same; face, snout, ears same | F: rows same; 49 px changed outside the mask, snout edge and shoulders | F: rows same; 17 px changed at the lower snout edge (x 30–38, y 44–47) | P: rows same; 9 px at the shoulder under the ear, looks the same |
| 2. Leftmost opaque px at y 48–53 ≥ x 26 | F (x 25 at y 48–51) | P (x 26) | F (x 25 at y 48–52) |
| 3. Right arm: upper arm, elbow, forearm; hand ≤ 6 skin px | F: no elbow; hand 12 skin px at x 32–35, y 50–53 | P (marginal): lighter elbow tone at y 53 and bend at y 54; forearm tone to the grip; hand 2 skin px at x 35–36, y 51 | F: no elbow bend; hand 3 skin px |
| 4. Stock end at x 28–31, y 48–50 | F: not clear | P: `#444132` at x 29–30, y 50, at the body edge | P: `#444132` at x 30–31, y 48 |
| 5. Muzzle at x 44–47, y 53–55, 4–6 px below the stock, dark opening | F: barrel to x 52, no muzzle opening | F: barrel to x 50–51 at y 53–55, no round opening | F: barrel almost horizontal to x 51–52, no opening |
| 6. One connected rifle, 16–20 px | F: metal x 27–52 (26 px) | F: metal x 29–50 (22 px) plus a long column | F: metal x 28–51 (24 px) |
| 7. No rifle px at y ≥ 58; no column on the legs | F: column x 39–44 to y 61 | F: column x 40–43 to y 59 | F: column x 40–44 to y 61 |
| 8. Rightmost opaque px at y 54–57 ≤ x 49 | F (x 53) | F (x 51) | F (x 52) |
| 9. Left hand under the barrel front, on a sleeve, ≤ 6 skin px | F: 8 skin px, under the barrel middle | F: 2 skin px at x 42–44, y 53, under the barrel middle, not the front | F: 2 skin px under the barrel middle, 1 stray skin px at (45, 57) |
| 10. Outline, no gradients, 0 off-palette, 0 new red, ≤ 85 % mask px = guide | P (0, 0, 80.6 %) | P (0, 0, 82.5 %) | P (0, 0, 80.4 %) |
| **Passed** | **1 / 10** | **4 / 10** | **3 / 10** |

Choice rule: most Checks passed → v2.

## Appearance checks (v2, 1x first, then 4x)

| # | Result | Note |
| --- | --- | --- |
| 1. Rifle at the ready, toward the viewer and a little down | F | At 1x the rifle is a dark bar across the chest with a column down between the legs. It points to image right and down, not toward the viewer. |
| 2. Right arm natural, close to the body | P (marginal) | The sleeve is at the body edge. No stick-out, no bulge. A small elbow bend shows at 4x. |
| 3. Hands small and on the rifle; waist not wider | P (marginal) | Both hands are 2 skin px, on the rifle. The waist is not wider. |
| 4. Same good rifle drawing | F | The metal is shaded, but the magazine and grip are a long vertical column again, not the short curved magazine. |
| 5. Same A-clean character, better than the start | F | Same character, but the rifle still reads as "pointing down". Not better than the start. |

## What PixelLab did well

- It followed the new image-left arm in v2: sleeve at the body edge, a small elbow bend, a 2 px hand.
- It made small hands in v2 and v3 (2–3 skin px each). The 1 x 2 guide hands worked better than the 2 x 2 hands of attempt 1 (8–11 px).
- It kept the helmet, ears, legs, boots, body size and the ground point.
- It used shaded metal with a dark outline, and it did not paste the guide (80.4–82.5 % identical; limit 85 %).
- No red stains, no strap, no muzzle flash, no background.

## What PixelLab could not do (its limits)

1. **Foreshortening.** In 6 of 6 images (attempts 1 and 2) `inpaint-v3` drew a side-view rifle with the barrel to image right. In attempt 2 the guide had no horizontal metal past x 43 and a diagonal barrel with a black muzzle. PixelLab ignored the diagonal and drew the barrel to x 50–52 again. The words "pointing toward the viewer", "short foreshortened barrel" and "dark round muzzle opening" had no visible effect.
2. **The vertical column.** In 6 of 6 images it drew a grip and magazine column between the legs (to y 58–61). In attempt 2 the guide had no column at all (walk-01 body pixels at x 38–43, y 52–57). So the column does not come from the guide. It comes from the model: an assault rifle in front view at this size is, for the model, "side-view rifle with a long magazine".
3. **Pixels outside the mask.** With `crop_to_mask: false` it changed 9–49 black-mask pixels at y 42–47 (shoulder and lower snout edge).
4. Conclusion: at 80 x 80, `inpaint-v3` with this mask and description cannot draw a foreshortened rifle toward the viewer. A change of the guide alone does not fix it.

## Notes for the next step (for Claude)

- Images used for the issue: 6 of 12; generations: 60.2 of 120.4. I stopped as the review fix 9 says.
- Possible approaches (decision for Claude): (a) a 45° barrel down and to image right, inside the body outline, which is near to what PixelLab draws now; (b) a smaller mask that keeps the start-file receiver and only redraws the barrel and the magazine area, so the model has less freedom; (c) `crop_to_mask: true` together with (a) or (b), to stop the changes at the snout.
