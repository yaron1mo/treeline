# Orthographic guides

Use [render.py](render.py) to make all the guides with 1 command. The renderer uses the CPU. It needs no graphics driver, Unity, Blender or paid service.

## Make the guides

1. Open a terminal in the root of the repository.
2. Install the Python packages in your local Python environment.

```powershell
python -m pip install numpy Pillow trimesh
```

3. Run this command.

```powershell
python tools/art/guide/render.py
```

The test used Python 3.11.9, NumPy 1.24.3, Pillow 9.5.0 and trimesh 5.2.5. The default command writes 15 sets in [camera-test](../../../docs/design/visual/camera-test/README.md). Each set contains a flat image, a binary mask and a JSON file.

Use a separate output folder for a new test. For example, this command makes 32 sets.

```powershell
python tools/art/guide/render.py --angles 35 45 55 65 --yaws 0 30 45 90 --out "$env:TEMP/treeline-angles"
```

## Use another mesh

1. Use a static GLB or OBJ file.
2. Set the axes in the model. X points right. Y points south. Z points up.
3. Put a JSON file next to the mesh. Use the same units for the mesh and its points.

```json
{
  "name": "crate",
  "mesh": "crate.obj",
  "size": 80,
  "row": 70,
  "scale": 20,
  "yaws": [0, 45, 90],
  "points": {
    "ground_contact": [0, 0, 0],
    "top": [0, 0, 1]
  }
}
```

4. Give the path to the JSON file.

```powershell
python tools/art/guide/render.py --spec crate.json --angles 40 50 60 --out "$env:TEMP/treeline-crate"
```

| Input | Meaning |
| --- | --- |
| `size` | Width and height of the square canvas in px |
| `row` | Target row for the nearest vertex on the lowest plane |
| `scale` | Pixels per model unit before projection |
| `yaws` | Rotation in degrees from south towards west. The command option replaces this list. |
| `points` | Named positions in the model after the node transforms |

The renderer centres the projected width. It moves the image vertically if a raised part extends past the canvas. It stops if the mesh cannot fit. It never changes the scale to fit a view.

The camera uses degrees above the ground. At 0° it looks along the ground. At 90° it looks down. The names for yaw 0°, 45° and 90° are `straight`, `diagonal` and `side`. Other angles use the prefix `yaw`.

The renderer projects the triangles onto the image. It samples each pixel centre. A depth buffer keeps the nearest surface. Each face has 1 shade. The mask contains 255 for the mesh and 0 for the background.

The JSON output gives the screen coordinates of each point, including hidden points. The centre of the first pixel is (0, 0). X increases to the right. Y increases down. Keep the fractional coordinates until you place the sprite.

## Check a new drawing

1. Save each drawing as a transparent PNG on the guide canvas.
2. Use the [M4 palette](../../../docs/design/visual/attack-infantry/palette.png).
3. Put the PNG next to the `guides` folder. Use the same file name as the flat image.
4. Select a vertical line that crosses both surfaces without a gap.
5. Record the column and the first row of the lower surface in each image.

For example, the 3 values below give the column, the guide row and the drawing row. The numbers are examples for a new unit.

```json
{
  "40/crate_straight": [40, 45, 46],
  "40/crate_diagonal": [40, 48, 47]
}
```

6. Save the list as `samples.json`.
7. Run the check.

```powershell
python tools/art/guide/check.py --out "$env:TEMP/treeline-crate" --samples samples.json
```

The script checks every entry in the list. It writes `results.csv` in the output folder. It returns an error if the IoU is below 0.85. It omits surface measurements for failed outlines. The default test uses automatic measurements for the 2 Treeline units.

## Rebuild the camera test

These commands use Node.js 24 and `pngjs` 7. The test scripts use the saved drawings for the 3 test angles. Change the crop coordinates for a new sheet.

1. Install the PNG library outside the repository.

```powershell
npm.cmd install --prefix "$env:TEMP/treeline-png" pngjs@7
$env:NODE_PATH = "$env:TEMP/treeline-png/node_modules"
```

2. Make the guides with the default command.
3. Make the 4 inputs for the image tool if you need new drawings.

```powershell
node tools/art/guide/sheets.cjs inputs "$env:TEMP/treeline-inputs"
```

4. Use the [prompts and input order](../../../docs/design/visual/camera-test/README.md#draw-the-sprites) for a new sheet.
5. Set the source rectangles in `source/<unit>.json` for each new drawing.

Each `crop` gives the left column, top row, width and height in source pixels. The script maps this rectangle to the guide bounds. Each pair in `rows` maps a final row boundary to a row boundary in the scaled drawing. The script interpolates between pairs. An empty list keeps the original row positions. Each list in `edits` gives X, Y and the palette indices for consecutive pixels.

6. Run the export and the checks. These commands replace the test outputs.

```powershell
node tools/art/guide/sheets.cjs export
python tools/art/guide/check.py
node tools/art/guide/compare.cjs
python tools/art/guide/test_render.py
```

The default comparison uses the saved field sample. To extract the sample again, give the path to `frame_012.png` after `compare.cjs`.
