# Issue #81 — straight-view A-clean frame, ready pose (attempt 2)

Route: MCP `inpaint_image` (PixelLab Pro inpaint, inpainting_v3). The review of attempt 1 (fix 1b) gave this route, because the run cannot send REST v2 `/inpaint`.

## Files

| File | What |
| --- | --- |
| `mask.png` | Mask from the spec: white x 22–57, y 48–79; black outside; black on the opaque leg and boot pixels in x 31–48, y 60–79. |
| `guide-sketch.png` | Start frame with the flat blocks of the spec (old rifle removed; rifle bar, top edge, magazine, 2 hands, left arm). This is the inpaint source image. |
| `variant-<v>-attempt-2-raw.png` | Raw PixelLab outputs (v1, v2, v3). |
| `straight-ready-01-v1.png` … `-v3.png` | The same raw outputs, with the spec file names. |
| `straight-ready-01.png` | Chosen: v1 after PixelLab `reduce_colors` to `palette-a-clean.png`. 0 pixels changed by hand. |
| `compare.png` | Start and result, 4x (top) and 1x (bottom). |
| `variants.png` | start, guide, v1, v2, v3 at 4x (top) and 1x (bottom). |
| `preview/straight-ready.gif` | 1 still frame, 3x, background `#6b7a4a`. |
| `REPORT-attempt-2.md` | The report. |

## Field values (all 3 calls; only the seed changes)

```
tool: mcp inpaint_image
image_url: guide-sketch.png (upload)
mask_image_url: mask.png (upload)
no_background: true
crop_to_mask: default (true)
description: "pixel art, top-down sprite, 1 px dark outline, 2-3 tone shading, zombie pig soldier, front view, compact assault rifle at low ready, stock at his right shoulder (image left), rifle diagonal across chest to lower right, curved magazine, gunmetal grey, light grey top edge, right hand on grip, left hand under forend, short bent left forearm, readable at small size, no long thin arm, no bulge on sleeve, rifle not pointing at viewer, not vertical"
seed: 1081 (v1), 2081 (v2), 3081 (v3)
```

Init image strength: not available in this tool (the guide sketch is the source image, so the mask area starts from it).

## Cost

| Call | Job | Cost |
| --- | --- | --- |
| inpaint_image seed 1081 | 4c3448cb | 10 generations |
| inpaint_image seed 2081 | a3ac1fdc | 10 generations |
| inpaint_image seed 3081 | 49c56ca3 | 10 generations |
| reduce_colors (v1 → palette-a-clean) | 5cd0dd09 | 0.1 generations |
| Total | | 30.1 generations (balance 1904.8 → 1874.7) |

Pixels cleaned by hand: 0.
