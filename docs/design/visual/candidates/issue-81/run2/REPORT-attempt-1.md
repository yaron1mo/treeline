# Report: issue #81, run 2, attempt 1 (operator)

## Result

All 3 variants FAIL. PixelLab did not draw the rifle. It did not draw the left arm. It filled the masked area with vest camo. The guide sketch had no effect at `init_image_strength` 400.

## PixelLab calls

Balance before: 1874.7 generations. Balance after: 1871.7 generations.

| # | Tool | Seed | Mask | Init image | Cost |
| --- | --- | --- | --- | --- | --- |
| 1 | REST v2 `POST /inpaint` | 1083 | `mask.png` | `guide-sketch.png`, strength 400 | 1.0 generation |
| 2 | REST v2 `POST /inpaint` | 2083 | `mask.png` | `guide-sketch.png`, strength 400 | 1.0 generation |
| 3 | REST v2 `POST /inpaint` | 3083 | `mask.png` | `guide-sketch.png`, strength 400 | 1.0 generation |

All 3 calls use the same fields. Only the seed changes. I sent the field values of the spec unchanged. The API accepted all field names and values (I checked them against the live OpenAPI schema before the calls).

- `inpainting_image`: `docs/design/visual/approved/recruit/a-clean/straight-walk-01.png`
- `mask_image`: `mask.png`. White: rectangle x 22–55, y 48–79. Black: all other pixels, and the opaque leg and boot pixels in x 31–48, y 60–79.
- `init_image`: `guide-sketch.png` (start frame plus flat colour blocks of the spec: old rifle removed, rifle bar `#625f5f` with `#aaa48c` top edge and `#262017` outline, stock and magazine `#444132`, sleeves `#6b5343`, hands `#e78f8b`).
- `init_image_strength`: 400
- `color_image`: `docs/design/visual/approved/palette-a-clean.png`
- `image_size` 80 x 80, `view` "low top-down", `direction` "south", `outline` "single color black outline", `shading` "medium shading", `detail` "medium detail", `no_background` true, `text_guidance_scale` not set.
- `description`: "pixel art, top-down game sprite, 1 px dark outline, 2-3 tone shading, limited palette, zombie pig soldier in brown camo, front view, short compact assault rifle at low ready, stock at his right shoulder (image left), rifle tilted down 20 degrees across the chest, muzzle ends at his left hip inside the body, gunmetal grey, small magazine, right hand on grip, left hand under forend, bent left arm in camo sleeve, small hands, readable at small size"
- `negative_description`: "blurry, anti-aliasing, soft gradient, extra arms, extra hands, long thin arm, bulge, deformed hands, weapon pointing at the ground, weapon at the hip, floating weapon, text, background, rifle pointing at the viewer, vertical rifle, horizontal rifle, rifle hanging down, stock at chest centre, long barrel, muzzle device, rifle sticking out of the body, floating hand, missing arm, large hands, magazine touching the legs, lump on sleeve, stretched forearm, muzzle flash, sling, extra legs"

## Measurements

| Item | Start | v1 | v2 | v3 |
| --- | --- | --- | --- | --- |
| Bounding box (x, y) | 22–56, 17–67 | 22–56, 17–67 | 22–56, 17–67 | 22–56, 17–67 |
| Pixels changed | – | 290 | 288 | 272 |
| Pixels changed outside the mask | – | 0 | 0 | 0 |
| Colours outside the palette | 0 | 0 | 0 | 0 |
| Alpha values | 0/255 | 0/255 | 0/255 | 0/255 |
| Opaque pixels, y 48–67 (guide: 365) | 358 | 391 | 384 | 372 |
| Body width at y 56 (x) | 26–47 (with old rifle) | 28–52 | 28–52 | 31–52 |
| Rifle pixels (`#625f5f`, `#aaa48c`) | – | 19, scattered | 20, scattered | 21, scattered |
| Stock end | – | none | none | none |
| Muzzle end | – | none | none | none |
| Rifle angle | – | none | none | none |
| Rifle length | – | none | none | none |

The few grey pixels are spots in the camo. They do not make a rifle shape.

## Choice

I chose v3. No variant passes. v3 changes the fewest pixels and has the smallest silhouette growth, so it is nearest to the start character. Pixels cleaned by hand: 0. Clean-up of at most 10 pixels cannot make a rifle, so I did not do clean-up.

## What PixelLab did well

1. It kept every pixel outside the mask (0 changed pixels outside the mask). The face, helmet, ears, legs and boots are the same.
2. It used only palette colours (the `color_image` works). No soft alpha.
3. It removed the old hanging rifle on the image left.
4. It kept the camo style of the vest, so the new area matches the old frame.

## What PixelLab could not do (limits)

1. At `init_image_strength` 400 it ignored the flat guide blocks. The rifle, the stock, the magazine, the hands and the left sleeve of the sketch are not in the output.
2. It did not follow the description words "assault rifle", "right hand on grip", "left hand under forend". At 80 x 80 px with a 34 x 32 px mask, the vest texture around the mask is stronger than the text.
3. It filled the white mask area to the mask edges with body pixels. The body became wider at the hips (image right edge x 52 at y 56; start x 47). The mask lets PixelLab add body outside the old silhouette.
4. All 3 seeds give the same result type (camo blob). The seed does not change this failure.

## Spec checks (on `compare.png`, result = v3)

| Check | Pass/fail | Note |
| --- | --- | --- |
| 1. Helmet top y 17, boot soles y 67 | PASS | Same rows. |
| 2. Face, snout, ears, helmet the same | PASS | 0 pixels changed outside the mask. |
| 3. Stock end at image-left shoulder | FAIL | No stock. |
| 4. Rifle upper left to lower right, muzzle 7–12 px lower | FAIL | No rifle. |
| 5. Muzzle max 2 px outside the body, no muzzle device | FAIL | No muzzle. |
| 6. Rifle length 23–26 px, 4 parts visible | FAIL | No rifle. |
| 7. Right hand on grip, left hand under forend, hands 2 x 2 | FAIL | No hands visible. |
| 8. Left arm: upper arm, elbow, forearm, same sleeve width | FAIL | No arm shape. Camo only. |
| 9. No old rifle on image left; magazine does not touch legs | PASS (part) | Old rifle is gone. No magazine. |
| 10. 1 px dark outline, no gradients, only palette colours | PASS | 0 off-palette pixels, outline present. |

## Appearance checks (1x first, then 4x)

| Check | Pass/fail | Note |
| --- | --- | --- |
| 1. A rifle at 1x | FAIL | No rifle. |
| 2. "Ready" pose at 1x | FAIL | No pose. The arms are not visible. |
| 3. Both arms real arms at 4x | FAIL | No arms. The chest and hips are one camo blob. |
| 4. Natural rifle size | FAIL | No rifle. |
| 5. Same A-clean character, better than start | FAIL | Same head and legs, but the body is wider and the frame is worse than the start frame. |

## Keep

| Item | Pass/fail |
| --- | --- |
| 1–3. Face, helmet, ears | PASS |
| 4. Legs and boots below y 60, bottom row y 67 | PASS |
| 5. Body size | PASS |
| 6. Ground point | PASS |
| 7. Palette, 80 x 80, transparent | PASS |

## Recommendation for try 2

The spec rule says: "If PixelLab ignores the sketch, use strength 450." That is the case here. I recommend a higher strength than 450 too (for example 600–700), because at 400 the sketch had no visible effect. A second option: make the mask white only on the rifle, the arms and the hands (plus 1 px), not on the full rectangle, so PixelLab cannot widen the hips. Astra decides. I did not start try 2.
