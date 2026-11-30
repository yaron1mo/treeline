# Report: issue #81, run 3, attempt 1 (operator)

## Result

The chosen output (`straight-ready-01.png` = strength 750, seed 3085) FAILS. It has a stock, a body, a barrel and two hands, but no magazine. PixelLab did not draw the rifle. It kept 55 of the 66 guide rifle pixels unchanged and changed the other 11 to camo. The rifle is the flat guide, with parts removed.

The strength sweep shows one clear limit: PixelLab either erases the guide (550, 650) or copies it (750, 850). No strength in the sweep makes PixelLab redraw the rifle in the A-clean style.

## Inputs

- `mask.png`: a byte copy of `run2/mask.png` (checked with `cmp`). White: rectangle x 22–55, y 48–79. Black: all other pixels, and the opaque leg and boot pixels in x 31–48, y 60–79.
- `guide-sketch.png`: a copy of `run2/guide-sketch-attempt-2.png`. I removed its rifle and hands and drew the spec rifle (script, flat palette blocks):
  - stock `#444132`, x 26–29, y 48–50;
  - body x 30–41, 3 px high, top row `#aaa48c`, 2 lower rows `#625f5f`, down about 1 px for each 2.6 px;
  - magazine `#444132` at x 37–38, y 55–56 and x 38–39, y 57;
  - forend 2 px high `#625f5f` x 42–45, barrel 1 px x 46–48, muzzle at (48, 57);
  - closed 1 px `#262017` ring around all of it;
  - hands 2 x 2 `#e78f8b` with `#262017` outline at (32, 52) and (44, 57).
- Guide check before the calls: 0 colours outside the palette, 0 pixels changed outside the white mask area, rifle length 23.8 px, angle 22°. 6 ring pixels at y 47 are outside the mask, so I did not draw them.

## PixelLab calls

Balance before: 1868.7 generations. Balance after: 1862.7 generations.

| # | Tool | init_image_strength | Seed | Cost (API `usage`) | Raw output |
| --- | --- | --- | --- | --- | --- |
| 1 | REST v2 `POST /v2/inpaint` | 550 | 1085 | 1.0 generation | `sweep-s550.png` |
| 2 | REST v2 `POST /v2/inpaint` | 650 | 1085 | 1.0 generation | `sweep-s650.png` |
| 3 | REST v2 `POST /v2/inpaint` | 750 | 1085 | 1.0 generation | `sweep-s750.png` (= `variant-1-attempt-1-raw.png`) |
| 4 | REST v2 `POST /v2/inpaint` | 850 | 1085 | 1.0 generation | `sweep-s850.png` |
| 5 | REST v2 `POST /v2/inpaint` | 750 | 2085 | 1.0 generation | `best-s750-seed2085.png` (= `variant-2-attempt-1-raw.png`) |
| 6 | REST v2 `POST /v2/inpaint` | 750 | 3085 | 1.0 generation | `best-s750-seed3085.png` (= `variant-3-attempt-1-raw.png`) |

Total: 6.0 generations, 6 images (budget: 6). All 6 calls use the same fields. Only `init_image_strength` and `seed` change. I checked the field names against the live OpenAPI schema (`/v2/openapi.json`). The API accepted all values.

Fields sent (unchanged from the spec):

- `inpainting_image`: `docs/design/visual/approved/recruit/a-clean/straight-walk-01.png`
- `mask_image`: `run3/mask.png`
- `init_image`: `run3/guide-sketch.png`
- `color_image`: `docs/design/visual/approved/palette-a-clean.png`
- `image_size`: `{"width": 80, "height": 80}`, `view`: "low top-down", `direction`: "south", `outline`: "single color black outline", `shading`: "medium shading", `detail`: "medium detail", `no_background`: true, `text_guidance_scale`: not set.
- `description`: "pixel art, top-down game sprite, 1 px dark outline, 2-3 tone shading, limited palette, zombie pig soldier in brown camo, front view, short compact assault rifle at low ready, stock at his right shoulder (image left), rifle tilted down 20 degrees across the chest, muzzle ends at his left hip inside the body, gunmetal grey, small magazine, right hand on grip, left hand under forend, bent left arm in camo sleeve, small hands, readable at small size"
- `negative_description`: "blurry, anti-aliasing, soft gradient, extra arms, extra hands, long thin arm, bulge, deformed hands, weapon pointing at the ground, weapon at the hip, floating weapon, text, background, rifle pointing at the viewer, vertical rifle, horizontal rifle, rifle hanging down, stock at chest centre, long barrel, muzzle device, rifle sticking out of the body, floating hand, missing arm, large hands, magazine touching the legs, lump on sleeve, stretched forearm, muzzle flash, sling, extra legs, camo blob, wide hips, red stain, blood, wound, red spots, strap, belt"

