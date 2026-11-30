# PixelLab test: recruit pig, 2 densities

Date: 2026-11-29. Agent: Claude. Branch: `design/pixellab-test`.
Language: ASD-STE100 Simplified Technical English.

## 1. Result

- PixelLab made the recruit in 2 densities, 2 views, walk (8 frames) and shoot (4 frames).
- The walk clips are usable. The palette, outline and size are the same in the 2 views.
- The shoot clips are weak. The model does not put the rifle at the shoulder. Three of four shoot clips needed a fix or have a known defect (section 6).
- The cost of this test was 37 generations of the 40 trial generations.

Files:

| Path | Content |
| --- | --- |
| `A/<view>-<anim>-<nn>.png` | Density A, 1x, transparent, canvas 80 x 80 |
| `B/<view>-<anim>-<nn>.png` | Density B, 1x, transparent, canvas 96 x 96 |
| `A/*.gif`, `B/*.gif` | 3x, nearest neighbour, background `#6b7a4a`, 8 fps (delays 120/130 ms alternate, because GIF uses 10 ms steps) |
| `compare.png` | 3x sheet. Rows: reference, A straight, A diagonal, B straight, B diagonal. Columns: 8 walk frames, then 4 shoot frames |
| `tools/build_outputs.py` | Makes the PNG frames, the GIFs and `compare.png` from `work/` |
| `work/` | Source downloads: PixelLab frames, fixed frames, the 3 B base tries (`B_tries.png`), the call log |

View names: "straight" = PixelLab direction `south`. "Diagonal" = `south-west` (front-left: the pig looks down and to the left of the screen).

## 2. Reference measurement

| Sprite | Canvas | Opaque pixels (w x h) | Colours |
| --- | --- | --- | --- |
| `recruit-straight-walk-1x.png` | 35 x 50 | 35 x 50 | 124 |
| `recruit-straight-shoot-1x.png` | 35 x 50 | 35 x 50 | 127 |

Each reference file has 1 frame. The body fills the full canvas.
Target body height: A = 50 px. B = 1.25 x 50 = 63 px (62.5).

Result body sizes (opaque box, width x height, all frames of the clip):

| Set | Walk | Shoot (flash included) |
| --- | --- | --- |
| A straight | 35 x 51-52 | 34-35 x 52 (61 with the flash below the feet) |
| A diagonal | 34 x 48-52 | 33-38 x 53-55 |
| B straight | 46 x 64-68 | 46-47 x 65-68 |
| B diagonal | 41 x 65-67 | 41-42 x 67-69 |

A is on target (+1 to 2 px for the walk bob). B is 1.28 x at rest (64 px) and up to 1.36 x in the walk. The diagonal views have the same height as the straight views (difference 0 to 3 px).

## 3. Tools and models, number of calls

| Tool (model / mode) | Calls | Generations | Use |
| --- | --- | --- | --- |
| `get_balance` | 3 | 0 | Balance at start, before the fixes, at end |
| `search_help` | 5 | 0 | Tool references, sizes, billing |
| `get_upload_url` + upload | 1 + 8 files | 0 | Reference sprites, B base, frames for the edit |
| `create_image_pro_flash` (Pro Flash, style image = reference) | 3 (+1 refused) | 15 | B base sprite at 1.25 x. 3 tries (section 5) |
| `create_character` (`v3` + reference image, 8 directions) | 2 | 2 | A from the reference sprite; B from the Pro Flash sprite |
| `animate_character` (`v3`, custom action) | 8 (+1 refused) | 10 | Walk and shoot, 2 views, 2 densities |
| `edit_image` (text edit, 4 frames in 1 batch) | 1 | 10 | Fix of A straight shoot |
| `pixelart_workbench` (`describe`, `inspect`, `split`, `edit`) | 12 | 0 | Review of frames, fixes of 2 shoot clips |
| `wait_for_jobs`, `get_character`, `get_image` | 15, 1, 1 | 0 | Status and download |
| Character ZIP download (`/mcp/characters/<id>/download`) | 2 | 0 | All frames as PNG |

Not used: `inpaint_image` (10 generations a call; the free workbench did the same fixes).

## 4. Balance and cost

| Moment | Generations remaining | Credits |
| --- | --- | --- |
| Before | 40 of 40 (trial), +10 daily bonus | $0.00 |
| Before the fixes | 13 | $0.00 |
| After | 3 of 40 | $0.00 |

Used: 37 generations. The daily bonus was not used.
PixelLab does not give a fixed USD price for 1 generation (answer of `search_help`). Credit prices are per tool, about $0.005 to $0.15 a call.

Cost per view and animation (generations, from the job receipts):

| Item | A (80 px canvas) | B (96 px canvas) |
| --- | --- | --- |
| Base sprite | 0 (the reference) | 5 a try; 15 for 3 tries |
| Character, 8 directions | 1 | 1 |
| Walk, 8 frames, 1 view | 1 | 2 |
| Shoot, 4 frames, 1 view | 1 | 1 |
| Fix with `edit_image` (1 batch, 4 frames) | 10 | (not used) |
| Fix with `pixelart_workbench` | 0 | 0 |

This test: A = 1 + 4 + 10 = 15. B = 15 + 1 + 6 = 22.

Estimate for 1 full unit: 2 views x 8 animations = 16 clips. Some clips have 8 frames, some have 4.

| | A | B |
| --- | --- | --- |
| Base and character | 1 | 6 (1 good Pro Flash try) to 16 (3 tries) |
| 16 clips, first try | 16 | 16-32 (1 for 4 frames, 2 for 8 frames) |
| Re-rolls (about 1 in 3 clips) | 5 | 5-10 |
| `edit_image` fixes (0 to 2 batches) | 0-20 | 0-20 |
| **Total** | **about 22-42** | **about 27-78** |

Use the free workbench for small fixes. Then a unit is near the low number. The trial (40 generations) is not sufficient for 1 full unit at B.

## 5. Process

1. Pad the reference to 48 x 64 (transparent border). This gives space for the diagonal view.
2. A: `create_character` v3 with the padded reference. The south view stays the reference, pixel for pixel. PixelLab drew the 7 other directions in the same palette and outline.
3. B: `create_image_pro_flash` with the reference as style image. Pro Flash has no figure-height parameter. The canvas size controls it:
   - 60 x 80 canvas: figure 34 x 55 (1.1 x). Too small.
   - 52 x 68 canvas: figure 48 x 68 (1.36 x). Too large.
   - 48 x 64 canvas: figure 46 x 64 (1.28 x). Used.
4. B: `create_character` v3 with this sprite (padded to 60 x 76).
5. `animate_character` v3, 1 view a call: walk 8 frames, shoot 4 frames. The same text for A and B:
   - Walk: "walking forward at a steady march, legs alternate, the rifle stays held low in both hands, small body bob, helmet stays on".
   - Shoot: "standing firm, holds the assault rifle at the shoulder with both hands and points it straight forward toward the viewer, fires: a bright yellow-white muzzle flash at the rifle muzzle, small recoil kick back, then ready to fire again".
6. Review every frame at 3 x to 14 x. Fix the defects (section 6).
7. `tools/build_outputs.py`: hard alpha (0 or 255), file names, GIFs, `compare.png`.

## 6. Defects and fixes

