# M5 · The painted fall

![Two views](compare.png)

![Head hit](death.gif) ![Phone](death-phone.gif)

![Guide mesh](model.png)

The body follows a 3D guide. The repaint restores the bright snout, eye slits and sleeve folds lost in the render. I like how the knees give way before the shoulder hits. [B](B/compare.png) has split ears, a muzzle scar and a dirty chin.

Warm light on dry canvas and yellow olive steel puts the pig in a late summer field. The ears and muzzle stay salmon against cool near-black shadows. Ivory is reserved for eyes, exposed bone and the brightest chips. Cold green makes the leak distinct from both skin and dust. No red fluid. The exact RGB ramps are in [studio.py](../studio.py). Here I pushed the highlights on the ears and the battered right edge of the helmet.

[impact.py](../impact.py) stages the shot on a dry patch of ground. Each strip in `beats.png` reads left to right. There are 24 ticks at 12.5 fps. The first three hold the pose. The helmet turns in 3D with two smaller rebounds, the rifle hits first and skids, then the shoulder lands and the stain spreads. The phone GIF doubles each source pixel for a nominal 50 px body at 391 ppi. Screen zoom changes its physical size. The nine repainted body guides use the M2 hip and shoulder motion. The helmet goes up-field and to the left, away from the heavy side of the fall.

## Build and limits

Run `python guide.py` with M2 dependencies to rebuild the 3D source and guides. Run `python repaint.py` to rebuild from the saved edits. The repaint lost the far fingers and softened the eyes. I restored those by hand. The bare hand behind the prop is an approximation. The far boot is still too close to the pouch in the diagonal.

Agent `gpt-6.3-astra` (Codex). PixelLab MCP `edit_image` (Pro, 80 × 80, transparent). Backend checkpoint undisclosed. Four batches, 40 generations, $0 extra. About 4 minutes after M2 plus earlier jobs running during M3. The guide uses the model from [M2](../M2/README.md), derived from [M4's OpenAI image_gen.imagegen sheets](../M4/README.md).

## Generation record

- `paint` from `straight.png`, `diagonal.png` with reference `diagonal-ready-01.png`. Seed 87531. Job `1648e380-5fce-4f93-803d-3c49a39b710a`. 10 generations, $0 extra.

  > Repaint the input sprites in the reference style. Keep each input view, pose, proportions and silhouette locked. A young undead pig recruit in worn light khaki with a HUGE olive camouflage helmet, ragged floppy reddish pink ears, milky white eyes deep in shadow and big pink snout. Short rifle at shoulder held by two hands pointing forward and down. Crisp dark one-pixel ink outline. Group highlights, sharp rim, simple folds on sleeves. Light top left.

- `feral` from `straight.png`, `diagonal.png`. Seed 87532. Job `677e495f-9199-483f-ac0b-5edf46a94af6`. 10 generations, $0 extra.

  > Same sprite, same pose and orientation, redraw this feral zombie pig recruit with more personality. Enormous dented olive helmet, dirty folded pale pink ears, slim angry luminous milky white eyes in dark shadow, big dusty pink snout with two nostrils, one small broken tooth, muddy torn field khaki jacket, boots. Fresh from a filthy trough, pushing forward with a dark rifle in both hands ready pointing down. Unmistakable silhouette, bold black contours, restrained highlights, expertly clustered top-down pixel art.

- `open` from `paint0.png`, `paint1.png`, `feral0.png`, `feral1.png`. Seed 87533. Job `5f14ff0a-1de5-47e3-9b01-c83dd02b4ece`. 10 generations, $0 extra.

  > Remove helmet and rifle completely from all four frames. Bare round bald dirty warm brown head with short sparse bristles and floppy pig ears. White eyes, original muzzle and face, arms still in precisely the same location and pose with empty hands. Keep each sprite position, angle, proportions, silhouette, style. No other objects.

- `leanpaint` from `lean0.png`, `lean1.png`, `lean2.png`, `lean3.png`, `lean4.png`, `lean5.png`, `lean6.png`, `lean7.png`, `lean8.png`. Seed 87534. Job `f3248904-592e-434b-8175-813529802d5d`. 10 generations, $0 extra.

  > Clean up this sequence of poses without changing the pose or position in each image. Same zombie pig infantry recruit falling backwards, NO HELMET. Huge round bare dirty tan pig head with a stubble scar, angry thin milky white eyes deep in shadow, big pink snout, small chipped ivory tusks, drooping pink ears. Short body in dusty worn khaki jacket, canvas belt with brass buckle, side pouch, brown trousers and black boots. Empty hands. Keep each angle and silhouette. Premium chunky pixel art, sepia shadows, top left light. Strong black one pixel outlines. No ground or shadow.
