# #179 side view (ready frame): attempt 1 report

Operator: Claude (pixel artist operator). Spec: "Art step spec (Astra)" in #179.

## Result

**FAIL. The rifle is missing in all 3 variants.** PixelLab turned the recruit to screen-right and kept the crown, palette, outline, scale and ground row. But in all 3 variants it changed the grey rifle bar of the guide into an outstretched arm with an open hand (a "zombie arm"). No variant shows a stock, magazine or barrel. Thus checks 3, 4 and 5 fail in all variants.

Selected variant: **v2 (seed 17902)**, copied without change to `side-ready-01.png`. It is the best of the 3, but it **does not pass**. Do not approve it. I did not make a second try. The spec permits a second try only after a rework decision.

## Files (all in `docs/design/visual/candidates/issue-179/`)

| File | Contents |
|---|---|
| `base-aligned.png` | Approved diagonal, moved down 6 px (crown on row 21). Same horizontal position. |
| `guide-attempt-1.png` | Guide sketch (flat colour blocks only). Rows 0–28 are copied from `base-aligned.png` (crown). Below: flat blocks for the helmet, near ear (brown), face, snout (pink, nostril), vest, belt, near sleeve, grey rifle bar (2 px, stock at x 36–38 row 50–53, muzzle at x 64 row 55), magazine block, 2 pink hand blocks, legs, 2 boots. Dark 1 px outline around it. |
| `mask-attempt-1.png` | 80 × 80 black/white PNG. White = union of the old and new silhouettes, dilated by 2 px. Rows 0–28 (crown) and rows 74–79 (ground point and below) are black. |
| `variant-1-attempt-1-raw.png`, `variant-2-attempt-1-raw.png`, `variant-3-attempt-1-raw.png` | Raw PixelLab outputs, not changed. |
| `side-ready-01.png` | Copy of v2 raw. No pixel edits. |
| `compare-side.png` | Sheet. Row 1–2: straight, diagonal, selected side at 4× and 1×. Row 3–4: start, guide, v1, v2, v3 at 4× and 1×. Background `#6b7a4a`, nearest neighbour. Margin ticks: yellow = row 20, cyan = row 73, red = ground point x 40. |

## PixelLab calls

3 calls, `POST https://api.pixellab.ai/v2/inpaint` (REST v2). I sent the plan values unchanged. I checked each field against the live OpenAPI schema (`InpaintRequest`) before the calls. All fields are valid. The plan line `prompt_enhancer: off` has no field on this route, so I did not send an enhancer field (no enhancer runs).

Request for each call:

| Field | Value |
|---|---|
| `image_size` | `{width: 80, height: 80}` |
| `description` | `Pixel art, top-down game sprite, dark 1 px outline, 2–3 tones, zombie pig recruit, olive camouflage helmet, pink snout, brown ear, plate carrier, right-facing side view from above, helmet crown visible, grey rifle stock at near right shoulder, right hand on grip, far left hand under handguard, barrel slightly down toward screen-right, clear silhouette at small size` |
| `negative_description` | `front view, diagonal facing, eye-level profile, new character, new gear, blurry edges, anti-aliasing, soft gradient, extra hands, long thin arm, shoulder bulge, detached wrist, floating rifle, rifle at hip, muzzle pointing at ground, muzzle flash, text, scenery` |
| `inpainting_image` | `base-aligned.png` (Base64Image) |
| `init_image` | `guide-attempt-1.png` (Base64Image) |
| `init_image_strength` | 400 |
| `mask_image` | `mask-attempt-1.png` (Base64Image) |
| `color_image` | `docs/design/visual/approved/palette-a-clean.png` (Base64Image) |
| `text_guidance_scale` | 3 |
| `no_background` | true |

| Variant | Seed | Charge (from `usage`) |
|---|---|---|
| v1 | 17901 | 1 generation |
| v2 | 17902 | 1 generation |
| v3 | 17903 | 1 generation |

Balance (`GET /v2/balance`): before **1430.6**, after **1427.6** generations. Actual cost: **3 generations** (limit for 1 try: 30; hard limit: 70).

## Pixel edits

None. v1 and v3 each have a separate 25 px piece of the old diagonal rifle at the lower left (x 18–27, rows 61–63). To remove it, I must edit more than 10 px, which the rules do not permit. v2 does not have this piece. This is one reason I selected v2.

## Measured values

