# M1 · Field dress

![Two views](compare.png)

![Head hit](death.gif) ![Phone](death-phone.gif)

I kept the low brim, deep shadow and stumbling stance. The eyes are slits of light. Two broken tusks frame a brighter snout. [B](B/compare.png) has torn ears and more ingrained dirt. The small scars disappear first at phone size.

Warm light on dry canvas and yellow olive steel puts the pig in a late summer field. The ears and muzzle stay salmon against cool near-black shadows. Ivory is reserved for eyes, exposed bone and the brightest chips. Cold green makes the leak distinct from both skin and dust. No red fluid. The exact RGB ramps are in [studio.py](../studio.py).

[impact.py](../impact.py) stages the shot on a dry patch of ground. Each strip in `beats.png` reads left to right. There are 24 ticks at 12.5 fps. The first three hold the pose. The helmet turns in 3D with two smaller rebounds, the rifle hits first and skids, then the shoulder lands and the stain spreads. The phone GIF doubles each source pixel for a nominal 50 px body at 391 ppi. Screen zoom changes its physical size.

## Build and limits

Run `python layers.py` and `python impact.py M1` from the parent folder. Use Python 3.11, Pillow 9.5, NumPy 1.24 and SciPy 1.10. The art inputs are saved in `source/`. The two ready references and the four falling poses come from the approved recruit. The loose prop is from the approved final fall. No training.

The edit left a second brow under the front brim and dulled the diagonal eye. I replaced those clusters, the nostrils, chips and a few glints by hand. The first arc covered the wound at rest. The shell now falls farther up the field. The change to a painted fall still costs some detail at the belt and ear.

## Generation record

Agent `gpt-6.3-astra` (Codex). PixelLab MCP `edit_image` (Pro, text mode, transparent, 80 × 80). This is the exact public tool ID. PixelLab does not return the backend checkpoint. Four batches, 40 subscription generations, $0 extra. About 9 minutes including the shared shot and review tools.

- `detail` from `straight-ready-01.png`, `diagonal-ready-01.png`. Seed 41837. Job `718e5cee-0432-4d13-a9a0-c08a82c3027f`. 10 generations, $0 extra.

  > Polish this exact gritty pixel art pig infantry sprite. Same size, huge scuffed olive camo helmet pulled low, keep helmet outline, pose, view and proportions identical. Sharpen the floppy pink ears, milky white angry eyes in dark shadow, broad salmon snout with dark nostrils, tiny ivory chipped tusks. Worn khaki olive uniform and dusty pouches, dark boots, black and walnut rifle in both hands pointing forward down. Strong clustered shadows, warm light from top left. Crisp one pixel outline. No badges.

- `mud` from `straight-ready-01.png`, `diagonal-ready-01.png`. Seed 41839. Job `b422736f-5442-45ce-87e4-a27071cb23be`. 10 generations, $0 extra.

  > Make this same recruit a feral half-dead pig, battered and filthy, just crawled out of a trough. Glaring blank ivory eyes under low dented olive helmet, creased scar on salmon snout, one torn pink ear, short ugly tusks, dried mud on boots, filthy khaki jacket, tattered scraps of cloth, dark rifle. Keep identical pose and facing, proportions and size. Crisp brutal pixel art. No background.

- `bare` from `detail0.png`, `detail1.png`. Seed 41840. Job `8923f879-2a9e-4aec-89aa-a4c8e6d2b52f`. 10 generations, $0 extra.

  > Remove only the helmet and rifle from both versions of this pig. Show the complete rounded bare head with very short bristles, dark tan skin and small scabs. Keep his existing pink floppy ears, white eyes, snout and tusks, body and arms in precisely the same pose and location. Same pixel size. Nothing in empty hands.

- `fall` from `diagonal-fall-02.png`, `diagonal-fall-03.png`, `diagonal-fall-04.png`, `diagonal-fall-05.png`. Seed 41838. Job `4aa3a239-f3db-4816-b8a0-37e5b829c4c1`. 10 generations, $0 extra.

  > In every frame remove the helmet completely from this pig. Show a bare round dirty warm taupe pig head with scruffy black stubble, floppy pink ears, big salmon snout, small chipped ivory tusks and milky white eyes. Worn light khaki uniform. Remove the loose rifle. Preserve exact pose of the falling pig, camera and the crisp low resolution pixel art style. No shadows on ground.
