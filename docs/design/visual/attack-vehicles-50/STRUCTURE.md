# Attacker vehicles at 50°

**All 204 outline checks pass.** The lowest IoU is 0.87862 for frame 3 of the diagonal motorbike. The limit is 0.85.

[Lineup at 2×](lineup-phone.png) · [Lineup at 4×](lineup.png) · [All 3 views](lineup-views.png) · [Movement](move.gif) · [Turret rotation](turret.gif) · [All results](results.csv)

![The approved recruit and 11 attackers in the southwest view](lineup-phone.png)

The 2× preview shows the pixel size. It does not measure the size on a physical phone. The recruit keeps the [approved pose](../attack-infantry/recruit/diagonal.png).

## Read the results

The 3 direction columns give the IoU for the hull or aircraft body alone in frame 0. The last column includes all applicable checks. Select a unit for its prompts, source files, time, cost and results.

| Unit | Size (px) | fps | Contact row | Flight height (px) | South | Southwest | West | Minimum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [`old_tank`](old_tank/README.md) | 224 | 8 | 159 | — | 0.97792 | 0.97103 | 0.97426 | 0.90160 |
| [`buggy`](buggy/README.md) | 120 | 12 | 94 | — | 0.92468 | 0.93499 | 0.93039 | 0.90981 |
| [`modern_tank`](modern_tank/README.md) | 240 | 8 | 173 | — | 0.98372 | 0.96710 | 0.96446 | 0.88723 |
| [`ifv`](ifv/README.md) | 176 | 8 | 140 | — | 0.97700 | 0.96669 | 0.97976 | 0.90625 |
| [`mrap`](mrap/README.md) | 144 | 12 | 116 | — | 0.96868 | 0.96667 | 0.97593 | 0.95295 |
| [`motorbike`](motorbike/README.md) | 96 | 12 | 76 | — | 0.94233 | 0.89856 | 0.90832 | 0.87862 |
| [`van`](van/README.md) | 128 | 12 | 103 | — | 0.97096 | 0.97734 | 0.98395 | 0.95603 |
| [`recon_uav`](recon_uav/README.md) | 96 | 16 | — | 34 | 0.96594 | 0.95905 | 0.95303 | 0.94844 |
| [`fpv`](fpv/README.md) | 72 | 16 | — | 20 | 0.91724 | 0.95184 | 0.96132 | 0.91724 |
| [`one_way_drone`](one_way_drone/README.md) | 112 | 16 | — | 26 | 0.99095 | 0.98182 | 0.98904 | 0.98000 |
| [`helicopter`](helicopter/README.md) | 336 | 16 | — | 46 | 0.95614 | 0.91834 | 0.93716 | 0.91834 |

The [check](check.cjs) reads the saved sprites. It divides the number of pixels common to both shapes by the number in either shape. It uses all opaque pixels. A score below 0.85 stops the check.

- The 7 ground units have 84 hull checks. The hull includes all visible crew members and loose parts.
- The 3 turrets have 24 checks. The check also compares 36 complete poses with the turret in the direction of travel.
- The 4 aircraft have 12 body checks and 48 checks with blades. Each frame has a guide with the blades at the applicable angle.
- The ground units use the same guide for all 4 frames. The check includes the vertical movement in the score.

In [results.csv](results.csv), a ground view without a number means frame 0. The suffix `_full` includes the turret. For aircraft, a view without a number means the body alone. Numbers 0 to 3 identify the complete aircraft frames.

All 132 movement frames match their layers. All 288 turret placements fit the canvas. The check also verifies the palette, alpha, frame sizes, movement, contact rows and shadows. I checked the 32 GIF frames against the game files. A second export from the saved drawings gave the same files.

## Use the game files

Read `meta.json` in the unit folder. The first pixel centre is (0, 0) at the upper left. X increases to the right. Y increases down. All offsets use pixels.

| File | Contents |
| --- | --- |
| `unit_<id>_<view>_move.png` | 4 square frames in 1 horizontal row. The ground strip excludes the turret. The aircraft strip includes the blades. |
| `unit_<id>_turret_<dir>.png` | 1 complete turret on a square canvas. Each direction uses the same pivot. |
| `unit_<id>_shadow.png` | 1 soft shadow for all views of the aircraft |
| `layers/<view>/pose.png` | Complete frame 0 for comparison |
| `layers/<view>/<part>.png` | 4 frames for 1 part. See `layers` in `meta.json` for the order. |
| `layers/turret_<dir>/` | Separate `base.png` and `hatch.png` for that direction |
| `guide/` | Camera settings, projected points, masks and the input sheet |
| `source/` | Model, drawing, prompt and pixel corrections |

1. Select `straight` for south, `diagonal` for southwest or `side` for west.
2. Select a frame from 0 to 3 at the specified `fps`.
3. Read a square of side `frame_size` at x = `frame_size × frame`, y = 0.
4. Use point sampling to keep the pixel edges sharp.
5. For east or southeast, mirror the west or southwest frame horizontally.
6. For a mirrored frame, set the pivot x coordinate to `frame_size − 1 − x`.
7. For an aircraft, draw the shadow behind the frame at offset (0, `flight_height_px`).
8. For a ground unit, align the lowest tyre or track with `ground_contact_row`.

