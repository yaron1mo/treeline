# How to make an attacker vehicle

Use the [50° procedure](../attack-vehicles-50/STRUCTURE.md) for new vehicles. This page describes the earlier 2-unit test.

![Tank and buggy with the M4 recruit at 2×](lineup-phone.png)

[Full size at 4×](lineup.png) · [Movement at 4×](move.gif) · [Turret at 4×](turret.gif)

The first column shows the approved recruit. The other columns show the south, southwest and west views. Each vehicle uses the [48 infantry colours](../attack-infantry/palette.png). I added 0 colours. Only the previews use the ground colour `#938E7A`.

## Scale

The recruit measures 36 px across the outline in both views. The table gives the width of the vehicle with its wheels and cargo. It excludes the turret. The first pixel is (0, 0) at the upper left.

| Unit | Canvas | Contact row | South | Southwest | West | Width in recruits |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [Old tank](old_tank/README.md) | 176 × 176 px | 136 | 90 px | 108 px | 108 px | 2.5 to 3 |
| [Buggy](buggy/README.md) | 112 × 112 px | 93 | 60 px | 72 px | 72 px | 1.67 to 2 |

The tank canvas gives the turret space to turn. One pixel has the same size on each vehicle and the recruit. The 2× preview shows the pixel scale. It does not measure the size on a physical phone.

## Draw the next vehicle

1. **Manual.** Select the [M4 pair](../attack-infantry/recruit/source/reference.png) as the style reference.
2. **Manual.** Check the vehicle type and view angles on the old sprites.
3. **Manual.** Select the width in multiples of the recruit width.
4. **Manual.** Adapt the [hull prompt](old_tank/source/hull.txt) or the [buggy prompt](buggy/source/buggy.txt).
5. **Image tool.** Draw 3 views on 1 transparent sheet.
6. **Manual.** Check the view order and the top surfaces at about 40° above the ground.
7. **Manual.** Check each view for letters, symbols, flags and country marks.
8. **Image tool.** Draw the same vehicle without the crew or loose parts.
9. **Image tool.** Draw a separate [turret sheet](old_tank/source/turret.txt) if the vehicle has a turret.
10. **Manual.** Save the source sheets and exact prompts in `source/`.
11. **Manual.** Record the inputs, output IDs, time and cost in `README.md`.

I used the old Treeline sprites only to check the vehicle types. The files have the prefixes `demo_old_tank_` and `demo_buggy_` in `Assets/Resources/Art/Units/`. The image tool drew the bodies. I used no 3D renders or sprite stacking.

## Prepare the pixels

1. **Manual.** Mark the outline of each view on the source sheet.
2. **Pixel editor.** Take the centre sample from each group of pixels at the target size.
3. **Pixel editor.** Match each sample to the nearest infantry colour for that material.
4. **Manual.** Keep the outer line 1 px wide.
5. **Manual.** Set alpha to 255 for visible pixels and 0 for all other pixels.
6. **Manual.** Compare the helmets, faces, metal and cloth with the recruit at 2×.
7. **Manual.** Correct the small highlights and the outlines at 1 px intervals.
8. **Manual.** Align the lowest track or tyre with the contact row.
9. **Manual.** Trace the loose parts and crew onto separate layers.
10. **Manual.** Fill the areas behind these layers from the empty vehicle sheet.
11. **Manual.** Inspect the hull with the crew and cargo off.
12. **Manual.** Place the turret pivot at the centre of the recess in each hull view.
13. **Manual.** Check all 8 directions on each hull.
14. **Pixel editor.** Export each layer on the full square canvas without smoothing.

I used Node.js with `pngjs` to sample the drawings, apply the palette and export the pixel corrections. The final layers contain the manual corrections. The original sheets alone cannot reproduce those corrections.

### Sample areas for this test

Each area gives x, y, width and height in source pixels. The last 2 numbers give the size before placement on the canvas.

