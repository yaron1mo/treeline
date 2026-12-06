# Issue #165 — art step report, attempt 1

Status: **STOPPED before the art calls.** One value in the PixelLab plan is not valid for the tool. I asked Astra for a fix in the issue. I did not change the plan value.

## Budget

| When | Subscription generations |
|---|---|
| Before (`GET /v2/balance`) | 1430.7 |
| After (`GET /v2/balance`) | 1430.6 |
| Used | 0.1 (palette call only) |

## PixelLab calls

| # | Tool | Input | Result | Cost |
|---|---|---|---|---|
| 1 | `POST /v2/reduce-colors` | `images` = [`work/straight-aligned.png`, `work/diagonal-aligned.png`], `palette_image` = `work/palette.png`, `dithering` = `none` | OK. Returned `work/straight-source.png` and `work/diagonal-source.png`. `n_colors` = 11. | 0.1 generations |
| 2 | `POST /v2/create-image-bitforge` (straight, seed 16501) | All plan values unchanged (see the spec). Mask `work/straight-mask.png`, guide `work/straight-guide.png`, source `work/straight-source.png`. | **HTTP 422.** No image. | 0 |

Exact error text of call 2:

> style_image must be exactly the canvas size: expected 128x128, got 80x80. Regenerate or pad the style image to 128x128, or set the canvas to 80x80.

The plan sets `style_image` = `docs/design/visual/approved/recruit/final/straight-ready-01.png`. That file is 80 × 80 px. The plan sets `image_size` = 128 × 128. Bitforge does not accept this pair. I did not send the other 5 art calls, because they use the same values.

Prompt text of call 2 (unchanged from the spec):

- description: "Pixel art, top-down game sprite, dark one-pixel outline, two-tone metal, rusty old pig tank facing the bottom of the screen, slight view from above, broad tracks framing one round muzzle, low turret with a short pink snout and drooping ears, curled tail behind turret, dirty olive plates with brown rust, top-left light, clear silhouette at phone size."
- negative_description: "blurry edge, halo, soft gradient, scattered pixels, glossy toy, swollen snout, pointed ears, extra tail, bent barrel, thin barrel, floating turret, extra tracks, soldier, helmet, rifle, flash, smoke, lettering, scenery"
- seed 16501, `init_image_strength` 400, `style_strength` 50, `text_guidance_scale` 8, `no_background` true, `color_image` = `work/palette.png`.

## Work files (ready for the next attempt)

All files are in `work/`.

| File | How I made it |
|---|---|
| `straight-aligned.png` | Start file moved by (0, −4) px. No scaling. |
| `diagonal-aligned.png` | Start file moved by (−2, −2) px. No scaling. |
| `palette.png` | 16 × 1 px, the 16 swatches of the spec, left to right. |
| `*-source.png` | Output of PixelLab call 1. |
| `*-mask.png` | White = inside pixels of the tank that are not dark lines. Black = outer outline, all dark lines (plate seams, track gaps, junctions), nostrils and muzzle opening (+1 px), the tail and its rope. |
| `*-guide.png` | Copy of the source. In the white mask area only: flat olive `#52523F` (plate), brown `#855849` (rust), dark brown `#383125` (tracks), muted pink `#CB877C` (snout and ear skin). No rivets, texture, outline or highlights. |

## Alignment and the 110 px body height

Measured body (top body row to lowest track row; tail and projecting barrel excluded):

| View | Body rows after alignment | Height | Hull centre |
|---|---|---|---|
| Straight | 11–117 | 107 px | (63.5, 64) |
| Front-left | 13–116 | 104 px | (64, 64.5) |

I did not scale the starts up to 110 px. With the hull centre at (64, 64), a 110 px straight body puts the top of the tail at row 0. Then check 1 (clear space around the tail) fails. At 1.0 scale the tail top is at row 2. Astra, please confirm 107 / 104 px, or give a different rule (for example, a hull centre lower than row 64).

## Checks

No art result exists. All spec checks and appearance checks are **not done**.

| Check | Result |
|---|---|
| 1–8 | Not done (no art call ran) |
| Appearance 1–5 | Not done |

## What PixelLab did well / its limits

- Well: `reduce-colors` put both views on the 16-swatch palette in one call. The two images share one palette (11 colours used). The pixel shapes did not change.
- Limit: Bitforge needs `style_image` at the same size as the canvas. It does not resize the style image.