| Set | Defect | Fix |
| --- | --- | --- |
| A straight shoot | The rifle is not in the hands in frames 3-4. The flash is below and to the left of the feet, away from the rifle (frames 1-2). | `edit_image` (10 generations), 4 frames, text: rifle at the shoulder, barrel to the viewer, remove the yellow blob. Result: the rifle is in the hands in all frames. But the rifle is vertical, frames 3-4 point it up, and the figure moves up and down by 4 px. Then `pixelart_workbench edit`: the clip uses edited frames 1, 2, 2, 1 (aim, fire, recoil, aim). Frame 1 and 4 moved up 3 px (`copy_region`) to stop the jump. Frame 3 moved up 1 px (recoil). A 7 x 7 px flash (3 colours, `brush`) at the lower rifle tip in frame 2. A 4 px smoke puff in frame 3. |
| B diagonal shoot | Frames 2-3: a large flash star (about 30 x 25 px) covers the hands and the lower body. The rifle is not visible. | `pixelart_workbench edit`: frame 2 = frame 1 (`copy_region`) + a 7 x 7 px flash at the muzzle (35,64). Frame 3 = frame 1 moved up 1 px (recoil) + a smoke puff. Frame 4 not changed. |
| B straight shoot | The rifle is at the hip, across the body, and points down-right. It is not at the shoulder. The flash (frame 2) is at the rifle tip. | Not fixed. A correct fix needs a new rifle drawn by hand in 4 frames. |
| A diagonal shoot | The rifle is at the hip and points forward-left. It is not at the shoulder. The flash (frames 2 and 4) is at the muzzle. The flash is white, the other clips have a yellow flash. | Not fixed. |
| A and B diagonal walk | The head turns more to the left (near west) than in the diagonal rotation. | Not fixed. The difference is small at 1 x. |
| All animations | The animation canvas is larger than the character canvas (A: 48 x 64 to 80 x 80; B: 60 x 76 to 96 x 96). | Not a defect for the game. The files keep the animation canvas. |

No size difference between the views was found (section 2). Palette and outline are the same in the 2 views of each density.

## 7. Refusals

PixelLab did not refuse a weapon. The words "assault rifle", "fires" and "muzzle flash" were accepted in every call. A neutral wording was not necessary.

Two requests were refused because of the trial plan, not because of the content:

- `create_image_pro_flash` during a running job: "Maximum 1 concurrent background jobs allowed (Tier 0). You have 1 active jobs. Free plan: 1 generation at a time. Upgrade for higher concurrency (more generations at once)."
- `animate_character` with 2 directions: "This request needs 2 parallel generations (one per direction), but your plan allows 1 at a time. Request at most 1 direction(s) per call, or upgrade for higher concurrency."

## 8. What the tools could not do

1. Aim to the camera. The v3 animation model did not put the rifle at the shoulder in the straight view. It keeps the rifle at the hip or holds it vertical. A rifle that points at the viewer needs foreshortening. The model did not draw it.
2. Set the figure height. Pro Flash has no height parameter. The canvas size changes the figure size, but not exactly (3 tries, 15 generations).
3. Edit 1 frame of a batch. `edit_image` applies the same text to all frames. It cannot add a flash in 1 frame only. It also moved the figure between frames. It costs 10 generations for each batch.
4. Work in parallel on the trial. 1 job at a time, 1 direction a call. Each job took 30 to 70 s. Paid tiers allow 8 to 20 jobs.
5. Keep the flash style. Each clip draws its own flash (size, colour, shape). For the game, a flash drawn once (in code or as 1 sprite) is better.
6. Keep the number of colours. The reference has about 125 colours. The animation frames have 65 to 101 colours. The workbench can reduce colours, but this test did not do it.

## 9. Recommendation

- Use PixelLab v3 for the walk, idle and other body motion. Start from our own south sprite (`create_character` with a reference). The cost is 1 generation a clip at density A.
- Do not use PixelLab for the shoot pose alone. Draw 1 shoot key frame by hand (rifle at the shoulder, foreshortened). Give it to `animate_character` as `custom_start_frame_url`. Or animate the rifle and the flash in code (art brief section 5).
- For density B, do not use Pro Flash to scale the sprite. Draw the B base by hand or accept the size Pro Flash gives.
- Fix defects with `pixelart_workbench` (free), not with `edit_image` (10 generations).

## 10. Round 2 (2026-11-29)

Request (Yaroslav): B (1.25 x) is too dense. A is almost correct but not tidy. Do not make A and B again; keep their files. Make density C (1.1 x) and a tidy copy of A (A-clean).

### 10.1 Result

- C is on target: the body is 35 x 54 px at rest (target 55 px, limit +/- 2 px). The walk is 53-55 px (straight) and 51-55 px (diagonal). The two views have the same palette, outline and size.
- A-clean uses 1 palette of 31 colours for all 24 frames (A: 224 colours). The outline is closed and dark. A-clean has fewer noise pixels. The pose, the size and the motion are the same as A.
- The shoot pose is still the weak part. In C, the rifle is at the hip, not at the shoulder (both views). The flash is at the muzzle after the fix.

New files:

| Path | Content |
| --- | --- |
| `C/<view>-<anim>-<nn>.png`, `C/*.gif` | Density C, 1x, transparent, canvas 84 x 84. GIFs: 3x, 8 fps, background `#6b7a4a` |
| `A-clean/<view>-<anim>-<nn>.png`, `A-clean/*.gif` | A after the cleanup, canvas 80 x 80 (same as A) |
| `compare2.png` | 3x sheet. Rows: A straight, A diagonal, A-clean straight, A-clean diagonal, C straight, C diagonal. Columns: 8 walk frames, then 4 shoot frames |
| `tools/clean_a.py` | Makes `A-clean/` from `A/` (palette, noise, outline). Free, no PixelLab call |
| `tools/build_round2.py` | Makes `C/` from `work/zipC` and the fixed frames, then `compare2.png` |
| `work/C/` | The 6 C base tries (`base-<canvas>.png`), the used base (`C_base_52x68.png`), the fixed diagonal shoot frames, the 2 rejected straight shoot tries (`retries-straight-shoot.png`) |
| `work/A-clean-palette.png` | The shared palette of A-clean (8 px a colour) |

Note: compare2 has 2 rows for A and 2 rows for A-clean (straight and diagonal), so you can compare the two views directly.

### 10.2 Balance and cost

| Moment | Generations remaining | Credits |
| --- | --- | --- |
| Before round 2 | 2000 of 2000 (subscription Tier 1 "Pixel Apprentice", active; refill 2026-12-29) | $0.00 |
| After round 2 | 1963 of 2000 | $0.00 |

Used: 37 generations. The job receipts give the same sum:

| Item | Calls | Generations |
| --- | --- | --- |
| `create_image_pro_flash`, C base, 6 canvas tries | 6 | 30 (5 each) |
| `create_character` v3 + reference (C, 8 directions) | 1 | 1 |
| `animate_character` v3: walk 8 frames, 2 views in 1 call | 1 | 2 |
| `animate_character` v3: shoot 4 frames, 2 views in 1 call | 1 | 2 |
| `animate_character` C straight shoot, 2 more tries (v3, pixminimax) | 2 | 2 (rejected) |
| `pixelart_workbench` (`inspect`, `describe`, `edit`, `join`) | 4 | 0 |
| `get_balance` 2, `get_upload_url` 1 (+2 files), `wait_for_jobs` 6, `get_character` 1, character ZIP 1 | 13 | 0 |
| A-clean (Python, `tools/clean_a.py`) | 0 | 0 |

`reduce_colors` was not used. It costs 0.1 generation a call, but Python gives the same shared palette and also removes noise and closes the outline in one step.

Cost per view and animation for C (84 x 84 animation canvas):

