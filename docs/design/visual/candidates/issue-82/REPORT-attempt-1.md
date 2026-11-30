# Issue #82, attempt 1: report (operator)

Result: **FAIL**. No variant passes the spec. The chosen frame is `straight-ready-01.png` (v3, seed 3082). It passes 5 of 10 Checks and 1 of 5 Appearance checks. Astra must decide the rework.

## Start files

- Start frame: `approved/recruit/pro-rifle/straight-rifle-wip.png`.
- Body pixels for the guide: `approved/recruit/a-clean/straight-walk-01.png`.
- Palette: `approved/palette-a-clean.png`.

## Inputs that I made (operator)

`mask.png` (80 x 80, black and white): white = rectangle x 22–56, y 48–79, minus all opaque start-file pixels at y 62–79 (legs and boots). All other pixels are black.

`guide-sketch.png` (80 x 80): a copy of the start frame. I changed only pixels in the white mask area, with flat palette blocks, as in the spec steps 1–9:

1. Pixels at x 22–25, y 48–53: transparent.
2. Right arm: `#262017` outline column at x 26 (y 48–50) and x 27 (y 51–53), sleeve `#6b5343` 3 px wide to the right of it, elbow outline at y 54–55, forearm `#6b5343` at x 30–32, y 53–54.
3. Old pink right hand (x 31–35, y 49–53): `#6b5343`. Hand `#cb877c` 2 x 2 at x 33–34, y 52–53.
4. Stock `#444132` 3 x 3 at x 29–31, y 48–50, outline `#262017` at x 28 and y 51.
5. Receiver x 32–43, y 48–53: start pixels, not changed.
6. x 44–56, y 50–58: pixels of `straight-walk-01.png`.
7. Barrel x 44–45: y 53 `#aaa48c`, y 54 `#625f5f`. Muzzle `#000000` 2 x 2 at x 46–47, y 54–55. Outline `#262017` around them.
8. x 38–42, y 56–61: pixels of `straight-walk-01.png`. Magazine stub `#444132` at x 38–40, y 54–55, outline at x 37, x 41 and y 56.
9. Left forearm `#6b5343` 3 px wide from (51, 52) to (45, 55), outline `#262017`. Hand `#cb877c` 2 x 2 at x 44–45, y 55–56.

Extra guide changes (not in the spec text, needed for step 10): 1 old pink pixel at (36, 51) to `#6b5343`; 2 walk-01 pixels at (50, 54) and (51, 54) to transparent (walk-01 has its left sleeve at x 51 on y 54, so step 6 alone gave rightmost x 51).

Step 10 check before the calls: 0 colours outside the palette; 0 pixels changed outside the white mask; rightmost opaque pixel at y 54–57 = x 49; leftmost opaque pixel at y 48–53 = x 26. Pass.

## PixelLab calls

I checked the field names in the live OpenAPI (`https://api.pixellab.ai/v2/openapi.json`) before the first call. All fields of the plan exist (`crop_to_mask` exists, so I sent it). I sent the field values unchanged. Only `seed` changed.

| # | Tool | Seed | Job id | Cost (API `usage`) |
| --- | --- | --- | --- | --- |
| 1 | REST v2 `POST /v2/inpaint-v3` | 1082 | bf2c5daa-02c4-4882-a237-05da70370875 | 10.0 generations |
| 2 | REST v2 `POST /v2/inpaint-v3` | 2082 | c9018950-927b-4fc9-8c9a-b1d5aa752568 | 10.0 generations |
| 3 | REST v2 `POST /v2/inpaint-v3` | 3082 | 458af6e7-f469-4105-a237-9208408f9c24 | 10.0 generations |
| 4 | REST v2 `POST /v2/reduce-colors` (3 outputs in 1 call) | – | – | 0.1 generations |

Fields of calls 1–3:

- `inpainting_image`: `guide-sketch.png` (base64, size 80 x 80)
- `mask_image`: `mask.png` (base64, size 80 x 80)
- `no_background`: `true`
- `crop_to_mask`: `false`
- `seed`: 1082 / 2082 / 3082
- `description` (exact text):

  > pixel art game sprite, 1 px dark outline, 2-3 tone shading, zombie pig soldier in brown camo, front view, slight top-down tilt, compact gunmetal grey assault rifle at low ready, pointing toward the viewer and slightly down, stock tucked into his right shoulder (image left), short foreshortened barrel, dark round muzzle opening in front of his belly, short curved magazine, right arm bent close to his side, small hands on grip and forend, rifle inside the body outline, readable at small size

- Not sent (the route has no such field): `init_image`, `init_image_strength`, style image, `negative_description`, prompt enhancer.

Fields of call 4: `images` = the 3 raw outputs, `palette_image` = `palette-a-clean.png`, `dithering` = `"none"`. The API returned 26 palette colours.

Balance (subscription generations): before **1832.6**, after **1802.5**. Used: **30.1** (limit for this run: 60.2). Images in this run: 3 of 6.

## Files

- Raw outputs: `straight-ready-01-v1-raw.png`, `-v2-raw.png`, `-v3-raw.png` (the same files also as `variant-<v>-attempt-1-raw.png`).
- After `reduce-colors`: `straight-ready-01-v1.png`, `-v2.png`, `-v3.png`.
- Chosen: `straight-ready-01.png` = `straight-ready-01-v3.png`. Pixels cleaned by hand: **0**. The faults are too large for a 10-pixel clean-up, and a larger edit is a hand drawing (forbidden).
- `compare.png` (start | result, 4x and 1x), `variants.png` (start | guide | v1 | v2 | v3, 4x and 1x, seed under each), `preview/straight-ready.gif` (still, 3x, `#6b7a4a`).