| Value | Straight (approved) | v1 | v2 (selected) | v3 |
|---|---|---|---|---|
| Occupied box (x0, y0, x1, y1 exclusive) | 22, 20, 58, 74 | 18, 21, 63, 74 | 27, 21, 66, 74 | 20, 21, 66, 74 |
| Helmet top row | 20 | 21 | 21 | 21 |
| Lowest sole row | 73 | 73 | 73 | 73 |
| Opaque colours | — | 21 | 18 | 27 |
| Off-palette colours | — | 0 | 0 | 0 |
| Semi-transparent pixels | — | 0 | 0 | 0 |
| Pixels changed outside the mask | — | 0 | 0 | 0 |
| Separate stray pieces | — | 1 (25 px) | 0 | 1 (25 px) |

v2 sole on row 73 covers x 38–49. The ground point x 40 is under the far boot. The centre of the boots is approximately 3–4 px to the right of x 40.

## Checks (selected v2)

| # | Check | Result | Note |
|---|---|---|---|
| 1 | Snout, chest, toes, muzzle face screen-right; chest has a side outline | FAIL | Snout, chest and toes face right. There is no muzzle. |
| 2 | Helmet crown visible; light from the same side | PASS | Crown is outside the mask (rows 21–28 kept). Highlight upper left. |
| 3 | Near shoulder touches the stock; near hand touches the grip | FAIL | No stock and no grip. |
| 4 | Far hand supports the handguard; visible hand connects to its sleeve | FAIL | No handguard. The only hand is at the end of an outstretched arm. |
| 5 | Muzzle beyond the snout, below the stock, above the belt | FAIL | No rifle. |
| 6 | Helmet top and lowest sole within 1 px of the straight rows | PASS | Top 21 vs 20, sole 73 vs 73. |
| 7 | Ground-point ticks match; boots sit at that point | PASS (weak) | x 40 is under the far boot; the boots are 3–4 px right of centre. |
| 8 | One dark outer edge at 1×; ≤ 31 colours, 0 off-palette | PASS | 18 colours, 0 off-palette. |

## Appearance checks (at 1×, then 4×)

| # | Check | v1 | v2 | v3 |
|---|---|---|---|---|
| 1 | Faces right without a label; helmet top keeps the overhead view | PASS | PASS | PASS |
| 2 | Snout, ear, helmet, vest identify the same recruit | PARTIAL: best face (eye, snout, ear), but plain olive uniform, no tan vest | PARTIAL: camouflage vest is nearer to the approved recruit; the eye is a dark spot | PARTIAL: camouflage vest; white eye pixel; helmet too large |
| 3 | Natural soldier stance with this rifle; near elbow close to body | FAIL: no rifle, zombie arm | FAIL: same | FAIL: same |
| 4 | Arms and legs short and solid | PASS | PASS | PASS |
| 5 | Stock, magazine and barrel read as one rifle; hands in the ready pose | FAIL | FAIL | FAIL |

Other faults seen in all 3 variants:
- The helmet looks larger than in the approved views, because the side face is small under it. The camouflage patches on the helmet are mostly gone below the protected crown.
- The vest loses the tan colour of the approved recruit (v1 most).

## What PixelLab did well

- It turned the whole figure to screen-right with a clear pig profile (snout, ear at the back of the head) from a flat block guide.
- It kept the 45° top view: the helmet crown is visible.
- It obeyed the mask exactly (0 pixels changed outside it) and the forced palette (0 off-palette colours, no semi-transparent pixels).
- It kept the body scale, the top row and the sole row.
- It used the guide's shape and colour areas for the head, body and boots.

## What PixelLab could not do (limits)

- It did not keep the rifle. The grey bar plus the pink hand block at its end read to the model as an arm that reaches forward. The words "zombie pig" in the description probably push it to the zombie "arms forward" pose. Init strength 400 lets the model change the guide strongly in the mask.
- It removed the old rifle in the mask only in part: in v1 and v3 a piece of it stays as a separate fragment (the mask included it, but the model drew it again from the base).
- It does not copy the camouflage detail from the unmasked area to the new areas.

## Suggestions for Astra (for a rework decision; not done)

1. Make the rifle in the guide more clearly a rifle: darker grey (palette 7/12) with a visible stock shape, a magazine and a separate muzzle tip, and do not put a pink block at the barrel end. Put the far hand under the barrel, not at the end of it.
2. Try a higher `init_image_strength` (the guide then controls more) or a stronger guide on the rifle only.
3. Make the old rifle at the lower left disappear: for example, clear that area in the guide with a transparent block that the mask covers, so that no old fragment returns.
4. Think about whether to keep "zombie" in the description, or add "outstretched arms, reaching arm" to the negative description.