| Item | Generations |
| --- | --- |
| Base sprite (Pro Flash, up to 96 px) | 5 a try. Now that the canvas is known (44 x 64), 1-2 tries |
| Character, 8 directions | 1 |
| Walk, 8 frames, 1 view | 1 |
| Shoot, 4 frames, 1 view | 1 |
| Fix with `pixelart_workbench` | 0 |

Estimate for 1 full unit at C (2 views x 8 animations = 16 clips): base 5-10 + character 1 + 16 clips + about 5 re-rolls = **about 27-32 generations**. Tier 1 gives 2000 generations a month. This is sufficient for about 60 units at C, if all re-rolls stay low.

### 10.3 Density C: process

1. Upload the reference sprite (35 x 50) as the Pro Flash style image. Use the same text for all tries.
2. Pro Flash has no figure-height parameter. Find the height with the canvas size. The figure does not scale linearly with the canvas:

   | Canvas | Figure (w x h) | Result |
   | --- | --- | --- |
   | 40 x 56 | 34 x 51 | too small |
   | 44 x 56 | 35 x 51 | too small |
   | 44 x 60 | 36 x 52 | too small |
   | 48 x 60 | 34 x 53 | 2 px under the limit |
   | 40 x 60 | 36 x 54 | in the limit |
   | **44 x 64** | **35 x 54** | **in the limit, used** (clean, the camo is near the reference) |

   Round 1 had: 48 x 64 gave 46 x 64 and 60 x 80 gave 34 x 55. Thus the same canvas height can give 54 or 64 px. Make 2-3 tries in parallel.
3. Pad the base to 52 x 68 (transparent). `create_character` v3 with this image as the south view.
4. `animate_character` v3, south and south-west in 1 call (Tier 1 allows parallel jobs). The same walk and shoot text as round 1. `keep_first_frame = false`, so the clip has exactly 8 or 4 frames.
5. Review every frame at 4x to 10x. Fix the defects (10.4).

Note: the C body has a smaller helmet and a longer body than the reference. Pro Flash keeps the palette, the camo and the outline of the reference, but not the large "chibi" helmet. Yaroslav must decide if this is acceptable.

### 10.4 C: defects and fixes

| Set | Defect | Fix |
| --- | --- | --- |
| C diagonal shoot | The rifle points forward-left (muzzle at the left, x 24, y 46). The model put a large flash star (about 18 x 30 px) at the right side, over the right leg, in frames 2 and 4. Frame 3 had a yellow tracer from the legs to the lower right. | `pixelart_workbench edit`, 1 call, free: frames 2 and 4 = frame 1 (`copy_region`, the aim pose). Frame 2: a 7 x 7 px flash (white core, yellow, orange tips; 22 px, `patch_pixels`) at the left muzzle. Frame 3: the 25 tracer pixels erased; a 5 px smoke puff at the muzzle. The clip is now aim, fire, recoil, aim. |
| C straight shoot | The rifle is at the hip, across the body, and points down-right. It is not at the shoulder. The flash (frames 1 and 3) is at the muzzle. | Not fixed. 2 more tries (1 generation each): (a) v3, text "presses the stock into the shoulder ... barrel points toward the viewer": the same hip pose. (b) pixminimax: frames 1-2 point the rifle at the viewer, but the rifle is not readable at 1 x, and frame 3 is a flash over the full body. Both tries rejected; the first clip is kept. |
| C diagonal walk | The head turns more to the left than the diagonal rotation (the same as A and B). | Not fixed. Small at 1 x. |
| C straight walk | The feet move only a little (short steps). | Not fixed. The walk reads as a march at 1 x. |

No size difference between the views: straight 35 x 53-55, diagonal 33 x 51-55 (walk).

### 10.5 A-clean: process

`tools/clean_a.py` (Python, no PixelLab call) does these steps on the 24 A frames:

1. **One palette, at most 32 colours, for the full set.** Weighted k-means on the unique colours (weight = count^0.25, so rare colours such as the snout pink and the rifle keep an entry). 3 entries are kept for the flash (white core, yellow, orange). The darkest colour of A stays in the palette, so the outline does not become lighter. Result: 32 palette entries, 31 used (A: 224 colours).
2. **Remove noise.** An interior pixel (8 opaque neighbours) with no neighbour of its own colour, while 5 or more neighbours have one colour, gets that colour. 2 passes. Dark pixels (eyes, nostrils, outline) and flash pixels are not changed. 626 pixels changed in 24 frames (about 26 a frame). Islands of 1-2 px outside the body: none found in A.
3. **Close the dark outline.** An edge pixel (next to a transparent pixel) that is not dark gets a dark palette colour of a near hue. Bright edges (flash, smoke) are not changed. 1765 pixels changed (about 74 a frame). The silhouette does not change: no pixel is added or removed.

Measurements (all 24 frames):

| | A | A-clean |
| --- | --- | --- |
| Colours in the set | 224 | 31 |
| Pixels with no neighbour of the same colour (a frame) | 303 | 124 |
| Dark edge pixels (luminance < 48) | 58 % | 97 % (the rest is flash and smoke) |
| Size, pose, canvas | - | the same as A |

Problems seen and fixed during the work:

- The first palette (k-means on all pixels) lost the orange of the flash and the grey of the rifle. Fix: cluster the unique colours with a weight, and keep 3 flash entries.
- The first outline rule put a black line around the white flash and the smoke puff. Fix: do not outline bright pixels.

Known limits of A-clean: the rifle in the straight shoot clip is now dark olive-grey (the blue-grey highlight of A is gone). The camo pattern is less noisy, but the camo spots are still small. A tidier camo needs a hand edit or fewer camo colours.

### 10.6 What the tools could not do (round 2)

1. Pro Flash cannot set the figure height. 6 tries (30 generations) to get 54 px. The same canvas height (64) gave 54 px and 64 px in two rounds.
2. The rifle at the shoulder in the straight view: no result after 3 tries in round 2 (v3 twice, pixminimax once). This agrees with round 1. Draw 1 shoot key frame by hand.
3. The animation model puts the flash at a wrong place when the rifle direction is not clear (C diagonal: the flash at the stock end).

### 10.7 Recommendation (round 2)

- Density: choose between A-clean (50 px, the reference look) and C (54 px, a little more detail, a smaller helmet). B is not used.
- Keep the A-clean cleanup (`tools/clean_a.py`) as the last step for every PixelLab set: 1 palette for a unit, noise removal, closed outline. It is free and takes 2 s.
- For C, use the canvas 44 x 64 with the reference style image. Expect 1-2 base tries.
- Draw the shoot key frame by hand, or animate the rifle and the flash in code (art brief section 5).

## 11. Round 3 (2026-11-29): shoot pose, straight view, one try

Task (Yaroslav): 1 shoot key frame and 1 shoot clip of 4 frames for the A-clean recruit, straight view (`south`) only. Use at most 5 generations. Do 1 normal try only.

### 11.1 Result

| Path | Content |
| --- | --- |
| `shoot/straight-shoot-01.png` ... `-04.png` | 1x, transparent, canvas 80 x 80 (the same as the A-clean walk). Frames: aim, recoil, recover, aim |
| `shoot/straight-shoot.gif` | 3x, nearest neighbour, background `#6b7a4a`, 8 fps (120 ms a frame, because GIF uses 10 ms steps) |
| `compare3.png` | 4x. A-clean walk frame 1, then the 4 new shoot frames |
| `work/r3/key-frame.png` | The key frame after the workbench fix |
| `work/r3/key.py`, `frames.py`, `build_r3.py` | The scripts for the key frame, the 4 frames, the GIF and `compare3.png`. Run them from `docs/design/visual/pixellab-test/` |
| `work/r3/v3-try-4x-frames.png` | The rejected PixelLab v3 clip (4x) |