| Source | View | Source area | Sample size |
| --- | --- | --- | --- |
| [Hull](old_tank/source/hull.png) | South | 81, 90, 466, 549 | 90 × 94 px |
| Hull | Southwest | 637, 81, 723, 590 | 108 × 89 px |
| Hull | West | 1412, 217, 693, 379 | 108 × 63 px |
| [Buggy](buggy/source/buggy.png) | South | 61, 61, 487, 614 | 60 × 70 px |
| Buggy | Southwest | 653, 64, 705, 635 | 72 × 65 px |
| Buggy | West | 1439, 148, 673, 528 | 72 × 57 px |

I moved the sample areas to align the empty drawings. The offsets for the bare hull are (−1, 1), (1, 1) and (7, 1) px. The offsets for the empty buggy are (1, 0), (1, 0) and (3, 0) px. The order follows the table.

## Files and movement

| File in the unit folder | Contents |
| --- | --- |
| `<view>.png` | Full pose for `straight`, `diagonal` or `side` |
| `layers/<view>/<part>.png` | One part in the full pose |
| `turret/<direction>.png` | Tank turret at its common pivot |
| `turret/layers/<direction>/` | Separate tank turret base and hatch |
| `move/unit_<id>_<view>_move.png` | 4 full frames in 1 horizontal row |
| `move/layers/<view>/<part>.png` | 4 frames for a part that changes shape or colour |
| `move/offsets.json` | Size, contact row, times, layer order, offsets and applicable pivots |

1. Copy the full pose to frame 0.
2. Move the track links or tyre pattern in the direction of rotation.
3. Move a light spot around each visible wheel hub.
4. Keep the lowest track or tyre on the contact row.
5. Move the upper body by 0, −1, 0 and 1 px in frames 0 to 3.
6. Check the joins above the wheels in each frame.
7. Check the change from frame 3 to frame 0.
8. Save the strips and the offsets.

I left out exhaust to keep the outlines clear. The tank loop takes 560 ms. The buggy loop takes 280 ms. The movement preview shows 1 tank loop and 2 buggy loops. I used `gifenc` for the previews.

### Assemble a frame from the layers

1. Open the [tank offsets](old_tank/move/offsets.json) or [buggy offsets](buggy/move/offsets.json).
2. Select the view and a frame number from 0 to 3.
3. Read the parts in `layers` order.
4. For each part in `animated`, read a square from its strip at x = `size × frame`, y = 0.
5. Put each square at (0, 0).
6. For each other part, put the original layer at (0, `body_y[frame]`).
7. Use the [turret offsets](old_tank/README.md#fit-the-turret) to change the turret direction.
8. Show the frame for `duration_ms[frame]` milliseconds.

For the east views, mirror the hull and its attachments from left to right. The pivot uses the boundary between pixels. Its new x value is `size − x`. Select the turret by world direction after you mirror the hull.

## Check the files

1. Install Pillow for Python 3.10 or later.
2. Run `python -B check.py` from this folder.
3. Compare the [2× lineup](lineup-phone.png) with the [4× lineup](lineup.png).
4. Inspect the [movement](move.gif) and the [turn](turret.gif).

The [script](check.py) reads the saved files. It checks colours, alpha, sizes, ground contact, wheel movement and frame times. It checks all 96 turret placements for clipping. It compares all pixels of the 6 poses, 24 movement frames, 8 turrets and 4 previews. The test found 0 different pixels.

## Time and cost

| Unit | Main manual work | Estimated time | Sheets | Extra cost |
| --- | --- | ---: | ---: | ---: |
| Tank | Align the turret and separate the hatch, tyre and roll | 7 min | 3 | $0 |
| Buggy | Correct the faces and separate the crew, tyres and roll | 5 min | 2 | $0 |

The estimates include a share of the common art work. They exclude the final checks, documentation and commits. The built-in OpenAI image tool gives no seed or model version. I used 0 PixelLab generations, 0 fal jobs and 0 Meshy jobs. See the [licence record](../../../licenses/attack-vehicles.md).