## Measurement table (Checks)

Coordinates are canvas pixels at 1x. P = pass, F = fail.

| Check | v1 (1082) | v2 (2082) | v3 (3082, chosen) |
| --- | --- | --- | --- |
| 1. Helmet top y 17 and boot sole y 67 same; face, snout, ears same | F: rows same, but PixelLab changed 24 px outside the mask at x 26–32, y 44–47 (stock drawn up into the shoulder under the ear) | F: rows same, 28 px changed outside the mask at x 25–32, y 42–47 | P: rows same, 7 px changed outside the mask at x 30–35, y 45–47 (small, looks the same) |
| 2. Leftmost opaque px at y 48–53 ≥ x 26 | F (x 25) | F (x 25) | P (x 26) |
| 3. Right arm: upper arm, elbow, forearm; hand ≤ 6 skin px | F: no elbow; red-brown hand block about 11 px at x 33–36, y 50–53 | F: pink hand 10 skin px at x 33–36, y 50–53 | F: no clear elbow; red-brown hand block about 10 px at x 32–36, y 50–53 |
| 4. Stock end at x 28–31, y 48–50 | F: no stock end there | F: no clear stock end | P: stock end at x 31–32, y 48 (±1) |
| 5. Muzzle at x 44–47, y 53–55, 4–6 px below stock, dark opening | F: barrel goes right to x 52 | F: barrel goes right to x 52–53 | F: barrel horizontal at y 49–51 to x 50; muzzle not lower than the stock |
| 6. One connected rifle, 16–20 px, stock, receiver, magazine, barrel | F: no stock | F: no stock | P: x 31–50 (19 px), all parts visible |
| 7. No rifle px at y ≥ 58; no grip/magazine column on the legs | F: grey column x 39–42 down to y 59 | F: column x 39–42 down to y 59 | F: column x 39–43 down to y 58 |
| 8. Rightmost opaque px at y 54–57 ≤ x 49 | F (x 53) | F (x 53) | F (x 50) |
| 9. Left hand under barrel front, on a sleeve, ≤ 6 skin px | F: red-brown block about 8 px at x 43–46, y 53–55 | F: 3 skin px at x 44–46, y 53–54, but not under the barrel front (barrel ends at x 52) | F: red-brown block x 42–46, y 52–53, not under the barrel front |
| 10. Outline, no gradients, 0 off-palette, 0 new red, ≤ 85 % mask px = guide | P (0 off-palette, 0 new red, 79.9 %) | P (0, 0, 82.4 %) | P (0, 0, 83.3 %) |
| **Passed** | **1 / 10** | **1 / 10** | **5 / 10** |

Choice rule: most Checks passed → v3.

## Appearance checks (v3, 1x first, then 4x)

| # | Result | Note |
| --- | --- | --- |
| 1. Rifle at the ready, toward the viewer and a little down | F | The rifle lies horizontal across the chest, barrel to image right (side view), and a magazine/grip column goes down between the legs. It does not point toward the viewer. |
| 2. Right arm natural, close to the body | P | The sleeve is at the body edge. No stick-out, no bulge. The elbow is not clear. |
| 3. Hands small and on the rifle; waist not wider | F | Both hands are red-brown blocks of about 10 px. They read as blobs at 4x. |
| 4. Same good rifle drawing | F | The metal is darker and muddier than in the start file. The light top edge is broken. |
| 5. Same A-clean character, better than the start | F | Same character, but the frame is not better than the start. |

## What PixelLab did well

- It kept the face, helmet, ears, legs and boots. The body size and the ground point did not move.
- It made a connected rifle with stock, receiver, magazine and barrel in v3, with a dark outline and palette colours after `reduce-colors`.
- It moved the image-left sleeve in to the body edge in v3.
- It did not paste the guide (79.9–83.3 % of the mask pixels are the same as the guide; limit 85 %).
- No red stains, no strap, no muzzle flash, no background.

## What PixelLab could not do (its limits)

1. **Foreshortening toward the viewer.** In all 3 variants PixelLab drew a side-view rifle: a horizontal barrel to image right (x 50–53). It did not follow the short 2 px barrel and the 2 x 2 muzzle in the guide. The words "pointing toward the viewer", "short foreshortened barrel" and "dark round muzzle opening" had no visible effect.
2. **The grip/magazine column.** In all 3 variants PixelLab drew a vertical grey column at x 39–42 down to y 58–59, on the legs. The guide had only a 2-row stub (y 54–55) with walk-01 legs below it. The start-file receiver pixels (x 32–43, y 48–53) and the start column pixels at x 41–42, y 54–55 stay in the guide; PixelLab probably continued the old column from them.
3. **Small hands.** PixelLab drew hands of 8–11 px (pink or red-brown blocks), not the 2 x 2 guide hands.
4. **Pixels outside the mask.** With `crop_to_mask: false`, PixelLab changed 7–28 black-mask pixels at y 42–47 (shoulder under the ear). `reduce-colors` did not cause this (the raw files show the same change).

## Notes for the rework (for Astra)

- Change one control only (spec rule). Possible: (a) the guide: also replace the start column at x 38–43, y 52–55 and the right end of the receiver, so no old vertical shape stays; or (b) send `crop_to_mask: true`, so PixelLab does not change pixels outside the mask (y 42–47 are already black in the mask).
- A short foreshortened barrel may be past what `inpaint-v3` draws at 80 x 80. A barrel 45° down-right inside the body outline may be easier for it.
- Budget left for this issue: 9 images (90.3 generations by the spec limit).