The shoot frames are drawn by hand (pixel by pixel, with a script), not by the PixelLab model. The one PixelLab try was not usable (11.3).

### 11.2 Process

1. Start from `A-clean/straight-walk-01.png`. Use only colours of the A-clean palette (31 colours; the frames use 24).
2. Head lean: move the rows of the head, helmet and ears (y 17-46) 1 px to the left of the screen (toward the stock).
3. Remove the hanging arm at the left of the screen (y 55-61) and close the outline.
4. Rifle: the stock (4 x 4 px) is at the pig's right shoulder (the left of the screen, x 27-30, y 46-49). The receiver and the short handguard go toward the viewer and a little down (x 29-33, y 50-58). The muzzle is a black 2 x 2 px hole with a grey rim at y 58-59. The rifle is 14 px long: it is foreshortened. Fill `#383125`, light edge `#827666`, 3 glints `#aaa48c`, black outline.
5. Hands: the right hand (left of the screen) is on the grip, below the stock (x 27-29, y 50-53). The left arm goes from the other shoulder across the chest; the left hand is under the handguard (x 34-36, y 56-57).
6. `pixelart_workbench lint`: 0 errors, 0 warnings. Silhouette 35 x 51 px, the bottom row is y 67, the same as the walk. Thus the ground point is the same.
7. One PixelLab try (11.3). Rejected.
8. `pixelart_workbench edit` (`patch_pixels`, 18 px, free): the hand of the walk pose stayed at the right shoulder as a 5 px spike. Removed, outline closed.
9. The 4 frames (`frames.py`):
   - 01 aim = the key frame.
   - 02 recoil = the rows y 17-54 (head, shoulders, rifle, hands) 1 px up the screen (back, away from the viewer). The legs and feet do not move.
   - 03 recover = the rifle, hands and shoulders are back in the aim position. The head (y 16-47) is still 1 px back. It follows 1 frame later.
   - 04 aim = the key frame.
   - No muzzle flash.

### 11.3 The PixelLab try (exact prompt)

Tool: `animate_character`, mode `v3`, character `7d1cdc5f-ab68-459a-b73b-a90cf86623b4` (A), direction `south`, `frame_count` 4, `keep_first_frame` false, `custom_start_frame_url` = the hand-drawn key frame (upload). `action_description`:

> soldier stands still and fires one shot: the rifle stock stays pressed into his right shoulder, both hands stay on the rifle, the short rifle points toward the viewer and a little down. Frame 1 aim, frame 2 the shoulders and rifle kick back 1 pixel from the recoil, frame 3 recover, frame 4 aim again. Feet do not move. No muzzle flash, no smoke.

There was no refusal. The result (`work/r3/v3-try-4x-frames.png`):

- Frames 1-2: near the key frame, but the 2 hands are large pink blobs.
- Frame 3: the rifle is at the hip and points down-left, at the ground.
- Frame 4: the rifle points down. A stray grey puff is at the left, away from the muzzle.

The model again moved the rifle away from the shoulder (the same as rounds 1 and 2). I did not make more tries (the rule: 1 try).

### 11.4 Cost

| Item | Generations |
| --- | --- |
| `animate_character` v3, 4 frames, 80 x 80, 1 direction | 1 (rejected) |
| `pixelart_workbench` lint, scale, edit | 0 |
| `get_balance` 2, `get_upload_url` 1, `wait_for_jobs` 1 | 0 |
| **Total round 3** | **1** (balance 1963 -> 1962 of 2000) |

The budget was 5. 4 generations were not used.

### 11.5 What still looks wrong

1. The legs are in the walk stride (one foot in front). A shooter stands with the feet apart. A standing leg pose needs a hand edit or a PixelLab idle frame as the base.
2. The rifle is dark olive-grey on a dark camo body. At 1x it shows as a dark bar with a light edge at the left shoulder. It is readable, but not strong. A cooler grey (not in the A-clean palette) would give more contrast. Yaroslav must decide if a new palette colour is permitted.
3. The left arm across the chest is hard to see at 1x. The camo and the sleeve have near colours.
4. The recoil is a 1 px move of the full upper body. It is small at 1x (this is the request), but the clip looks nearly static at 8 fps.
5. The hand-drawn pixels are cleaner than the model pixels near them. Small areas (the hands, the stock) look flatter than the camo of the body.

### 11.6 Recommendation (round 3)

- The rifle-at-the-shoulder pose is possible by hand in about 1 key frame and a script. PixelLab v3 did not keep it, also with the correct start frame. For the diagonal view and the other units, draw the shoot key frame by hand and make the 4 frames by a pixel shift (free), or animate the rifle and the recoil in code (art brief section 5).
- If Yaroslav approves this pose, the next step: a standing leg pose, then the diagonal view by the same method.

## 12. Round 4 (2026-11-30): ready pose, walk

Rule from Yaroslav: one unit = one pose. The pig always holds the rifle at the ready: the stock at the right shoulder (the left of the screen in the south view), both hands on the rifle, the rifle points forward and a little down. The pig walks in this pose. Shooting = the same pose and a muzzle flash that the game draws. Budget: at most 4 generations, 1 try, no retries.

### 12.1 Result

| Path | Content |
| --- | --- |
| `ready/south-walk-01.png` ... `-08.png` | South walk, 8 frames, 1x, transparent, canvas 80 x 80. Not edited |
| `ready/south-west-walk-01.png` ... `-08.png` | South-west walk, 8 frames, 1x, transparent, canvas 80 x 80. Fixed with the workbench (12.4) |
| `ready/south-walk.gif`, `ready/south-west-walk.gif` | 3x, nearest neighbour, background `#6b7a4a`, 8 fps (125 ms a frame; GIF stores 120 or 130 ms) |
| `compare4.png` | 4x. Rows: A-clean straight walk, ready south walk, A-clean diagonal walk, ready south-west walk. 8 frames each |
| `work/r4/base/` | The 2 rotations of the new character (south, south-west) |
| `work/r4/zip/` | The PixelLab download (8 rotations, 2 walk clips, not edited) |
| `work/r4/fix_sw.py`, `sw_ops.py`, `sw-ops.json` | The south-west fix: the calculation and the workbench operations |
| `work/r4/sw-workbench-frames.png` | The workbench result (frame 1 = the base, frames 2-9 = the walk) |
| `work/r4/build_r4.py` | Makes the south PNGs, the GIFs and `compare4.png`. Run it from `docs/design/visual/pixellab-test/` |

Summary:

- South: good. In all 8 frames the rifle stays at the shoulder, both hands stay on it, and only the legs step. The model kept the pose of the start image.
- South-west: the model lost the rifle in all 8 frames and added a spike above the helmet. I fixed the 8 frames with the workbench (12.4). The pig faces more to the west than to the south-west (12.5).

### 12.2 Process and exact prompts

1. Style and pose reference: `shoot/straight-shoot-01.png` (round 3). This is the A-clean recruit with the rifle at the right shoulder, drawn by hand. It is the ready pose. Body 35 x 51 px, canvas 80 x 80.
   Reason: `style_image_url` is only in `pro` mode (10 generations, more than the budget). `v3` with a reference image keeps the image as the south view and costs 1 generation.
