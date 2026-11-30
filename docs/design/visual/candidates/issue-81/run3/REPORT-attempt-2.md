# Report: issue #81, run 3, attempt 2 (operator)

## Result

The chosen output (`straight-ready-01.png` = v1, seed 1086) FAILS the spec. This is the first output of issue #81 where PixelLab draws a real, shaded rifle with a magazine. At 1x it reads as a rifle. But the stock is not at the shoulder, the muzzle is 5–6 px outside the body, the right hand is too large (15 px), and the left arm does not show a clear elbow.

The route change (review fix 2) worked for the rifle. PixelLab Pro inpaint redraws the edit area in the A-clean style. It does not keep the guide geometry exactly: it moves the stock in toward the chest centre and makes the rifle longer on the right.

## Fixes of the review, attempt 1 (what I did)

| Fix | Done | How |
| --- | --- | --- |
| 1. Fix the guide arm first | Yes | New left arm in `guide-sketch.png`: upper arm x 49–52, y 48–53 (shoulder to elbow), elbow x 51–52, y 52–53, forearm inward and down to the wrist at x 46–47, y 56. Upper arm 6.2 px, forearm 5.8 px (forearm is not longer). Sleeve 3 px fill + 2 px outline = 5 px. 4 camo tones of the palette (`#6b5343`, `#5b443a`, `#78654a`, `#8a6d4c`). At y 56 the last guide pixel is x 49. |
| 2. Change the route | Yes | REST v2 `POST /v2/inpaint-v3` (Pro inpaint). The guide is the inpainting image. The unmasked start pixels set the style. I checked the field names in the live OpenAPI schema (`/v2/openapi.json`) before the first call. I did not use base `/v2/inpaint`. |
| 3. Small mask (only if base inpaint) | Not applicable | I did not use base inpaint. The mask is `run3/mask.png`, unchanged (byte copy of `run2/mask.png`). |
| 4. Bigger magazine in the guide | Yes | Magazine `#444132`, 3 px wide (x 34–36), rows y 54–57 (4 high at x 34, 3 high at x 35–36 under the body), `#262017` outline, ends at y 57. 10 px. |
| 5. Guide-identical % as a gate | Yes | See the table. All 3 outputs are below 85%. |
| 6. Silhouette at y 56 | Yes | Last opaque x at y 56 for each output in the table. |
| 7. New red-brown pixels in the vest | Yes | 0 new `#7b3f36` / `#64332b` pixels in all 3 outputs. |
| 8. Keep `sweep.png`, `compare.png`, table | Yes | `sweep.png` (attempt 1) is unchanged. New `compare.png`, `variants.png` and the table below. |

Guide check before the calls: 0 colours outside the palette, 0 pixels changed outside the white mask area, rifle stock (26, 49) to muzzle (48, 58): length 23.8 px, angle 22°.

## PixelLab calls

Balance before: 1862.7 generations. Balance after: 1832.6 generations (1832.7 after the inpaint calls, then 0.1 for `reduce-colors`).

| # | Tool | Seed | Input (inpainting image / mask) | Cost (API `usage`) | Raw output |
| --- | --- | --- | --- | --- | --- |
| 1 | REST v2 `POST /v2/inpaint-v3` | 1086 | `guide-sketch.png` / `mask.png` | 10.0 generations | `variant-1-attempt-2-raw.png` |
| 2 | REST v2 `POST /v2/inpaint-v3` | 2086 | `guide-sketch.png` / `mask.png` | 10.0 generations | `variant-2-attempt-2-raw.png` |
| 3 | REST v2 `POST /v2/inpaint-v3` | 3086 | `guide-sketch.png` / `mask.png` | 10.0 generations | `variant-3-attempt-2-raw.png` |
| 4 | REST v2 `POST /v2/reduce-colors` | – | the 3 raw outputs together, `palette_image` = `approved/palette-a-clean.png`, `dithering` "none" | 0.1 generations | `variant-1/2/3-attempt-2-palette.png` |

Total: 30.1 generations, 3 images (budget: 6 images). The API accepted all fields.

Fields sent to `/v2/inpaint-v3` (same in all 3 calls; only `seed` changes):

- `description` (word for word from the spec): "pixel art, top-down game sprite, 1 px dark outline, 2-3 tone shading, limited palette, zombie pig soldier in brown camo, front view, short compact assault rifle at low ready, stock at his right shoulder (image left), rifle tilted down 20 degrees across the chest, muzzle ends at his left hip inside the body, gunmetal grey, small magazine, right hand on grip, left hand under forend, bent left arm in camo sleeve, small hands, readable at small size"
- `inpainting_image`: `run3/guide-sketch.png` (80 x 80). It is the start frame with the guide drawn in the white mask area.
- `mask_image`: `run3/mask.png` (80 x 80). White: x 22–55, y 48–79. Black: all other pixels and the leg and boot pixels in x 31–48, y 60–79.
- `seed`: 1086, 2086, 3086 (new seeds; the spec gives no try-2 seeds, so I used the pattern of the earlier runs).
- `no_background`: true.
- Not set: `crop_to_mask` (default true), `context_image` and `bounding_box` (deprecated).