## Measurements ("Choose the best strength")

Rifle colours: `#625f5f`, `#aaa48c`, `#444132`, inside the mask. "Guide rifle px kept" = guide rifle pixels that are identical in the output.

| Item | Guide | s550 | s650 | s750 (seed 1085) | s850 | s750 seed 2085 | s750 seed 3085 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Largest connected rifle shape, px | 63 | 5 | 15 | 48 | 62 | 37 | 55 |
| Guide rifle px kept (of 66) | 66 | 6 | 27 | 49 | 63 | 50 | 55 |
| Stock (`#444132`, x 26–29, y 48–50, of 12) | 12 | 5 | 0 | 0 | 12 | 11 | 12 |
| Magazine px (of 6) | 6 | 0 | 4 | 4 | 6 | 0 | 0 |
| Stock end | (26, 48) | none | none | none (camo) | (26, 48) | (26, 48) | (26, 48) |
| Muzzle end | (48, 57) | none | none | (48, 57) | (48, 57) | none (forend camo) | (48, 57) |
| Angle | 22° | – | – | 24° | 22° | – | 22° |
| Length | 23.8 px | – | – | 19.7 px | 23.8 px | 15.8 px | 23.8 px |
| Skin px below y 48 (hands) | 8 | 0 | 8 | 8 | 8 | 8 | 8 |
| Elbow (left arm) | x 51–52, y 52–53 | x 51–52, y 52–53 | same | same | same | same | same |
| Hip edge x at y 56 | 51 | 51 | 51 | 51 | 51 | 51 | 51 |
| Mask pixels identical to the guide | 100% | 84% | 91% | 93% | 96% | 94% | 95% |
| Pixels changed outside the mask | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Colours outside the palette | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Alpha values | 0/255 | 0/255 | 0/255 | 0/255 | 0/255 | 0/255 | 0/255 |

Hip edge x 51 at y 56 is the forearm outline of the guide (run 2 guide, kept as the spec asks). It is not a widening by PixelLab.

## Choice of strength

1. No sweep output passes all of Checks 3–9 (all have hip edge x 51, see Check 9).
2. s850 passes the most checks. But it is the guide pasted in: 63 of 66 guide rifle pixels are unchanged and only 41 pixels differ from the guide. Appearance check 5 fails. The spec rule says: take the next lower strength that shows a rifle (shape ≥ 40 px). That is 750 (48 px).
3. Calls 5–6 at strength 750, seeds 2085 and 3085.
4. Of the 3 outputs at 750, seed 3085 has the most parts: stock, body, barrel, both hands, length 23.8 px, angle 22°. It has no magazine. Seed 1085 has no stock. Seed 2085 has no forend and no barrel. I chose seed 3085.

Pixels cleaned by hand: 0. A magazine is not a stray pixel. To add it, I must draw new final pixels, and Forbidden 15 does not permit that.

## What PixelLab did well

1. It kept all the pixels outside the mask (0 changed). Face, helmet, ears, legs and boots are the same as the start frame.
2. It used only palette colours (`color_image` works). Alpha is only 0 or 255.
3. At strength 650 and higher it kept the hands, the right sleeve and the 2-segment left arm of the guide.
4. It did not widen the hips and did not add a sling or a red band.
5. The API accepted all fields. The cost was 1 generation for each call, as in run 2.

## What PixelLab could not do (limits)

1. It does not redraw the guide in the A-clean style. At each strength it only keeps guide pixels or replaces them with camo. The rifle in all outputs has the flat 2-tone guide colours, no new shading and no new detail.
2. There is no good middle strength. 550: the rifle is gone (5 px shape). 650: the rifle breaks into pieces (15 px). 750: most of the rifle stays, but random parts (stock, magazine or barrel) become camo, and this changes with the seed. 850: an almost exact copy of the guide.
3. Small parts are the first parts that it removes: the magazine (6 px) is gone in 3 of 4 outputs at 750 and below.
4. The text does not help. "small magazine" and "2-3 tone shading" in the description did not make PixelLab draw a magazine or shade the rifle.

