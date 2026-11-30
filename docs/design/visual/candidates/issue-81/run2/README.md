# Issue #81, run 2: straight-view ready pose (PixelLab REST v2 base inpaint)

Start frame: `docs/design/visual/approved/recruit/a-clean/straight-walk-01.png`.

Status: attempt 1 and attempt 2 both FAIL (no rifle). The run stopped after attempt 2 (review fix 7). See `REPORT-attempt-1.md` and `REPORT-attempt-2.md`.

## Tool and fields (sent unchanged from the spec "PixelLab plan")

- Tool: REST v2 `POST https://api.pixellab.ai/v2/inpaint`
- `inpainting_image`: `approved/recruit/a-clean/straight-walk-01.png`
- `mask_image`: `run2/mask.png` (white: x 22–55, y 48–79; black: opaque leg and boot pixels in x 31–48, y 60–79)
- `init_image`: attempt 1 `guide-sketch-attempt-1.png`; attempt 2 `guide-sketch-attempt-2.png` (corrected to the spec, review fixes 2–4)
- `init_image_strength`: attempt 1 400; attempt 2 450
- `color_image`: `approved/palette-a-clean.png`
- `image_size` 80 x 80, `view` "low top-down", `direction` "south", `outline` "single color black outline", `shading` "medium shading", `detail` "medium detail", `no_background` true, `text_guidance_scale` not set (default 3.0)
- `description` and `negative_description`: word for word from the spec (see the reports).

## Calls

| Attempt | Variant | Seed | Init strength | Cost (API `usage`) | Raw file |
| --- | --- | --- | --- | --- | --- |
| 1 | v1 | 1083 | 400 | 1.0 generation | `variant-1-attempt-1-raw.png` |
| 1 | v2 | 2083 | 400 | 1.0 generation | `variant-2-attempt-1-raw.png` |
| 1 | v3 | 3083 | 400 | 1.0 generation | `variant-3-attempt-1-raw.png` |
| 2 | v1 | 1084 | 450 | 1.0 generation | `variant-1-attempt-2-raw.png` |
| 2 | v2 | 2084 | 450 | 1.0 generation | `variant-2-attempt-2-raw.png` |
| 2 | v3 | 3084 | 450 | 1.0 generation | `variant-3-attempt-2-raw.png` |

Balance: 1874.7 → 1871.7 (attempt 1) → 1868.7 (attempt 2). Total 6.0 generations. PixelLab images in run 2: 6 of 12.

Chosen (attempt 2): v1 (`straight-ready-01.png`). Pixels cleaned by hand: 0. No variant passes.

## Files

- `mask.png`: inpaint mask, 80 x 80 px.
- `guide-sketch.png`: the current guide (= `guide-sketch-attempt-2.png`). `guide-sketch-attempt-1.png`: the guide of attempt 1.
- `straight-ready-01-v1.png` … `-v3.png`: raw variants of attempt 2 (same as `variant-<v>-attempt-2-raw.png`).
- `straight-ready-01.png`: chosen variant of attempt 2, no clean-up.
- `compare.png`: start | result, 4x on top, 1x below, background `#6b7a4a`.
- `variants.png`: start | guide | v1 | v2 | v3 of attempt 2, 4x on top, 1x below.
- `preview/straight-ready.gif`: 1 still frame, 3x.
