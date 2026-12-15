# How to make an infantry attacker

Use the normal [M4 pair](recruit/source/reference.png) as the base. The letter B in the blind test means M4. Do not use the alternate face in the M4 subfolder `B`.

For the [armoured recruit](armoured_recruit/README.md), use its [previous drawings](armoured_recruit/source/normal-size/) to check the face, camera tilt and head direction. Draw the larger body at 1×.

## Files for 1 unit

| File | Contents |
| --- | --- |
| `straight.png` | Full sprite facing south |
| `diagonal.png` | Full sprite facing southwest |
| `layers/<view>/body.png` | Bare head, ears, clothes and hands |
| `layers/<view>/weapon.png` | Visible part of the handheld item |
| `layers/<view>/headgear.png` | Helmet or cap with its attachments |
| `headgear-loose.png` | Separate drawing of the empty helmet or cap |
| `source/` | Inputs, original outputs and prompts |
| `README.md` | Input order, output IDs, cost and time |

The origin is the upper left corner. Row 0 is the first row. Use the same canvas for each layer and the full sprite. Keep the aerial of the commander on the body.

| Unit | Canvas | Lowest sole | Walk strip | GIF at 4× |
| --- | --- | --- | --- | --- |
| [Armoured recruit](armoured_recruit/meta.json) | 112 × 112 px | Row 104 | 896 × 112 px | 448 × 448 px |
| Other 4 units | 80 × 80 px | Row 74 | 640 × 80 px | 320 × 320 px |

## Procedure

1. **Manual.** Select the kit reference for the new unit.
2. **Manual.** Give the image tool the approved pair first.
3. **Manual.** Add the kit reference as the second input.
4. **Manual.** Adapt the [regular prompt](regular/source/redraw.txt) for the new kit.
5. **Image tool.** Draw both views together on a transparent sheet.
6. **Manual.** Compare both views with the recruit at 2×.
7. **Image tool.** Make the [bare pair](regular/source/bare.txt) from the selected sheet.
8. **Manual.** Mark the limits of each figure on both sheets.
9. **Pixel editor.** Sample the centre of each pixel group at the final size.
10. **Manual.** Align the lowest sole with the row in the table.
11. **Manual.** Apply the shared palette to both views.
12. **Manual.** Correct the eyes, snout, tusk, gloves and small highlights at 1 px intervals.
13. **Manual.** Copy the visible kit to the 2 upper layers.
14. **Manual.** Keep the fingers on the body layer.
15. **Manual.** Fill the areas behind the kit with pixels from the bare pair.
16. **Manual.** Check the ears, hands and scalp with the 2 upper layers hidden.
17. **Image tool.** Draw the loose item from the front layer with the [loose item prompt](recruit/source/loose.txt).
18. **Manual.** Centre the loose item on a transparent canvas.
19. **Manual.** Save the exact prompts, input order, output IDs and original images.
20. **Manual.** Add the unit to the preview and the check script.
21. **Script.** Check the files as specified below.

The image tool draws the bodies. The pixel work uses samples from those drawings. I used Node.js and `pngjs` for sampling, colour selection, manual pixel corrections and export. The final PNG layers contain the corrections. The source sheets alone cannot reproduce those corrections.

## Sample areas for this set

Coordinates start at the upper left corner of the source sheet. Each entry gives x, y, width and height in px. Use the same area for the bare pair. The final size includes the outline.

| Source | Straight area | Final size | Diagonal area | Final size |
| --- | --- | --- | --- | --- |
| `regular/source/redraw.png` | 181, 271, 441, 652 | 36 × 54 | 949, 272, 427, 651 | 36 × 53 |
| `special_forces/source/redraw.png` | 173, 266, 447, 667 | 36 × 54 | 952, 275, 438, 658 | 36 × 53 |
| [Old armoured recruit](armoured_recruit/source/old/README.md) | 86, 45, 748, 830 | 50 × 54 | 994, 54, 720, 829 | 48 × 54 |
| [Previous armoured recruit](armoured_recruit/source/normal-size/) | Draw at 1× | 50 × 54 | Draw at 1× | 48 × 53 |
| [Large armoured recruit](armoured_recruit/README.md) | Draw at 1× | 84 × 79 | Draw at 1× | 82 × 78 |
| `commander/source/redraw.png` | 165, 211, 425, 724 | 35 × 59 | 964, 248, 405, 690 | 34 × 57 |

