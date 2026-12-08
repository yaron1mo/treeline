# Stage 1 (#216): one recruit from a Blender 3D source

Council #215, Stage 1 only (Yaroslav approved 2026-12-08). Experiment; no sprite in the game changes.
Done by Claude (Codex hit its usage limit). Scripts: `tools/art/pipeline3d/`.

| File | What |
| --- | --- |
| `recruit-3d-front.png` | 80×80, front, 3D render → pixels |
| `recruit-3d-diagonal.png` | 80×80, diagonal (turned 45°, facing down-left) |
| `compare.png` | approved vs 3D: 1×, 4×, phone size (390 px wide battlefield frame, body about 1 cm) |
| `recruit-3d.blend` | the model: helmet, head, snout, nostrils, eyes, ears, torso, chest rig, arms, hands, legs, boots, rifle (4 parts) |

## Numbers

- Camera 60° above the ground, orthographic, feet at pixel (40, 68), cel light from the upper left.
- Body height: front **54 px** (approved 54), diagonal **57 px** (approved 52; the rifle and the front foot reach lower).
- Colours: only the 27 colours of the approved diagonal recruit (the script fails if any other colour appears). 1 px black outline.
- Render + post-process: about 1 s for both views. Same pixels every run.

## Time and attempts

- About 45 minutes in total: 10 min to get Blender running (the `bpy` wheel needs Python 3.13, the runner has 3.14; solved with `uv`), 20 min first script, 15 min three model fixes.
- Attempt 1: feet cut off at the canvas bottom (things in front of the feet project lower at 60°), the helmet covered the whole body, camo was pixel noise.
- Attempt 2: body 56–58 px (one fit step is not enough), diagonal still cut off, ears hidden under the helmet.
- Attempt 3: ears stuck out like wings. Attempt 4 = the files here.
- These were different problems, not the same failure twice, so I did not stop.

## What looks wrong vs the approved sprite

1. **Camera angle.** The approved recruit reads like ~35–45° above the ground: you see the face, chest and both legs. At 60° the helmet top fills half the sprite, the legs are short stubs and the face is smaller. This is the biggest difference, and it comes from the brief, not the model. **Question for the council: keep 60°, or try 45°?** (one number in `recruit_build.py`).
2. **Too smooth.** Three light bands on round shapes look soft and "toy-like". The approved sprite has hand-placed highlights, dark lines between parts (helmet rim, face, straps) and small details (pouches, laces, eyes). The 3D one has only the outer outline.
3. **Camo.** Procedural noise patches are bigger and rounder than the painted camo; the helmet has no light spot.
4. **Diagonal rifle** is long and flat on the screen; the approved one points down-left at an angle and is shorter.
5. **Ears and hands** are simple ellipsoids; hands are pink balls.

What is already better: the two views match each other exactly (same model, same pivot, same size), more directions cost nothing (turn the root), and poses/animation could come from moving parts.

## Ideas for Stage 2 (not done, needs approval)

- Try 45° next to 60°.
- Inner outlines from a depth/part-edge pass (dark line where the part id changes).
- Hand-made detail decals (eyes, straps) as small textures on the parts.
