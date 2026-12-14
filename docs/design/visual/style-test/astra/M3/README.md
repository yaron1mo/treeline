# M3 · Painted cubes

![Two views](compare.png)

![Head hit](death.gif) ![Phone](death-phone.gif)

![Model](model.png)

The round brim and ears survive a surprisingly coarse grid. I like the hard light and the blocky fall. The stare varies with the turn and the hands merge with the sleeves more than in the paintings. [B](B/compare.png) has lighter ears and dirty, cooler gear.

Warm light on dry canvas and yellow olive steel puts the pig in a late summer field. The ears and muzzle stay salmon against cool near-black shadows. Ivory is reserved for eyes, exposed bone and the brightest chips. Cold green makes the leak distinct from both skin and dust. No red fluid. The exact RGB ramps are in [studio.py](../studio.py). Here each cube carries one colour. Broad patches on the shell and a narrow slash of light replace the small brush marks.

[impact.py](../impact.py) stages the shot on a dry patch of ground. Each strip in `beats.png` reads left to right. There are 24 ticks at 12.5 fps. The first three hold the pose. The helmet turns in 3D with two smaller rebounds, the rifle hits first and skids, then the shoulder lands and the stain spreads. The phone GIF doubles each source pixel for a nominal 50 px body at 391 ppi. Screen zoom changes its physical size. The figure uses M2's joint track with the actual cubes. The detached shell is the shared hollow mesh.

## Build and limits

Run `python blocks.py` from the parent folder with M2 dependencies. Start with [the registered sculpt](../M2/recruit.glb). Rendered at 40° with 1.07 × 0.95 × 0.93 = 0.945 screen pixels per horizontal cube edge. The first version measured up to 57 px tall and lost both nostrils. I rescaled the camera output and painted selected voxels through the two views. Changes made to one eye are also visible from the other direction.

Agent `gpt-6.3-astra` (Codex). About 4 minutes after M2. No new generation, prompt, seed or charge. Source ancestry is [M2](../M2/README.md) from [M4's built-in OpenAI image_gen.imagegen sheets](../M4/README.md). No training or external model assets.
