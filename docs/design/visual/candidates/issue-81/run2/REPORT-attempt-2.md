# Report: issue #81, run 2, attempt 2 (operator)

## Result

All 3 variants FAIL. PixelLab did not draw the rifle, the hands or the left arm. It filled the masked area with vest camo again. The higher `init_image_strength` (450) and the corrected guide sketch did not change this. Review fix 7 applies: I stopped after this try. I did not make a try 3. Claude decides the next route.

## Changes from attempt 1 (review "Fixes for the next attempt")

| Fix | What I did |
| --- | --- |
| 1. One control: strength 400 → 450 | Done. All other fields are the same as attempt 1. |
| 2. Guide: left arm as upper arm + elbow + forearm | Done. Upper arm from (50, 47) to the elbow at (51–52, 52–53). Forearm from the elbow to the left hand at (44–45, 57–58). 4 px wide `#6b5343`, `#262017` outline. No square block. All sleeve pixels at x ≤ 53. |
| 3. Closed dark outline around the guide rifle | Done. A 1 px `#262017` ring around the union of stock, body, magazine and barrel. |
| 4. Hip guard | Done. In the guide, all pixels below y 54 and right of x 47 are transparent, except the barrel, the left hand and the forearm. |
| 5. `compare.png` with 2 panels | Done. Start and result only. Guide and variants are in `variants.png`. |
| 6. Measure each variant | Done (table below). |
| 7. Stop if there is no rifle in all 3 | Applied. I stopped. |

## PixelLab calls

Balance before: 1871.7 generations. Balance after: 1868.7 generations.

| # | Tool | Seed | Mask | Init image | Cost (API `usage`) | Raw output |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | REST v2 `POST /v2/inpaint` | 1084 | `mask.png` | `guide-sketch-attempt-2.png`, strength 450 | 1.0 generation | `variant-1-attempt-2-raw.png` |
| 2 | REST v2 `POST /v2/inpaint` | 2084 | `mask.png` | `guide-sketch-attempt-2.png`, strength 450 | 1.0 generation | `variant-2-attempt-2-raw.png` |
| 3 | REST v2 `POST /v2/inpaint` | 3084 | `mask.png` | `guide-sketch-attempt-2.png`, strength 450 | 1.0 generation | `variant-3-attempt-2-raw.png` |

Total: 3.0 generations. PixelLab images in run 2: 6 of 12.

All 3 calls use the same fields. Only the seed changes. I sent the field values of the spec unchanged. Before the calls, I checked all field names and values against the live OpenAPI schema (`/v2/openapi.json`). The API accepted all of them.

- `inpainting_image`: `docs/design/visual/approved/recruit/a-clean/straight-walk-01.png`
- `mask_image`: `mask.png` (not changed from attempt 1). White: rectangle x 22–55, y 48–79. Black: all other pixels, and the opaque leg and boot pixels in x 31–48, y 60–79.
- `init_image`: `guide-sketch-attempt-2.png` (the same file as `guide-sketch.png`). This is the start frame with flat colour blocks inside the white mask area only: old rifle removed (x 24–30, y 54–62), hip guard, left arm in 2 segments, right sleeve from the shoulder to the grip, rifle bar `#625f5f` from (27, 49) to (43, 55) and a 2 px barrel to x 48, `#aaa48c` top edge, stock 3 x 3 and magazine 2 x 3 in `#444132`, closed `#262017` outline, hands 2 x 2 `#e78f8b` at (32, 52) and (44, 57). 0 colours outside the palette. 0 pixels changed outside the mask.
- `init_image_strength`: 450
- `color_image`: `docs/design/visual/approved/palette-a-clean.png`
- `image_size`: `{"width": 80, "height": 80}`, `view`: "low top-down", `direction`: "south", `outline`: "single color black outline", `shading`: "medium shading", `detail`: "medium detail", `no_background`: true, `text_guidance_scale`: not set (default 3.0).
- `description`: "pixel art, top-down game sprite, 1 px dark outline, 2-3 tone shading, limited palette, zombie pig soldier in brown camo, front view, short compact assault rifle at low ready, stock at his right shoulder (image left), rifle tilted down 20 degrees across the chest, muzzle ends at his left hip inside the body, gunmetal grey, small magazine, right hand on grip, left hand under forend, bent left arm in camo sleeve, small hands, readable at small size"
- `negative_description`: "blurry, anti-aliasing, soft gradient, extra arms, extra hands, long thin arm, bulge, deformed hands, weapon pointing at the ground, weapon at the hip, floating weapon, text, background, rifle pointing at the viewer, vertical rifle, horizontal rifle, rifle hanging down, stock at chest centre, long barrel, muzzle device, rifle sticking out of the body, floating hand, missing arm, large hands, magazine touching the legs, lump on sleeve, stretched forearm, muzzle flash, sling, extra legs"

## Measurements