## Spec checks (on `compare.png`, result = s750 seed 3085)

| Check | Pass/fail | Note |
| --- | --- | --- |
| 1. Helmet top y 17, boot soles y 67 | PASS | Bounding box y 17–67 in both. |
| 2. Face, snout, ears, helmet look the same | PASS | 0 pixels changed outside the mask. |
| 3. Stock end at the image-left shoulder | PASS | Stock x 26–29, y 48–50. |
| 4. Upper left to lower right, muzzle 7–12 px lower | PASS | Stock y 48–50, muzzle y 57 (7–9 px lower). |
| 5. Muzzle max 2 px outside the body, no muzzle device | PASS | Muzzle x 48 (1 px outside x 47). No device. |
| 6. One shape, 23–26 px, stock, body, magazine, barrel | FAIL | One shape, 55 px, 23.8 px long. No magazine (0 of 6 px). |
| 7. Right hand on grip, left hand under forend, 2 x 2 | PASS | Hands at (32–33, 52–53) and (44–45, 57–58). |
| 8. Upper arm, elbow, forearm; forearm not longer; same sleeve width | FAIL | Upper arm, elbow and forearm are there. The forearm (elbow to hand, about 8 px) is longer than the upper arm (shoulder to elbow, about 5 px). This comes from the run 2 guide arm. |
| 9. Hip edge at y 56 ≤ x 49; no old rifle; no magazine on legs; no red spots | FAIL | Hip edge x 51 (forearm outline of the guide). Old rifle gone. No magazine on the legs. 1 new red pixel at (43, 49) next to the 4 red vest pixels of the start frame. |
| 10. 1 px dark outline, no gradients, palette only; `sweep.png` shows 6 outputs | PASS | 0 off-palette pixels. `sweep.png` has all 6 with strength and seed. |

## Appearance checks (1x first, then 4x)

| Check | Pass/fail | Note |
| --- | --- | --- |
| 1. A rifle at 1x | FAIL | At 1x it reads as a grey diagonal bar (a stick). There is no magazine to show "rifle". |
| 2. "Ready" pose at 1x | PASS | Across the chest, forward and a little down. Not at the viewer, not at the ground. |
| 3. Real arms at 4x, waist not wider | PASS (part) | Both sleeves and a bent left arm, no bulge, no floating hand. The forearm is long (see Check 8). The silhouette is not wider than the start (bounding box x 22–56 in both). |
| 4. Natural rifle size | PASS | Right shoulder to left hip, inside the body. |
| 5. Drawn by PixelLab in A-clean style, better than start | FAIL | 55 of 66 rifle pixels are the guide pixels. The rifle looks like a flat pasted block, with no PixelLab shading. |

## Keep

| Item | Pass/fail |
| --- | --- |
| 1–3. Face, helmet, ears | PASS (identical pixels) |
| 4. Legs and boots below y 60, bottom row y 67 | PASS |
| 5. Body size | PASS |
| 6. Ground point | PASS |
| 7. Palette, 80 x 80, transparent | PASS |
| 8. Hip edge at y 56 not more than 2 px right of x 47 | PASS (x 51 is the forearm, see Check 9; the body edge is not wider) |

## Stop rules

- Stop rule 1 did not apply: s750 and s850 have a rifle shape of 40 px or more, so I made calls 5–6.
- No try 2 in this run (stop rule 3). Claude decides after the review.

## Recommendation (Claude decides)

The base inpaint with a guide cannot make a shaded rifle on this frame: it copies or erases. Possible next routes:
1. The smaller mask of the run 2 review (fixes 1 and 6): only rifle, sleeves and hands, plus 1 px.
2. An edit route that takes the guide as the input image and the start frame as the reference (for example `/v2/inpaint-v3` or the Pro edit), so that the model redraws all pixels. Check the field names in the live OpenAPI schema first.
3. Fix the guide arm: make the forearm not longer than the upper arm and keep the hip edge at y 56 at x 49 or less.
