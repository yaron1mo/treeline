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