Spec fields that `/v2/inpaint-v3` does not have, so I did not send them: `negative_description`, `init_image`, `init_image_strength`, `color_image`, `image_size`, `view`, `direction`, `outline`, `shading`, `detail`. Review fix 2 tells me to change the route. These fields are not invalid values; the new route has no field for them. The palette control (`color_image`) is replaced by call 4 (`reduce-colors` with the A-clean palette image). This is a PixelLab operation, not a hand edit. It changed only the off-palette pixels (136 / 165 / 123 px) and 0 pixels outside the mask.

## Measurements (after `reduce-colors`)

Rifle colours: grey tones of the palette in the white mask area. "Guide-identical" = mask pixels identical to the guide.

| Item | Guide | v1 (seed 1086) | v2 (seed 2086) | v3 (seed 3086) |
| --- | --- | --- | --- | --- |
| Largest connected grey shape, px | – | 65 | 71 | 49 |
| Stock end (top left of rifle) | (26, 49) | (33, 48) | (34, 48) | (34, 48) |
| Muzzle end | (48, 58) | (52–53, 59) | (55, 54) | (52–55, 53–56) |
| Angle | 22° | about 28° | about 17° | about 24° |
| Length | 23.8 px | about 22 px | about 22 px | about 20 px |
| Muzzle outside the body edge (x 47) | 1 px | 5–6 px | 8 px | 5–8 px |
| Magazine | x 34–36, y 54–57 | x 37–38, y 54–58 | x 39–41, y 54–59 | x 39–41, y 54–58 |
| Right hand (skin px, box) | 4, x 32–33, y 52–53 | 15, x 30–34, y 50–54 | 15, x 31–36, y 49–53 | 14, x 31–36, y 50–53 |
| Left hand (skin px, box) | 4, x 44–45, y 57–58 | 5, x 44–46, y 56–58 | 5, x 47–50, y 55–57 | 4, x 47–49, y 56–57 |
| Elbow (left arm) | x 51–52, y 52–53 | x 51–52, y 52–53 (kept from the guide) | not clear | not clear |
| Last opaque x at y 56 | 49 | 52 | 55 | 55 |
| Leftmost opaque x, y 48–56 (right sleeve) | 25 | 23 | 24 | 23 |
| Mask pixels identical to the guide | 100% | 78.6% | 73.9% | 73.4% |
| New red-brown pixels in the vest | 0 | 0 | 0 | 0 |
| Pixels changed outside the mask | 0 | 0 | 0 | 0 |
| Off-palette px (raw / after reduce) | 0 | 136 / 0 | 165 / 0 | 123 / 0 |
| Alpha values | 0/255 | 0/255 | 0/255 | 0/255 |

Note: "mask pixels identical to the guide" counts all 1,000+ pixels of the white rectangle. Most of them are vest and transparent pixels that the guide also has. Thus 73–79% does not mean a pasted guide. The rifle pixels themselves are new (PixelLab grey tones, shading and outline, see `variants.png`).

## Choice

I chose v1 (seed 1086) by the Appearance checks at 1x:
1. v1 has the best "ready" angle (about 28°) and the shortest overshoot on the right.
2. v2 is almost flat (17°) and its magazine goes down to y 59 (into the thigh rows).
3. v3 has a broken barrel and its left arm is stretched to the right.

Pixels cleaned by hand: 0. The faults (stock position, muzzle overshoot, big right hand) need new final pixels. More than 10 px and Forbidden 15 do not permit this.

## What PixelLab did well

1. Pro inpaint drew a real rifle for the first time in this issue: receiver, magazine, barrel, grey shading and a dark outline in the A-clean style. At 1x it reads as a rifle, not as a stick, a bar or camo mush.
2. It kept all pixels outside the mask (0 changed). Face, helmet, ears, legs and boots are the same as the start frame.
3. It used the guide as a pose hint: rifle from upper left to lower right, right hand on the grip, left hand under the forend.
4. It did not add red spots, a sling or a belt.
5. `reduce-colors` with the palette image snapped all colours to the A-clean palette in one 0.1-generation call, and touched only the off-palette pixels.

## What PixelLab could not do (limits)

1. It does not keep the guide geometry. In all 3 outputs the stock moved in from x 26 to x 33–34 (chest centre side), and the muzzle goes 5–8 px out of the body on the image right. The description "muzzle ends at his left hip inside the body" did not stop this.
2. It draws the hands too large: the right hand is 14–15 px in all 3 outputs (spec: about 2 x 2). The words "small hands" did not help.
3. It does not draw a clear bent left arm. v1 keeps the guide upper arm; v2 and v3 make the arm a long shape to the right.
4. The magazine is long and vertical (4–6 px down). In v2 it reaches the thigh rows.
5. `/v2/inpaint-v3` has no `color_image`, no `negative_description` and no init strength. The palette needs a second call, and the negative words of the spec cannot be sent.
6. The cost is 10 generations per image (base inpaint: 1 generation).

