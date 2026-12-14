# M2 · Carved from two views

![Two views](compare.png)

![Head hit](death.gif) ![Phone](death-phone.gif)

![Model](model.png)

I used the two drawings as silhouettes to cut a 3D model, part by part. The benefit is the fall. The whole body turns under one camera, and the loose shell hits the dirt on the other side. The price is a heavier silhouette. The hands hide more of the rifle, and the far boot almost disappears in the diagonal. [B](B/compare.png) uses the second paint set on the same mesh.

Warm light on dry canvas and yellow olive steel puts the pig in a late summer field. The ears and muzzle stay salmon against cool near-black shadows. Ivory is reserved for eyes, exposed bone and the brightest chips. Cold green makes the leak distinct from both skin and dust. No red fluid. The exact RGB ramps are in [studio.py](../studio.py). The model uses that paint with additional light from the upper left and an outside ink pass.

[impact.py](../impact.py) stages the shot on a dry patch of ground. Each strip in `beats.png` reads left to right. There are 24 ticks at 12.5 fps. The first three hold the pose. The helmet turns in 3D with two smaller rebounds, the rifle hits first and skids, then the shoulder lands and the stain spreads. The phone GIF doubles each source pixel for a nominal 50 px body at 391 ppi. Screen zoom changes its physical size. The body is a separate 3D performance in [collapse.py](../collapse.py). The hollow flying shell is shared with the other methods.

## Build and limits

Run `python carve.py`, `python bake.py`, `python collapse.py` in the parent folder. In addition to M1, use trimesh 5.2.5 and scikit-image 0.22.0. Set `OPENBLAS_NUM_THREADS=1` for small matrix products. About 10 minutes to develop including test renders.

Agent `gpt-6.3-astra` (Codex). $0 extra, no generator, prompt or seed for this step. Source art from M4, OpenAI built-in `image_gen.imagegen`, [three original prompts and output IDs](../M4/README.md). No Meshy or fal calls.

The far hand missed by about 14 pixels in the two original projections. The two drawings are illustrations. A literal intersection lost an arm. Registering individual parts, matching the grip and projecting the long item from its clearer angle fixed that. I also had to fill the underside of the jaw for the fall. The model still needs work on the hidden surfaces before a full turnaround. The GLB is a production source for offline baking and includes approximate vertex paint. Run the renderer for the final colours.