The commander sizes in this table apply before the manual extension of the aerial. The recruit uses the original layers at 1×. The armoured recruit has its own face and grey helmet.

## Shared palette

![48 colours](palette.png)

Each square in `palette.png` measures 16 × 16 px. The file has 8 columns and 6 rows. Transparency uses alpha 0. Each visible pixel uses alpha 255.

| Row from the top | Use |
| --- | --- |
| 1 | Near-black outline, shadows, leather and tan cloth |
| 2 | Olive cloth, helmet and warm highlights |
| 3 | Ears, snout, hands and light on the face |
| 4 | Canvas, pouches, bone and pale highlights |
| 5 | Dark metal, armour and grey hair |
| 6 | Brass in columns 1 to 4 and green glass in columns 5 to 8 |

1. Read the centre colour of each square.
2. Select the colours for each material.
3. Match each sample to the nearest colour for that material.
4. Use the same selections for both views.
5. Check the lit surface, shadow and brightest point of each material across the pair.
6. Keep the outer line 1 px wide.
7. Save the PNG without smoothing.

The original recruit already uses many of the same colours in both views. The diagonal helmet has more brown in the shadow. Its brightest reflection also has a different colour. I matched these areas to the straight helmet. I also matched the snout, ear and metal highlights. The check compares both transparency masks with M4.

## Check the result

1. Install Pillow for Python 3.10 or later.
2. Run `python check.py` from this folder.
3. Inspect the [phone preview](lineup-phone.png) at its original size.

The script reads the files without changing them. For each view, it puts the body, weapon and headgear at (0, 0), in that order. It compares each pixel with the full sprite. It also checks the palette, canvas, transparency and sole position.

The previews use a ground colour of `#938E7A`. This colour occurs only in the previews. The script checks each preview pixel against the correct sprite at 2× or 4×. The result for each comparison is 0 different pixels.

## Time and cost

These estimates divide about 15 min of art work between the 5 units. The image jobs ran together. The estimates exclude the final documentation and commits. A single unit can take longer if the image jobs run in sequence.

| Unit | Estimated time | New sheets for the unit | Extra cost |
| --- | --- | --- | --- |
| `recruit` | 2 min | 0 | $0 |
| `regular` | 3 min | 2 | $0 |
| `special_forces` | 3 min | 2 | $0 |
| `armoured_recruit` | 4 min | 3 | $0 |
| `commander` | 3 min | 2 | $0 |

The 10th sheet contains all 5 loose items. The [recruit record](recruit/README.md) includes its prompt and output ID. The built-in OpenAI image tool gives no seed or model version. I used no PixelLab, fal or Meshy jobs for this set.

## Walk cycles

Each unit has a `walk/` folder. Use `straight` for the south view. Use `diagonal` for the southwest view.

| File in `walk/` | Contents |
| --- | --- |
| `unit_<id>_<view>_walk.png` | 8 full frames in 1 row on a transparent strip |
| `layers/<view>/body.png` | 8 body frames on a strip of the same size |
| `offsets.json` | Frame times for both views and 2 offsets for each frame in each view |
| `<view>.gif` | Preview at 4× on ground colour `#938E7A` |

### How to assemble a frame

The origin of each frame is the upper left corner. Offsets give [x, y] in whole pixels from the original layer position. Positive x moves right. Positive y moves down. Each frame has its own offsets.