2. `create_character`, mode `v3`, `reference_image_url` = the upload of that frame, `n_directions` 8 (the tool cannot make only south and south-west; 8 directions have the same price), `view` low top-down, name `recruit-ready-r4`, character id `0c0c5e36-b472-4ca1-9345-8c2e837fab00`. `description`:

   > zombie pig infantryman, satire, top-down phone game. Olive camo helmet, plate carrier, camo uniform, pink snout, brown floppy ears. Ready pose: he always holds a short assault rifle at the ready, the stock at his right shoulder, both hands on the rifle, the rifle points forward and a little down, hands of normal size.

3. `animate_character`, mode `v3`, directions `south` and `south-west` (1 call, 2 jobs), `frame_count` 8, `keep_first_frame` false, `animation_name` `ready-walk`. `action_description`:

   > soldier walks forward at a steady pace in the ready pose: the rifle stock stays at his right shoulder, both hands stay on the rifle, the rifle points forward and a little down and does not move. Only the legs step; the arms, rifle and head stay still. No muzzle flash.

4. No refusal.
5. The south-west fix with `pixelart_workbench` (12.4).

### 12.3 Cost

| Item | Calls | Generations |
| --- | --- | --- |
| `create_character` v3 + reference, 80 x 80, 8 directions | 1 | 1 |
| `animate_character` v3, walk 8 frames, 80 x 80, south + south-west | 1 | 2 (1 a direction) |
| `pixelart_workbench` (`join`, `edit` 2 times) | 3 | 0 |
| `get_balance` 2, `get_upload_url` 1, `wait_for_jobs` 3, `get_character` 1, character ZIP 1 | 8 | 0 |
| **Total round 4** | | **3** (balance 1962 -> 1959 of 2000) |

The budget was 4. 1 generation was not used. The cost of the ready walk for 1 view is 1 generation. A new character in the ready pose (8 rotations) is 1 generation.

### 12.4 Defects and fixes

| View | Defect | Fix |
| --- | --- | --- |
| South-west walk, all 8 frames | The rifle is not in front of the body. Only the pink hands show at the left. A thin dark spike (3-7 px, rifle colours) comes out of the top of the helmet. The model moved the rifle to the top of the head. | `pixelart_workbench join` (the south-west base rotation + the 8 walk frames = 1 clip of 9 frames), then 1 `edit` (28 operations, all guarded, all matched). For each walk frame: (a) `patch_pixels`: erase the spike above the helmet (10-27 px); (b) `copy_region`: the top row of the helmet from the base; (c) `copy_region`: the rifle and hands block (x 16-33, y 45-56) from the base, moved down 0 or 1 px with the body bob; (d) `patch_pixels`: erase the old arm outline under the block (3-6 px, 4 frames). The result is pixel-identical to the local calculation `fix_sw.py`. |
| South-west walk, frames 2-8 | A blue eye (2-3 px, `#5276b6` and 4 dark blues). Blue is not in the A-clean palette; the base eye is cream. | `pixelart_workbench edit`, 1 `map_colors` (17 px): light blue -> `#bda692`, dark blues -> `#262017`. |
| South walk | None found. | - |

### 12.5 What still looks wrong

1. **South-west direction.** The pig faces nearly west (a side view), not front-left. The rifle points to the left of the screen, not forward-left and down. Compare the A-clean diagonal row in `compare4.png`. The v3 rotation drew this from the south reference. A better south-west needs a hand-drawn south-west reference (`direction_images`, 0.25 generation) or a hand edit.
2. **South-west rifle.** The rifle and the hands are a copy of the base rotation. The rifle is short and dark on a dark body. At 1x it is hard to see. The arms do not sway (correct for the ready pose, but the upper body looks stiff).
3. **South-west ground point.** The lowest pixel changes from y 66 to y 70 (frames 6-7: the front foot steps down). The south clip changes only from y 66 to y 68. In the game, the south-west unit can look like it moves up and down by 4 px.
4. **South-west size.** Height 48-53 px, width 31 px. South: 50-51 px, width 35 px. The difference is from the side view, not from the scale.
5. **Palette.** South uses 34 colours (11 not in the A-clean palette). South-west uses 40 colours (18 not in the A-clean palette). Run the A-clean cleanup (`tools/clean_a.py`: 1 palette, noise, outline) on the ready frames before the game uses them.
6. **South rifle (the same as round 3).** The rifle points at the viewer and is foreshortened. At 1x it is a dark bar at the left shoulder. It is readable but not strong.
7. **The muzzle point for the game flash.** The game must know where the muzzle is in each view. South: about x 31-32, y 58-59 (the round 3 frame; the walk bob moves it by 1-2 px). South-west: the left end of the rifle, about x 21-23, y 49-51. Measure it per frame before the flash is added in code.

### 12.6 Recommendation (round 4)

- The method works for the south view: draw 1 ready-pose frame by hand, give it to `create_character` v3 as the reference (1 generation), then animate the walk with v3 (1 generation a view). The model keeps a pose when the pose is already in the start image.
- For the other views, give the hand-drawn pose also as `direction_images` (south-west, west and so on), so that the model does not draw the rifle again. Each direction you draw costs 0.25 generation.
- Then run the A-clean cleanup on all frames.

## 13. Round 5 (2026-11-30): fix the ready pose

Request from Yaroslav (after `compare4.png`). Budget: at most 15 generations.

1. The left arm (the right of the screen in the south view) is a long straight stick across the chest. Make a natural arm: short upper arm, bent elbow near the body, the hand under the handguard, a hand of normal size, a sleeve with camo.
2. The rifle is a dark bar on a dark body. Give it 2 lighter gun-metal tones (at most 2 new grey colours). Keep the 1 px dark outline.
3. South-west faces west (side view). It must face front-left (3/4 view), as the A-clean diagonal row. The rifle is at the right shoulder and points forward-left and a little down. Both hands are visible.

### 13.1 Result

| Path | Content |
| --- | --- |
| `ready2/south-walk-01.png` ... `-08.png` | South walk, 8 frames, 1x, transparent, canvas 80 x 80. Cleaned (13.4) |
| `ready2/south-west-walk-01.png` ... `-08.png` | South-west walk, 8 frames, 1x, transparent, canvas 80 x 80. Cleaned (13.4) |
| `ready2/south-walk.gif`, `ready2/south-west-walk.gif` | 3x, nearest neighbour, background `#6b7a4a`, 8 fps (125 ms a frame) |
| `compare5.png` | 4x. Rows: round 4 south walk, round 5 south walk, A-clean diagonal walk, round 5 south-west walk. 8 frames each |
| `work/r5/tries-4x.png` | South: round 4 base, pixen tries 1, 2, 3, the fixed base frame |
| `work/r5/tries-sw-4x.png` | South-west: A-clean diagonal frame 1, pixen tries 1, 2, 3, the fixed base frame |
| `work/r5/s-pixen*.png`, `sw-pixen*.png` | The pixen results, not edited |
| `work/r5/fix_r5.py`, `ops-south.json`, `ops-sw.json` | The pixel fix: the calculation and the workbench operations |
| `work/r5/wb-south.png`, `wb-sw.png` | The fixed base frames (workbench output). They are the south and south-west views of the new character |
| `work/r5/zip/` | The PixelLab download (8 rotations, 2 walk clips, not edited) |
| `work/r5/build_r5.py`, `palette.png` | The cleanup, the GIFs and `compare5.png`. Run it from `docs/design/visual/pixellab-test/` |

Summary:

- South: the 2 arms are bent and short. The upper arms have camo sleeves. The 2 pink hands are on the rifle. The rifle is gun-metal grey with 2 light tones and a black outline. It reads at 1x. The stock is at the right shoulder (the left of the screen). The rifle goes down across the body to the left hip of the pig (the right of the screen). This is a "low ready" carry, not a rifle that points straight at the viewer (13.5, item 1).
- South-west: the pig faces front-left (3/4 view), the same as the A-clean diagonal. The rifle points forward-left and down. Both hands are on the rifle.
- Walk: in both views the rifle and the arms stay in the pose in all 8 frames. Only the legs step.

### 13.2 Process and exact prompts

The tool `edit_image_pixen` costs 1 generation for each image. `inpaint_image` and `edit_image` cost 10 for an 80 x 80 canvas. Thus I used pixen for the tries and the free workbench for the fixes.

**South base frame.** Input: `work/r4/base/south.png` (the round 4 rotation).

- Try 1 (USED). The first wording had 534 characters. The client refused it before it was sent: `String should have at most 500 characters`. No cost. The sent wording:
  > Fix the arms and rifle. Pig soldier holds a short assault rifle at the ready: stock at his right shoulder (image left), rifle points toward the viewer and a little down. Other arm natural: short upper arm, elbow bent close to the body, normal-size hand under the handguard, camo sleeve. Rifle is gun-metal grey with two lighter grey tones and a 1 px black outline, clearly visible on the dark body. Keep size, helmet, head, legs, palette.

  Result: good arms, grey rifle, but the rifle is long and goes down-right to outside the body. The hands are large and the forearms are bare pink.
- Try 2 (rejected):
  > Pig soldier, front view. He holds a SHORT rifle at the ready: stock at his right shoulder (image left), rifle points straight toward the viewer and a little down, foreshortened, muzzle low near body centre. Right hand on grip below stock. Left arm: short upper arm, elbow bent close to the body, normal-size pink hand under the handguard. Rifle gun-metal grey, two lighter grey tones, 1 px black outline. Keep size, helmet, head, legs, palette.

  Result: the rifle is horizontal across the chest and points to the right. The body is 4 px wider.
- Try 3 (rejected). Input = try 1:
  > Change only the rifle and the left hand. The rifle is shorter and points more down, toward the viewer: stock stays at his right shoulder (image left), the muzzle ends low at the centre of the body above the legs, not at the right side. His left hand (image right) is small and holds the handguard from below, elbow bent close to his side. Both hands smaller, normal size. Keep the grey rifle colours, black outline, head, helmet, legs.

  Result: almost the same as try 1. The face got pink pixels above the snout.

**South-west base frame.** Input: `A-clean/diagonal-walk-01.png` (the correct 3/4 view, no ready pose).

- Try 1 (rejected):
  > The pig soldier faces front-left (3/4 view). Give him a short assault rifle held at the ready: the stock at his right shoulder, both hands on the rifle (one on the grip, one under the handguard), the rifle points forward-left and a little down. The rifle is gun-metal grey with two lighter grey tones and a 1 px black outline, clearly visible against the dark camo body. Keep the same view, size, helmet, head, legs and palette.

  Result: a long, light rifle that points west (horizontal).
- Try 2 (rejected):
  > Pig soldier, 3/4 view facing front-left toward the viewer. He holds a SHORT compact rifle at the ready: stock at his right shoulder, rifle points diagonally down-left toward the viewer at 45 degrees, foreshortened, about 12 px long. Both small pink hands on the rifle, elbows bent close to the body. Rifle gun-metal grey, two lighter grey tones, 1 px black outline. Keep view, size, helmet, head, legs, palette.

  Result: the rifle points west. The body is correct.
- Try 3 (USED). Input = try 2:
  > Change only the rifle. Make it shorter (half the length) and tilt it so the muzzle points down-left, toward the bottom-left corner of the image, at 35 degrees below horizontal, as if aimed forward at the ground in front of him. The stock stays at his shoulder, both hands stay on the rifle. Keep the grey colours, black outline, body, head, helmet, legs.

  Result: the rifle points down-left (correct). It is not shorter (it goes to x 13). The front hand is not visible.

**Pixel fix (free).** `fix_r5.py` calculates the changes. `pixelart_workbench edit` (`patch_pixels`, all pixels guarded) applies them. The workbench output is pixel-identical to the local calculation (0 different pixels). The first workbench call had `"layer": 0` and failed with `Unknown layer` (no change). The correct value is `"layer": "image"`.

- South (57 px): the barrel is 3 px shorter (it now ends at the body edge, x 51) with a black end. The pink forearms become camo sleeves (`#2c251b`, `#4a3e2e`, `#786348`, 3 spots `#957d61` / `#3a3426`); the hands stay pink. Screen left: the sleeve is x 27-31, the hand x 32-35. Screen right: the sleeve (elbow) is y 48-49, the hand y 50-53. The rifle greys become the 2 new gun-metal tones: light `#a2a8ad`, mid `#6d737a`.
- South-west (50 px): the barrel is about 6 px shorter (erase x 13-18, black end at x 19). A new front hand (5 pink px and outline) under the handguard at x 24-27, y 55-57. The rifle greys become `#a2a8ad` and `#6d737a`.

**Character and walk.**

- `create_character`, mode `v3`, `reference_image_url` = `wb-south.png`, `direction_images` = {south-west: `wb-sw.png`}, `n_directions` 8, view low top-down, name `recruit-ready-r5`, id `c4923fe9-255e-4898-944d-d10c4c937a2d`. The south and south-west rotations are the 2 fixed frames as drawn. Description:
  > zombie pig infantryman, satire, top-down phone game. Olive camo helmet, plate carrier, camo uniform, pink snout, brown floppy ears. Ready pose: he always holds a short grey assault rifle at the ready, the stock at his right shoulder, both hands on the rifle, the rifle points forward and a little down, camo sleeves, hands of normal size.
- `animate_character`, mode `v3`, directions south and south-west (1 call, 2 jobs), `frame_count` 8, `keep_first_frame` false, name `ready-walk-r5`. `action_description`:
  > soldier walks forward at a steady pace in the ready pose: the rifle stock stays at his right shoulder, both hands stay on the rifle, the rifle keeps its angle and does not move. Only the legs step; the arms, rifle and head stay still. No muzzle flash.
- No tool refused a weapon prompt.

### 13.3 Cost

| Item | Calls | Generations |
| --- | --- | --- |
| `edit_image_pixen`, 80 x 80 (south 3, south-west 3) | 6 | 6 |
| `create_character` v3 + reference + 1 direction image, 80 x 80, 8 directions | 1 | 1 |
| `animate_character` v3, walk 8 frames, 80 x 80, south + south-west | 1 | 2 (1 a direction) |
| `pixelart_workbench edit` (1 failed, 2 good) | 3 | 0 |
| `get_balance` 2, `get_upload_url` 2, `wait_for_jobs` 6, `get_character` 1, character ZIP 1, `search_help` 1 | 13 | 0 |
| **Total round 5** | | **9** (balance 1959 -> 1950 of 2000) |

The budget was 15. 6 generations were not used. The cost of the fix itself was 6 (the pixen tries); the new character and the 2 walk clips were 3. The `create_character` receipt shows 1 generation with 2 directions given by us; the balance agrees.

### 13.4 Cleanup (`build_r5.py`, the method of `tools/clean_a.py`)

