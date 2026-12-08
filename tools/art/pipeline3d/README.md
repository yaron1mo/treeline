# 3D → pixel pipeline (experiment, #215 / #216)

Stage 1 only: one recruit still. Not used by the game.

| Script | Does |
| --- | --- |
| `recruit_build.py` | Builds the low-poly pig recruit in Blender (separate objects), renders front and diagonal at 80×80, saves the `.blend` |
| `recruit_post.py` | Render passes → pixels: 3-band cel light from the upper left, approved recruit palette only (checked), 1 px dark outline |
| `recruit_compare.py` | `compare.png`: approved vs 3D at 1×, 4× and phone size |

## Run

Blender 5.3.1 as a Python module needs Python 3.13 (the `bpy` wheel has no 3.14 build):

```
uv venv -p 3.13 /tmp/bpyenv
uv pip install -p /tmp/bpyenv bpy==5.3.1 pillow numpy
/tmp/bpyenv/bin/python tools/art/pipeline3d/recruit_build.py
/tmp/bpyenv/bin/python tools/art/pipeline3d/recruit_compare.py
```

Output goes to `docs/design/visual/mockups/pipeline-experiment/stage1/`. The render takes about 1 second on the CI runner and gives the same pixels every run.

## How the render works

- Cycles, 1 sample, pixel filter 0.01 (the smallest Cycles allows) = no anti-aliasing; transparent background.
- Orthographic camera 60° above the ground, feet (the root object at the origin) fixed at pixel (40, 68). The camera scale is fitted so the front body is 53 px high incl. outline.
- Two flat passes saved as float EXR: (1) part id + object-space camo noise, (2) world normals. Python then picks the tone per pixel: part → 3 palette tones, N·L → shadow / mid / light band, camo noise → patch tones. So every pixel is a palette colour by construction; no colour quantizing is needed.
- The `.blend` holds the model with the id materials (flat emission colours), not a shaded look.