The layer strips already include the movement. Use these strips in place of the complete strip to remove a part. The loose parts show the visible areas of each item. Hidden surfaces have simple shading for a short destruction effect. The buggy has 2 crew layers. The motorbike has 1 rider. The other crews stay inside.

### Place a turret

Only `old_tank`, `modern_tank` and `ifv` have turrets. The patrol car has a closed hatch. The pivot for a unit without a turret gives the projected model origin.

1. Select the world direction from `n`, `ne`, `e`, `se`, `s`, `sw`, `w` or `nw`.
2. Keep the turret in that direction when you mirror the hull.
3. Read `hull_pivot[view]` for the selected hull.
4. Add `body_y[frame]` to the y coordinate.
5. Subtract `turret_pivot` from the result.
6. Draw the turret at this offset from the upper left corner of the hull frame.

The [turn preview](turret.gif) shows each direction on all 3 hull views. Each direction lasts 260 ms.

## Make the next vehicle

The [guide tools](../../../../tools/art/guide/README.md) supply the camera and triangle renderer. The [local script](guides.py) keeps the hull origin and moves the contact row to the lowest visible pixel. The camera looks down from 50° above the ground. Yaw changes the direction. Each view keeps the same model scale.

Use the camera test scale of 108 px for the 6.5 m tank hull as a reference. The other models use pixel dimensions for the game. The small drones and pig heads have extra size for visibility. The drawings do not specify physical dimensions.

1. Make a folder with the new unit ID.
2. Copy the nearest example of `source/model.py` and `source/layout.json` to the new folder.
3. Set the hull shape, contact row and pivot in the model.
4. For a turret, put the rotation centre at the model origin of the turret.
5. For an aircraft, give each rotor a centre and a plane of rotation.
6. Run `python -B guides.py <id>` from this folder.
7. Give `guide/sheet.png` to the built-in OpenAI image tool as input 1.
8. Give the [M4 reference](../attack-vehicles/lineup-phone.png) as input 2.
9. Adapt the [van prompt](van/source/prompt.txt) or [tank prompt](old_tank/source/prompt.txt).
10. Save the transparent drawing as `source/redraw.png`.
11. Save the exact prompt in `source/prompt.txt`.
12. Run `node art.cjs <id> find` to find the source rectangles.
13. Enter the rectangles in `crops` in the order of the views in `guide/camera.json`.
14. Run `node art.cjs <id> fit` to adjust the sampling grid.
15. Check the visible top surfaces, faces, outlines and equipment against the guide and the recruit.
16. Remove all text, symbols, flags and country marks from the sprites.
17. Set the loose parts, wheels, frame rate and applicable animation settings in `source/layout.json`.
18. Run `node export.cjs <id>`.
19. Run `node check.cjs <id>`.
20. Correct the drawing if a view fails.
21. Record the results, prompt, output ID, time and cost in the unit README.
22. Add the unit to the layout in [preview.cjs](preview.cjs).
23. Make the previews again.

Each crop gives the left column, top row, width and height in source pixels. The [fit script](fit.cjs) adjusts a few horizontal and vertical sample positions to improve the outline. The [pixel tool](art.cjs) reads the drawing at these positions. It does not copy the mask onto the drawing. The fit uses the guide, so the IoU measures the final fit. It cannot prove the camera angle by itself.

The `edits` rows give x, y and consecutive palette indices from the guide bounds. The index −1 clears a pixel. The `parts` coordinates start at the upper left of the visible drawing. A list of 4 numbers gives the centre and 2 radii of an ellipse. Longer lists give the corners of a polygon. Hatch coordinates start at the turret pivot.

## Rebuild this set

Use Python 3.11 and Node.js 24. Run these commands from this folder. The commands replace the generated files. They keep the saved M4 drawings and pixel settings.

```powershell
python -m pip install numpy Pillow trimesh
npm.cmd install --prefix "$env:TEMP/treeline50" pngjs@7 gifenc
$env:NODE_PATH = "$env:TEMP/treeline50/node_modules"
$units = Get-ChildItem -Directory | Where-Object { Test-Path "$($_.Name)/source/model.py" } | Select-Object -ExpandProperty Name
python -B guides.py $units
foreach ($id in $units) { node export.cjs $id }
node check.cjs
node preview.cjs
```

The [export script](export.cjs) makes the movement strips and separate layers. The [flight script](flight.cjs) draws the moving blades from the projected points. The built-in tool drew 12 source images. It gives no seed or model version. The extra cost was $0. I used no PixelLab, fal or Meshy jobs.

All game sprites use the [48 infantry colours](../attack-infantry/palette.png). I added 0 vehicle colours. Only the shadows use partial alpha. The previews use separate colours for the field and labels. See the [art record](../../../licenses/attack-vehicles-50.md). I did not run Unity.