- 1 palette for the 16 frames: 121 colours before, 34 after. The 2 gun-metal greys and the darkest colour are fixed entries. The other 31 come from a weighted k-means. See `work/r5/palette.png`.
- 0 islands of 1-2 px. 143 single noise pixels replaced. 40 edge pixels darkened to close the outline.
- Size: south 35 px wide, 53-55 px high. South-west 37-40 px wide (the rifle), 50-54 px high. The round 4 south was 35 x 50-51. The new south is 2-3 px higher: pixen made the helmet top 2 px higher.

### 13.5 Defects left

1. **South rifle angle.** The rifle goes down-right across the body (low ready). It does not point straight at the viewer. Pixen did not draw a foreshortened rifle in 3 tries. If Yaroslav wants a rifle that points at the viewer, draw it by hand (round 3 method), but that rifle is short and reads less well at 1x.
2. **South frames 6-8.** The stock at the right shoulder (left of the screen) becomes a larger dark block, and the head moves up by 1-3 px. The lowest pixel changes from y 65 to y 67 (2 px).
3. **South face.** The eyes are not visible: the helmet shadow covers them (the same as round 4).
4. **South-west walk, frames 4-6.** The rifle is 2-3 px longer than in the base frame (the muzzle moves from x 19 to x 16). The lowest pixel changes from y 66 to y 64 (2 px).
5. **South-west front hand.** It is about 3 x 2 px of pink. At 1x it is a small dot under the handguard.
6. **Palette.** The round 5 palette (34 colours) is not the A-clean palette (31 colours). The camo, pink and outline colours are near, but not the same. If the game uses A-clean and ready2 frames together, make 1 palette for all.
7. **Muzzle point for the game flash** (measure per frame before use). South: about x 50-51, y 57-58 (the end of the barrel). South-west: about x 16-19, y 58-61.

### 13.6 Recommendation (round 5)

- `edit_image_pixen` (1 generation) is a good tool for pose fixes on 1 frame: it keeps the body, the palette and the outline. It does not follow exact angles or lengths. Do 2-3 tries, take the best, then fix the length and the colours with the workbench (free, exact).
- Give the fixed views to `create_character` v3 as the reference and as `direction_images`. Then v3 walk keeps the pose in both views (1 generation a view).
- For the other 6 directions: fix 1 frame for each with pixen (about 2-3 generations a direction), give them as `direction_images` (0.25 each), then animate (1 a view and animation). Estimate for 8 directions x 1 walk: about 25-30 generations.

## 14. Round 6 (2026-11-30): one pose at the shoulder

Decision from Yaroslav (option B, 2026-11-30): one pose. The pig holds the rifle at the right shoulder, the rifle points forward and a little down, both hands are on the rifle. Budget: at most 15 generations. Rules: do not create a new character from text; do not change the face, the helmet or the palette; the style base is A-clean; the approved south pose is round 4 (`ready/south-walk-*.png`, character `recruit-ready-r4`). Do not use round 5 frames.

### 14.1 Result

| Path | Content |
| --- | --- |
| `ready3/south-walk-01.png` ... `-08.png` | South walk, 8 frames, 1x, transparent, canvas 80 x 80. Round 4 walk with a new left arm and a gun-metal rifle. Cleaned (14.5) |
| `ready3/south-west-walk-01.png` ... `-08.png` | South-west walk, 8 frames, 1x, transparent, canvas 80 x 80. v3 walk from a hand-drawn key frame. Cleaned (14.5) |
| `ready3/south-walk.gif`, `ready3/south-west-walk.gif` | 3x, nearest neighbour, background `#6b7a4a`, 8 fps (125 ms a frame; GIF stores 120 or 130 ms) |
| `compare6.png` | 4x. Rows: round 4 south (approved), round 6 south, A-clean diagonal walk, round 6 south-west. 8 walk frames each |
| `work/r6/fix_south.py`, `apply_south.py`, `ops-south.json` | The south fix: the pixel design, the 8 frames, the workbench operations |
| `work/r6/south-key.png`, `work/r6/south/` | The fixed south frames before the cleanup |
| `work/r6/draw_sw.py`, `sw-key.png` | The hand-drawn south-west key frame (the start frame of the v3 walk) |
| `work/r6/dl/sw-00.png` ... `sw-08.png` | The v3 clip, not edited (frame 0 = the key frame) |
| `work/r6/fix_sw1.py`, `ops-sw1.json` | The fix of south-west frame 1 after the cleanup |
| `work/r6/build_r6.py`, `selfcheck.json` | The cleanup, the GIFs, `compare6.png` and the self-check. Run it from `docs/design/visual/pixellab-test/` |

Summary:

- South: the face, the helmet, the legs and the body bob are the round 4 pixels. Only the rifle and the left arm (the right of the screen) changed. The left arm is now short and bent: the upper arm goes down along the body, the elbow is at the hip, the forearm goes to the pink hand at the right side of the handguard. The rifle has 2 gun-metal greys (`#a2a8ad` light, `#6d737a` mid) and a black outline. The stock is at the right shoulder (the left of the screen). The rifle points at the viewer and a little down (foreshortened). The muzzle is at about x 31, y 55-58.
- South-west: the pig faces front-left (3/4 view), the same as the A-clean diagonal. The stock is at the right shoulder, under the snout. The rifle points forward-left and a little down (11-17 degrees below the horizontal), at chest height. It does not point at the ground. The right hand is on the grip, the left hand is under the handguard. The left arm is bent (elbow at the right side of the body). In the 8 walk frames only the legs step; the rifle and the arms stay in the pose.

### 14.2 Process

**South (0 generations).** Re-animation was not necessary. In the round 4 walk, the upper body does not change between frames; it only moves up and down 1-2 px (the bob). Thus I fixed frame 1 and moved the same pixel changes to frames 2-8 with the bob offset (0, -1, 0, +1, +2, +1, 0, -1 px).

1. `fix_south.py`: the new pixels for frame 1, drawn by hand on the round 4 frame. Erase the long straight arm (the "stick" from the right shoulder to the rifle). Draw a short upper arm (4 rows, camo sleeve `#977b62` / `#a58e78` / `#6b5343`), the elbow at the hip, a short forearm and a pink hand (`#e78f8b`, `#965e4b`, `#855849`, colours of the round 4 frame). Paint the rifle in the 2 new greys with a light top edge and a black muzzle end.
2. `pixelart_workbench inspect character:<recruit-ready-r4>:south:ready-walk` (the 8 round 4 frames), then `pixelart_workbench edit` with `patch_pixels` on frame 1: 94 pixels, all guarded, all matched. The workbench output is pixel-identical to the local result.
3. `apply_south.py`: the same changes on frames 2-8 with the bob offset (94-138 pixels a frame). Outside the changed area, 0-13 pixels a frame at the shoulder are different from frame 1 (small model changes); I did not touch them.

**South-west (1 generation).** I did not use pro mode. v3 kept the pose when the pose was already in the start frame (the same result as rounds 4 and 5).

1. `draw_sw.py`: the key frame, drawn by hand on `A-clean/diagonal-walk-01.png` (A-clean face, helmet, palette and 3/4 direction). Erase the old low rifle and the 2 walk arms. Draw: the near (left) arm, bent, from the shoulder down to the elbow and forward to the handguard; the rifle from the stock at (37, 47) to the muzzle at (20, 53), 2 gun-metal greys, black outline; the right hand on the grip and the left hand under the handguard (pink).
2. `get_upload_url`, upload of the key frame.
3. `animate_character`, mode `v3`, character `recruit-ready-r4` (no new character), direction `south-west`, `custom_start_frame_url` = the key frame, `frame_count` 8, `keep_first_frame` true, name `ready-walk-r6`, group `ece97ced-a1c5-4cd1-8aea-5dfb86974d7a`. `action_description`:

   > soldier walks forward at a steady pace in the ready pose: the rifle stock stays at his right shoulder, both hands stay on the rifle, the rifle points forward-left and a little down and does not move. Only the legs step; the arms, rifle and head stay still. No muzzle flash.