## Spec checks (on `compare.png`, result = v1)

| Check | Pass/fail | Note |
| --- | --- | --- |
| 1. Helmet top y 17, boot soles y 67 | PASS | Bounding box y 17–67 in both panels. |
| 2. Face, snout, ears, helmet look the same | PASS | 0 pixels changed outside the mask. |
| 3. Stock end at the image-left shoulder | FAIL | Stock end at x 33, y 48: next to the snout, not at the shoulder (x 26–28). |
| 4. Upper left to lower right, muzzle 7–12 px lower | PASS | Stock y 48, muzzle y 59 (11 px lower). |
| 5. Muzzle max 2 px outside the body, no muzzle device | FAIL | Muzzle at x 52–53, 5–6 px outside x 47. No device. |
| 6. One shape, 23–26 px, stock, body, magazine, barrel | FAIL (near) | One shape with body, magazine and barrel. Length about 22 px. The stock is short and hidden by the right hand. |
| 7. Right hand on grip, left hand under forend, about 2 x 2 | FAIL | Positions are correct. Right hand is 15 px (about 4 x 4). Left hand 5 px. |
| 8. Upper arm, elbow, forearm; forearm not longer; same sleeve width | FAIL | Left upper arm and elbow are there (from the guide). The forearm is mostly covered by the rifle. The right sleeve is wider and goes out to x 23. |
| 9. Hip edge at y 56 ≤ x 49; no old rifle; no magazine on legs; no red spots | FAIL | Last opaque x at y 56 is 52 (barrel). Old rifle gone. Magazine ends at y 58 (top thigh row). 0 new red pixels. |
| 10. 1 px dark outline, no gradients, palette only | PASS | Outline on the rifle. 0 off-palette pixels after `reduce-colors`. `sweep.png` (attempt 1) is unchanged; this attempt has no sweep (new route, 3 seeds). |

## Appearance checks (1x first, then 4x)

| Check | Pass/fail | Note |
| --- | --- | --- |
| 1. A rifle at 1x | PASS | A dark grey rifle with a magazine. |
| 2. "Ready" pose at 1x | PASS (weak) | Across the chest, down about 28°. The muzzle sticks out on the right. |
| 3. Real arms at 4x, waist not wider | FAIL | Large pink right hand; the right sleeve goes out to the left; the left forearm is not clear. The silhouette at y 56 is 5 px wider (barrel). |
| 4. Natural rifle size | FAIL | It goes from the chest centre to past the left hip, not from the right shoulder to the left hip inside the body. |
| 5. Drawn by PixelLab in A-clean style, better than start | PASS (part) | The rifle is drawn by PixelLab (shading, outline, 78.6% < 85% gate). The hands and the overshoot make the frame not yet better than the start frame. |

## Keep

| Item | Pass/fail |
| --- | --- |
| 1–3. Face, helmet, ears | PASS (identical pixels) |
| 4. Legs and boots below y 60, bottom row y 67 | PASS |
| 5. Body size | PASS |
| 6. Ground point | PASS |
| 7. Palette, 80 x 80, transparent | PASS (after `reduce-colors`) |
| 8. Hip edge at y 56 not more than 2 px right of x 47 | FAIL (x 52) |

## Forbidden

| Item | Pass/fail |
| --- | --- |
| 1. No new character from text, no wrong tool | PASS (REST `/v2/inpaint-v3` on the start frame, as review fix 2 asks; not MCP `inpaint_image`) |
| 2. Tool, mask, description unchanged | Mask and description: PASS. Tool: changed, as review fix 2 asks. |
| 3. No strength 400/450 | PASS (no strength field) |
| 4. Not at the viewer | PASS |
| 5. Not vertical, flat, hanging, at the hip, at the ground | PASS |
| 6. Stock not at the chest centre | FAIL (near): stock at x 33, between the shoulder and the centre. |
| 7. Muzzle max 2 px out, no device | FAIL (5–6 px out) |
| 8. Length 20–26 px | PASS (about 22 px) |
| 9. No long/thin forearm, no missing arm, no floating hand | PASS (part): no floating hand; the forearm is not clear. |
| 10. No bulge on sleeve, elbow or hip | PASS (part): the right sleeve is wide. |
| 11. Hands about 2 x 2 | FAIL (right hand 15 px) |
| 12. No magazine into the legs | FAIL (near): magazine ends at y 58. |
| 13. No red spots, strap, sling, belt | PASS |
| 14. No flash, text, background | PASS |
| 15. No hand-drawn final pixels; no pasted guide | PASS (0 hand pixels; the rifle is new PixelLab pixels) |

## Recommendation (Claude decides)

1. Keep the route `/v2/inpaint-v3`. It is the first route that draws a rifle.
2. To stop the overshoot and the stock move: use a smaller mask (only the rifle line, the sleeves and the hands plus 1 px, as in the run 2 review fix 1), so that PixelLab cannot draw outside the body edge and cannot move the stock.
3. Big hands: a later Pro edit (`/v2/edit-images-v2`) or a second small inpaint only on the hands.
