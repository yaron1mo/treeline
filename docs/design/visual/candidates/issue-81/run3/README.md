# Issue #81, run 3: straight-view ready pose, strength sweep (PixelLab REST v2 base inpaint)

Start frame: `docs/design/visual/approved/recruit/a-clean/straight-walk-01.png`.

Status: attempt 1 FAIL (no magazine; the rifle is a copy of the flat guide). See `REPORT-attempt-1.md`.

## Tool and fields (sent unchanged from the spec "PixelLab plan")

- Tool: REST v2 `POST https://api.pixellab.ai/v2/inpaint`
- `inpainting_image`: `approved/recruit/a-clean/straight-walk-01.png`
- `mask_image`: `run3/mask.png` (byte copy of `run2/mask.png`)
- `init_image`: `run3/guide-sketch.png`
- `color_image`: `approved/palette-a-clean.png`
- `image_size` 80 x 80, `view` "low top-down", `direction` "south", `outline` "single color black outline", `shading` "medium shading", `detail` "medium detail", `no_background` true, `text_guidance_scale` not set
- `description` and `negative_description`: word for word from the spec (see the report).

## Calls

| Call | init_image_strength | Seed | Cost (API `usage`) | File |
| --- | --- | --- | --- | --- |
| 1 | 550 | 1085 | 1.0 generation | `sweep-s550.png` |
| 2 | 650 | 1085 | 1.0 generation | `sweep-s650.png` |
| 3 | 750 | 1085 | 1.0 generation | `sweep-s750.png` |
| 4 | 850 | 1085 | 1.0 generation | `sweep-s850.png` |
| 5 | 750 | 2085 | 1.0 generation | `best-s750-seed2085.png` |
| 6 | 750 | 3085 | 1.0 generation | `best-s750-seed3085.png` |

Balance: 1868.7 → 1862.7 generations. Total 6.0 generations, 6 images.

Best strength: 750 (850 is a pasted copy of the guide; spec rule). Chosen: seed 3085 (`straight-ready-01.png`). Pixels cleaned by hand: 0.

## Files

- `mask.png`, `guide-sketch.png`: inputs, 80 x 80 px.
- `sweep-s*.png`, `best-s750-seed*.png`: the 6 raw outputs.
- `variant-1/2/3-attempt-1-raw.png`: the 3 raw outputs at strength 750 (seeds 1085, 2085, 3085).
- `straight-ready-01.png`: chosen output, no clean-up.
- `sweep.png`: start, guide and the 6 outputs, 4x on top, 1x below, strength and seed under each.
- `variants.png`: start | guide | v1 | v2 | v3 (strength 750), 4x and 1x.
- `compare.png`: start | result, 4x on top, 1x below, background `#6b7a4a`.
- `preview/straight-ready.gif`: 1 still frame, 3x.