1. Select the view in [`offsets.json`](recruit/walk/offsets.json).
2. Select a frame number from 0 to 7.
3. Read 1 square from the body strip at x = frame width × frame number, y = 0. The frame width is the strip height.
4. Put the body at (0, 0).
5. Put the original `<id>/layers/<view>/weapon.png` at the `weapon` offset.
6. Put the original `<id>/layers/<view>/headgear.png` at the `headgear` offset.
7. Show the frame for `duration_ms[frame]` milliseconds.
8. Go to frame 0 after frame 7.

For example, frame 3 of the straight `regular` walk starts at x = 240 px. Its weapon offset is [0, −1]. Its headgear offset is [1, −2]. The frame lasts 90 ms.

Use the canvas size of the unit for replacement gear. Align the new item with the hands or head in frame 0. Check the fit in all 8 frames.

### Source and method

I used the old Treeline strip `unit_recruit_straight_walk.png` to check the format and the steps. I gave the built-in OpenAI image tool the [M4 pair](recruit/source/reference.png) and [1 prompt](recruit/source/walk-study.txt). The [study](recruit/source/walk-study.png) has output ID `exec-00c6e63e-829d-4c68-9fb3-ead149c3a665`.

The study changed small details of the kit. I used it only to check the knee and boot positions. I used the approved layers for all 5 units. I gave no other prompts for the walks.

1. Copy the approved body to frame 0.
2. Mark the edges of the head, arms and clothing on the body layer.
3. Trace the boots and knees from the approved drawings.
4. Draw the intermediate leg positions with the shared palette.
5. Move the head and the upper body in whole pixels.
6. Move the hands with the weapon.
7. Keep the lowest sole on row 104 for the armoured recruit and row 74 for the other units.
8. Check the outline where the arms and legs meet the body.
9. Check the step from frame 7 to frame 0.
10. Save the body strip and the offsets for each view.

I used Node.js with `pngjs` to place the pixel drawings and export the strips. I used `gifenc` for the previews. The body strips contain the manual changes. The offsets and the original gear complete the frames.

### Manual work, time and cost

I estimate 12 min for the art and export. The estimates include a share of the common work. They exclude the final checks, documentation and commits. I used 0 PixelLab generations, 0 fal jobs and 0 Meshy jobs.

| Unit | Manual steps for both views | Time | Extra cost |
| --- | --- | --- | --- |
| [`recruit`](recruit/walk/offsets.json) | Set unequal times for the steps. Move the helmet after the shoulders. Correct the ear outline. | 3 min | $0 |
| [`regular`](regular/walk/offsets.json) | Set equal times. Keep the steps equal on both sides. Check the pouches above each knee. | 2 min | $0 |
| [`special_forces`](special_forces/walk/offsets.json) | Lower the head between steps. Keep the hands high. Extend the diagonal step. | 2 min | $0 |
| [Previous `armoured_recruit`](armoured_recruit/source/normal-size/walk/offsets.json) | Move the weight over each boot. Hold each contact for 210 ms. Check the soles below the vest. | 3 min | $0 |
| [`commander`](commander/walk/offsets.json) | Move each arm opposite its leg. Close the sleeve gaps. Keep the aerial upright. | 2 min | $0 |

The time estimates above apply to the first set. The large armoured recruit holds each landing for 300 ms. See the [new record](armoured_recruit/README.md) and [frame times](armoured_recruit/walk/offsets.json).

### Walk checks

1. Run `python -B check.py` from this folder to check the ready poses.
2. Run `python -B check_walk.py` to check the walks.
3. Run `python -B armoured_recruit/check_head.py` to check the helmet depth, face, walk and shared pixels.
4. Compare the [2× preview](walk-lineup-phone.gif) with the [4× preview](walk-lineup.gif).

The walk check compares frame 0 with each approved pose. It checks the palette, transparency, face colours, sole position and 8 different frames per strip. It assembles all 80 frames from the body strips and the original gear. It compares all 12 GIFs with the full frames and their times.

All 80 stacks and 12 previews have 0 different pixels. The 2 lineups repeat after 3600 ms. Each unit keeps its own frame times.