4. The clip has 9 frames: frame 0 is the key frame, frames 1-8 are the walk. I used frames 1-8 as the loop. Reason: the change from frame 8 back to frame 1 is smaller than from frame 7 back to the key frame, and all 8 frames then have the same model rendering.
5. No tool refused a weapon prompt.

### 14.3 Cost

| Item | Calls | Generations |
| --- | --- | --- |
| `animate_character` v3, walk 8 frames, 80 x 80, south-west, custom start frame | 1 | 1 |
| `pixelart_workbench` (`inspect` 2, `edit` 2 good, 1 failed: wrong `thread` value) | 5 | 0 |
| `get_balance` 2, `get_upload_url` 1, `wait_for_jobs` 1 | 4 | 0 |
| **Total round 6** | | **1** (balance 1950 -> 1949 of 2000) |

The budget was 15. 14 generations were not used. Cost per view and animation in this method: south 0 (a hand fix of an existing walk), south-west 1 (a hand-drawn key frame + 1 v3 walk).

Estimate for one full unit in this method (8 directions, 1 pose): about 3 hand-drawn key frames (the other diagonals and side views are mirrors or near copies), 5 v3 walks (south, south-west, west, north-west, north; east side = mirror) = about 5 generations, plus the hand work. Death and other animations are not in this estimate.

### 14.4 Defects and fixes

| Frame | Defect | Fix |
| --- | --- | --- |
| South, all 8 | Long straight left arm across the chest (round 4) | New short bent arm, by hand (14.2) |
| South, all 8 | Rifle is a dark bar on a dark body (round 4) | 2 gun-metal greys and a black outline |
| South-west walk frame 1 | After the cleanup, the rifle has no light top edge (only 3 light pixels; the other frames have 11-12). 1 mid-grey pixel on the helmet at (46, 43) | `fix_sw1.py`: the top mid-grey pixel of each rifle column x 24-35 -> light grey (8 px); the helmet pixel -> `#262017`. Applied with `pixelart_workbench edit` (`patch_pixels`, 9 px, all matched) on an upload of the cleaned frame. The workbench output is pixel-identical to the local result |

### 14.5 Cleanup (`build_r6.py`, the method of `tools/clean_a.py`)

- The palette is the A-clean palette (32 colours, `work/A-clean-palette.png`) plus the 2 gun-metal greys = 34 colours. I did not make a new palette. 52 colours before, 29 after (16 frames).
- Islands of 1-2 px: 0. Single noise pixels replaced: 74-98 a frame. The rifle greys and the pink hands are protected. Edge pixels darkened to close the outline: 1-11 a frame.

### 14.6 Self-check (all 16 frames, before the push)

Rules: R1 the face and the helmet are the approved ones (south: round 4; south-west: A-clean diagonal), no dark band under the helmet. R2 the stock is at the right shoulder. R3 the rifle points forward and a little down (south: toward the viewer, the muzzle above the legs; south-west: forward-left, 5-25 degrees below the horizontal), not at the ground, not held low. R4 both hands are on the rifle. R5 the rifle has the 2 gun-metal greys. R6 all colours are in the A-clean palette + 2 greys. R7 the size is the same as round 4 south (height 50-51 px, width 35 px; south-west within 4 px, the rifle makes it wider). R8 the walk: only the legs step, the rifle and arms stay in the pose.

Measured values: `work/r6/selfcheck.json`. R1, R4 and R8 are also visual checks at 4x (`compare6.png`).

| Frame | H x W (px) | Ground y | Muzzle (x, y) | Angle | Greys (light, mid) | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| south-walk-01 | 51 x 35 | 66 | 31, 56 | toward viewer | 10, 16 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-walk-02 | 51 x 35 | 65 | 31, 55 | toward viewer | 10, 16 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-walk-03 | 51 x 35 | 66 | 31, 56 | toward viewer | 10, 16 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-walk-04 | 51 x 35 | 67 | 31, 57 | toward viewer | 10, 16 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-walk-05 | 50 x 35 | 67 | 31, 58 | toward viewer | 10, 16 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-walk-06 | 50 x 35 | 66 | 31, 57 | toward viewer | 10, 16 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-walk-07 | 50 x 35 | 65 | 31, 56 | toward viewer | 10, 16 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-walk-08 | 51 x 35 | 65 | 31, 55 | toward viewer | 10, 16 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-west-walk-01 | 52 x 37 | 65 | 20, 51 | 11.6 | 11, 6 | pass | pass | pass | pass | pass (after fix) | pass | pass | pass |
| south-west-walk-02 | 52 x 39 | 64 | 19, 51 | 16.6 | 12, 18 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-west-walk-03 | 51 x 39 | 64 | 19, 51 | 16.6 | 12, 18 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-west-walk-04 | 50 x 38 | 64 | 19, 52 | 17.0 | 12, 17 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-west-walk-05 | 51 x 38 | 64 | 19, 51 | 17.0 | 12, 17 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-west-walk-06 | 53 x 38 | 65 | 19, 50 | 17.0 | 12, 17 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-west-walk-07 | 54 x 37 | 66 | 20, 50 | 17.0 | 12, 17 | pass | pass | pass | pass | pass | pass | pass | pass |
| south-west-walk-08 | 54 x 36 | 66 | 21, 50 | 17.0 | 12, 17 | pass | pass | pass | pass | pass | pass | pass | pass |

Angle = the angle of a line fitted through all rifle-grey pixels, degrees below the horizontal toward the muzzle.

Notes on R1: in the south view, the head pixels are the round 4 pixels after the palette snap (0 different pixels in frame 1; 14-72 pixels in frames 2-8 are the round 4 model changes, not new changes). In the south-west view, v3 draws the head again in each frame: 40-430 pixels are different from the key frame, but the shapes, the colours and the eye are the same at 4x. No dark band under the helmet in any frame.

### 14.7 What still looks wrong

1. **South-west body width.** I erased the old walk arm on the right of the body. The torso edge at the right is now a straight vertical line (x 46-47). The body looks a little thinner than the A-clean diagonal.
2. **South-west support hand.** v3 moves the left hand 1-2 px along the handguard between frames. It always stays on the rifle.
3. **Ground point.** South: y 65-67 (2 px, the same as round 4). South-west: y 64-66 (2 px).
4. **South forearm.** The forearm still crosses the body to the handguard (about 9 px). It is bent and short at the elbow, but at 1x it can still look like a horizontal bar on the belly.
5. **South grip hand.** The right hand on the grip is 1 pink pixel under the stock. At 1x it is hard to see.
6. **Muzzle point for the game flash** (measure per frame before use): south about x 31, y 55-58; south-west about x 19-21, y 50-52 (`selfcheck.json`, field `muzzle`).

### 14.8 Recommendation (round 6)

- The method works: draw 1 key frame by hand in the A-clean style (free), then v3 walk from that frame on the existing character (1 generation a direction, `keep_first_frame` true). v3 keeps the pose when the pose is in the start frame. Pro mode was not necessary.
- If a walk already exists and only the upper body is wrong, fix 1 frame and move the same pixel changes with the body bob to the other frames (0 generations).
- Next: Yaroslav approves `compare6.png`. Then the same method for west, north-west and north (3 key frames, 3 generations).
