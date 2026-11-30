# Issue #81, run 2, attempt 1: straight-view ready pose (PixelLab REST v2 base inpaint)

Start frame: `docs/design/visual/approved/recruit/a-clean/straight-walk-01.png`.

## Tool and fields (sent unchanged from the spec "PixelLab plan")

- Tool: REST v2 `POST https://api.pixellab.ai/v2/inpaint`
- `inpainting_image`: `approved/recruit/a-clean/straight-walk-01.png`
- `mask_image`: `run2/mask.png` (white: x 22–55, y 48–79; black: opaque leg and boot pixels in x 31–48, y 60–79)
- `init_image`: `run2/guide-sketch.png`
- `init_image_strength`: 400
- `color_image`: `approved/palette-a-clean.png`
- `image_size`: `{"width": 80, "height": 80}`
- `view`: "low top-down", `direction`: "south"
- `outline`: "single color black outline", `shading`: "medium shading", `detail`: "medium detail"
- `no_background`: true
- `text_guidance_scale`: not set (default 3.0)
- `description`: "pixel art, top-down game sprite, 1 px dark outline, 2-3 tone shading, limited palette, zombie pig soldier in brown camo, front view, short compact assault rifle at low ready, stock at his right shoulder (image left), rifle tilted down 20 degrees across the chest, muzzle ends at his left hip inside the body, gunmetal grey, small magazine, right hand on grip, left hand under forend, bent left arm in camo sleeve, small hands, readable at small size"
- `negative_description`: "blurry, anti-aliasing, soft gradient, extra arms, extra hands, long thin arm, bulge, deformed hands, weapon pointing at the ground, weapon at the hip, floating weapon, text, background, rifle pointing at the viewer, vertical rifle, horizontal rifle, rifle hanging down, stock at chest centre, long barrel, muzzle device, rifle sticking out of the body, floating hand, missing arm, large hands, magazine touching the legs, lump on sleeve, stretched forearm, muzzle flash, sling, extra legs"

## Calls

| Variant | Seed | Init strength | Cost (API `usage`) | Raw file |
| --- | --- | --- | --- | --- |
| v1 | 1083 | 400 | 1.0 generation | `variant-1-attempt-1-raw.png` |
| v2 | 2083 | 400 | 1.0 generation | `variant-2-attempt-1-raw.png` |
| v3 | 3083 | 400 | 1.0 generation | `variant-3-attempt-1-raw.png` |

Balance before: 1874.7 generations. Balance after: 1871.7. Total: 3.0 generations. PixelLab images in this run: 3 of 12.

Chosen: v3 (`straight-ready-01.png`). Pixels cleaned by hand: 0. No variant passes; see `REPORT-attempt-1.md`.

## Files

- `mask.png`, `guide-sketch.png`: inputs, 80 x 80 px.
- `straight-ready-01-v1.png` … `-v3.png`: raw variants (same as `variant-<v>-attempt-1-raw.png`).
- `straight-ready-01.png`: chosen variant, no clean-up.
- `compare.png`: start | guide | v1 | v2 | v3 | result, 4x on top, 1x below, background `#6b7a4a`.
- `variants.png`: guide and the 3 variants at 4x.
- `preview/straight-ready.gif`: 1 still frame, 3x.
