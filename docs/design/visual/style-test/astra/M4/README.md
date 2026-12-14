# M4 · Tin and canvas

![Two views](compare.png)

![Head hit](death.gif) ![Phone](death-phone.gif)

I used one sheet for both directions. The huge dented shell, one exposed tusk, scuffed right patch and low stare survived the turn. [B](B/compare.png) is a hand retouch with cloudy eyes, a notched ear, dried mud and a thread of drool.

Warm light on dry canvas and yellow olive steel puts the pig in a late summer field. The ears and muzzle stay salmon against cool near-black shadows. Ivory is reserved for eyes, exposed bone and the brightest chips. Cold green makes the leak distinct from both skin and dust. No red fluid. The exact RGB ramps are in [studio.py](../studio.py). Here the high glint on steel and lower value of the ears help the eyes stand out.

[impact.py](../impact.py) stages the shot on a dry patch of ground. Each strip in `beats.png` reads left to right. There are 24 ticks at 12.5 fps. The first three hold the pose. The helmet turns in 3D with two smaller rebounds, the rifle hits first and skids, then the shoulder lands and the stain spreads. The phone GIF doubles each source pixel for a nominal 50 px body at 391 ppi. Screen zoom changes its physical size. The falling body comes from a second pose sheet redrawn in this style. The 3D loose shell and detached rifle are shared with M1.

## Build and limits

Run `python sheet.py` from the parent folder with the M1 dependencies. It samples the centre of each painted pixel, quantises the colour, repairs hand and face clusters and cuts the hidden parts from the bare pair. The diagonal nostril merged with its own shadow before cleanup. The far hand shifted in the empty version. It still needs work for a close-up swap. The falling pig keeps its face a little too upright as it lands.

## Generation record

Agent `gpt-6.3-astra` (Codex). Three calls to OpenAI built-in `image_gen.imagegen` with transparency. Model checkpoint and seeds unavailable from this interface. The original outputs below are saved for deterministic rebuilding. About 5 minutes with the common tools already built. $0 incremental cost for each call.

The intended `fal-ai/qwen-image-edit-2511` ($0.03/MP) did not run. The fal account blocked input upload before generation. No charge. No new PixelLab jobs. The four reference poses reuse M1's PixelLab Pro `edit_image` batch, seed 41838. See [M1](../M1/README.md).

### poses.png → redraw.png

Output `exec-0a9dbc73-b042-4208-8b98-8e78c1532f06.png`. $0 extra.

> Redraw this exact pair of sprites as an exceptionally art-directed pixel art game sprite sheet with two equal cells, TRANSPARENT background, no cast shadows. Both have EXACTLY the attached pose, direction, camera angle, size, silhouette and proportions. Left faces directly south toward camera, RIGHT IS TURNED 45 DEGREES facing the viewer's LEFT (southwest), a very clear turn just like the reference. Both seen from ABOVE 40 degrees. This is the SAME zombie pig recruit on both sides. His HUGE low round old olive steel helmet is the dominant shape, at least HALF THE HEIGHT OF THE CHARACTER. Short little legs in a lurching ready stance, one step forward. Short stocky small body in worn brown canvas fatigues, pouch at hip, leather boots. Both hands holding his little dark rifle at shoulder exactly as in reference pointing forward down. Floppy ragged salmon ears, a chipped ivory tusk, two tiny slashes of pure white eyes glaring underneath deep black brim shadow, dusty pink broad snout with 2 dark nostrils, sickly warm taupe skin. Gritty serious dark satire. Bold beautiful hand placed pixel clusters, think authentic 1990s arcade hand-sprited sprites. Low resolution big square chunky pixels on a regular grid, ONE pixel near-black outline, unfiltered hard edges. Restrained palette of warm olive khaki, ochre, russet, shell pink, warm top-left glints, dark cool shadows. A single tan abraded patch on screen right of dented helmet and chipped rim. Absolutely no symbols, no text, no lines, no ground, no UI. Both full figures separate with broad margins. Wide transparent PNG.

### redraw.png → bare.png

Output `exec-435ac208-79be-4a6c-a8df-4b5cede9fa0b.png`. $0 extra.

> Layer extraction for game sprites. Edit the attached TWO sprites precisely in place. Remove BOTH helmets and BOTH rifles completely. Preserve the two complete bodies, still holding their hands in exactly the same posture but now empty. Keep the two pig heads equally huge but now bald and fully exposed; a dirty round brown-tan dome with a few clusters of stubble and a short scar. Big floppy ruddy ears, tiny white angry eyes, dark brow, large pink snout, one little ivory tusk. DO NOT change the size, style, orientation, location or pose in any way. Left is front facing right is facing 45 degrees down left, camera looking DOWN from above. Exactly the same short legs and tan uniform. Same chunky low resolution pixel art, hard black outline. No loose items or other drawings. Transparent background, no ground or shadow.

### stages.png and bare.png → fall.png

Output `exec-b6f33f21-77e4-46e7-9c91-1ebb54ef4277.png`. $0 extra.

> Redraw the FIRST attached square game sprite sheet of FOUR key frames, exactly that same 2 by 2 sheet, ONLY replace its character with the bald zombie pig from the SECOND reference, including its palette, spots of bristly stubble, wide pink snout, tapered big ears, ivory tusk, blank white eyes in SHADOW, dark outline, caramel combat fatigues and brown pouch on his belt. Extremely important to PRESERVE the 4 distinct poses EXACTLY from reference 1, same proportions, same position in frame, huge head, same degree of lean, same ear directions. It's an animation of a soldier falling backward. Last 2 sprites are lying on their back, boots toward camera, right arm falling limp to the ground. Heavy. Crisp hard-edged chunky pixel art like reference 2. Image 2 is ONLY style and color. Leave him without any items in his hands and no helmet in all four poses. No ground or cast shadows. 4 full separate figures on transparent.

The first reference uses 64 × 80 crops of the approved pair at 10×. The third uses 64 × 64 crops of M1's four bare fall keys at 6×.