| Item | Start | Guide | v1 | v2 | v3 |
| --- | --- | --- | --- | --- | --- |
| Bounding box (x, y) | 22–56, 17–67 | 22–56, 17–67 | 22–56, 17–67 | 22–56, 17–67 | 22–56, 17–67 |
| Pixels changed from start | – | 194 | 255 | 281 | 255 |
| Pixels changed outside the mask | – | 0 | 0 | 0 | 0 |
| Colours outside the palette | 0 | 0 | 0 | 0 | 0 |
| Alpha values | 0/255 | 0/255 | 0/255 | 0/255 | 0/255 |
| Opaque pixels, y 48–67 | 358 | 362 | 359 | 375 | 361 |
| Hip edge x at y 56 (start body edge x 47) | 47 | 51 (forearm) | 51 | 54 | 51 |
| Rifle pixels (`#625f5f`, `#aaa48c`) | – | 71 | 18, scattered | 19, scattered | 21, scattered |
| Skin pixels (`#e78f8b`) below y 48 (hands) | – | 8 | 0 | 0 | 0 |
| Stock end | – | x 26–28, y 48–50 | none | none | none |
| Muzzle end | – | x 48, y 57 | none | none | none |
| Rifle angle | – | about 22° | none | none | none |
| Rifle length | – | about 23 px | none | none | none |
| Elbow (left arm) | – | x 51–52, y 52–53 | none visible | none visible | none visible |

v2 has a red-brown diagonal band (`#7b3f36`, `#64332b`) from about (33, 49) to (47, 55). It has no stock, no magazine, no barrel and no grey. It looks like a strap or a sling, not a rifle. The grey pixels in all 3 variants are spots in the camo.

## Choice

I chose v1 (`straight-ready-01.png`). No variant passes. v1 and v3 keep the hip edge nearest to the start (x 51). v1 has the opaque pixel count nearest to the start (359 against 358) and fewer pixels in the old-rifle area than v3 (3 against 5). v2 is not the choice: the band looks like a sling (Forbidden 12) and the hips grow to x 54 (Forbidden 9). Pixels cleaned by hand: 0. A clean-up of 10 pixels or fewer cannot make a rifle.

## What PixelLab did well

1. It kept all the pixels outside the mask. The face, helmet, ears, legs and boots are the same as the start frame.
2. It used only palette colours (`color_image` works). Alpha is only 0 or 255.
3. It removed the old hanging rifle on the image left.
4. The hip guard in the guide worked for v1 and v3: the hip edge is x 51 (attempt 1: x 52). The camo style matches the old frame.

## What PixelLab could not do (limits)

1. At strength 450 it also ignored the flat guide blocks. A strength change of 50 has no visible effect: the rifle, the stock, the magazine, the hands and the bent left arm are not in the output.
2. A clear guide shape with a closed dark outline did not help. The model replaces the guide pixels in the white area with camo texture from the unmasked vest and sleeves.
3. It does not follow the description words "assault rifle", "right hand on grip", "left hand under forend". At 80 x 80 px with a 34 x 32 px mask, the texture around the mask is stronger than the text.
4. The large white mask lets the model put body pixels outside the start silhouette (v2: hip edge x 54). The guide transparency is not a reliable guard.
5. All 6 seeds of run 2 give the same type of failure. The seed does not change it.

## Spec checks (on `compare.png`, result = v1)

| Check | Pass/fail | Note |
| --- | --- | --- |
| 1. Helmet top y 17, boot soles y 67 | PASS | Same rows. |
| 2. Face, snout, ears, helmet the same | PASS | 0 pixels changed outside the mask. |
| 3. Stock end at image-left shoulder | FAIL | No stock. |
| 4. Rifle upper left to lower right, muzzle 7–12 px lower | FAIL | No rifle. |
| 5. Muzzle max 2 px outside the body, no muzzle device | FAIL | No muzzle. |
| 6. Rifle length 23–26 px, 4 parts visible | FAIL | No rifle. |
| 7. Right hand on grip, left hand under forend, hands 2 x 2 | FAIL | No hands. |
| 8. Left arm: upper arm, elbow, forearm, same sleeve width | FAIL | No arm shape. Camo only. |
| 9. No old rifle on image left; magazine does not touch legs | PASS (part) | The old rifle is gone. There is no magazine. |
| 10. 1 px dark outline, no gradients, only palette colours | PASS | 0 off-palette pixels, outline present. |

## Appearance checks (1x first, then 4x)

| Check | Pass/fail | Note |
| --- | --- | --- |
| 1. A rifle at 1x | FAIL | No rifle. |
| 2. "Ready" pose at 1x | FAIL | No pose. No arms are visible. |
| 3. Both arms real arms at 4x | FAIL | No arms. The chest and hips are one camo blob with red spots. |
| 4. Natural rifle size | FAIL | No rifle. |
| 5. Same A-clean character, better than start | FAIL | Same head and legs, but no weapon and wider hips (x 51). Worse than the start frame. |

## Keep

| Item | Pass/fail |
| --- | --- |
| 1–3. Face, helmet, ears | PASS |
| 4. Legs and boots below y 60, bottom row y 67 | PASS |
| 5. Body size | PASS |
| 6. Ground point | PASS |
| 7. Palette, 80 x 80, transparent | PASS |

## Recommendation (Claude decides)

Base inpaint with a large mask and a flat guide does not work for this frame. Strength 400 and 450 give the same result. Options for the next run:

1. A small mask: white only on the rifle, the arms and the hands of the guide, plus 1 px. The model then has no large area to fill with camo, and it cannot widen the hips.
2. A much higher strength (600–700) with the same mask, as a separate try.
3. A different route: `edit_image` / `inpaint-v3` with the start frame as the reference and the guide as the input. Check these tools with `search_help` first.
