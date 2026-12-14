# Structure: how this recruit is built and how it scales (M1, Claude Opus 5.5)

## What the unit is made of

No skeleton (rig). The unit is a **base body plus layers, with fixed pixel positions** on the 80×80 canvas. Each layer has the same canvas and origin (feet at row 74), so the layers stack without offsets.

| Layer (per view) | File | How it was made |
| --- | --- | --- |
| Full sprite | `look/<view>-ready.png` | PixelLab detail edit of the approved anchor |
| Body, no helmet | `look/<view>-body-nohelmet.png` | PixelLab inpaint under a helmet mask (bare pig head) |
| Body, no helmet, no rifle | `look/<view>-body-nohelmet-norifle.png` | PixelLab inpaint under a rifle mask (empty hands) |
| Helmet | `look/<view>-helmet.png` | Script: the pixels of the full sprite inside the helmet mask |
| Rifle | `look/<view>-rifle.png` | Script: the pixels of the full sprite inside the rifle mask |
| Loose helmet, 2 sides | `look/helmet-loose-upright.png`, `look/helmet-loose-inside.png` | PixelLab edit: the cut helmet completed into a whole object, and its inside |

**Layer test (objective):** body-no-helmet-no-rifle + rifle + helmet = the full sprite, **0 different pixels in both views** (`scripts/layers_helmet.py`, `scripts/layers_rifle.py` print the count). This is true by construction: a layer holds the original pixels in its mask, and PixelLab only fills what is under it.

Attach points are the mask positions: head (helmet mask), hands (rifle mask). A new gear item uses the same mask.

## A new view

1. Start from an approved view of the unit (the anchor, not text).
2. PixelLab detail edit (1 call, 5 generations), then snap to the shared palette (`scripts/palette.py`).
3. Hand-read the helmet brim and rifle line from a grid zoom (`scripts/gridzoom.py`, about 5 minutes), write them in `scripts/masks.py` / `scripts/mask_rifle.py`.
4. 2 inpaints (helmet, rifle; 10 generations). Run the layer test.

Cost per view: about 15 generations and 20 minutes. A mirrored view (front-right) is free (flip).

## A new unit (for example the regular or special forces)

The body does not change; only the gear changes. Best path:
1. PixelLab edit of the recruit's **base body** (`body-nohelmet-norifle`) with the unit's gear (helmet type, vest) → new full sprite in the same pose and size.
2. The same masks give the same layer cut (the head and hands are in the same place). Run the layer test.
3. A helmet that is very different (night-vision goggles) needs its own loose-helmet pair (2 edits, 10 generations).

Cost per unit, 2 views: about 30–45 generations, 1 hour with review.

## A new animation (example: this death)

The death is **not drawn frame by frame and not rigged**. It is 3 parts:
1. **Body motion** from PixelLab's motion model (`animate_image_pixminimax`, 1 generation for 16 frames) starting from the right body layer (here the body with no helmet and no rifle and a broken head).
2. **One batched edit** to keep a detail on all frames (here the broken head; 9 frames in 1 call, 10 generations).
3. **Loose parts by physics** (`scripts/death.py`): the helmet, rifle and chunks are the layers above. The script only moves, turns and draws them in depth order (gravity, bounce, friction, tumble). It draws no body part. A new death (FPV blast, fire) uses the same script with new start values: more chunks, other directions, burn colours.

Why this scales: the expensive part (art) comes from tools that start from our approved pixels; the physics script is reused for every unit and death without new art.

## 30 units

| Step | Per unit | 30 units |
| --- | --- | --- |
| Look, 2 views (edit + snap) | 10 gen | 300 |
| Layers, 2 views (helmet, rifle) | 20 gen | 600 |
| Loose helmet pair (only if the helmet is new) | 10 gen | ≤ 300 |
| Head-hit death (motion + batched edit + inpaint) | 16 gen | 480 |
| Total | ≈ 50–56 gen | ≈ 1 500–1 700 gen, ≈ 1 PixelLab cycle; $0 extra |

Walk cycles: ship flat frames per unit (PixelLab motion model, as for the approved walk). Keep the layers for deaths and gear swaps.

## Known limits

1. **The PixelLab content filter refuses every image of a loose rifle** (3 tries). The loose rifle in the death is the cut rifle layer; the script fills its ~20 hand pixels with the nearest rifle colour. For production, draw one loose rifle per weapon type by hand (Aseprite, ~15 min) or ask PixelLab support.
2. The motion model can add a red hit flash and red specks (seed 7101 did). `scripts/clean_fall.py` removes them. It can also grow the head back (seed 7102); the batched edit fixes this.
3. Masks are hand-read per view (5 minutes each). An automatic part mask needs a 3D guide (method M5).
4. The straight-view rifle points at the viewer, so its layer is a thin, short shape. It is complete, but a loose rifle for the straight view needs the same hand fix as item 1.
