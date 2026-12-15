# Infantry defenders · Stage 1

![South view at 2×](lineup-phone.png)

From left to right, the figures are the rifleman, marksmen A, B and C, the sniper, the machine gunner and the approved recruit. The recruit gives the scale. The 2× image shows the pixel size on a screen. The physical size changes with the display.

[South at 4×](lineup.png) · [All 30 views at 4×](lineup-views.png) · [Body layers at 2×](bodies.png) · [Upgrade path](progression.png)

## Select a marksman

| Choice | Face | Hands |
| --- | --- | --- |
| A | Grey skin, deep eyes and one side of the jaw visible | One glove and one bone hand below a tourniquet |
| B | Live eyes and warm skin above a flat skull print | Two gloves |
| C | Same mask and eyes as B | Bone fingers on both hands |

I recommend C. The fingers show the first change to bone. The skin around the eyes keeps the face human. The 2 final units have solid ivory cheekbones and empty sockets.

The diagram uses C for this review. The upper branch leads to the sniper. The lower branch leads to the machine gunner.

![Upgrade path at 4×](progression.png)

## Check the views

The rows in the [view sheet](lineup-views.png) follow the table. The columns go from south to north in steps of 45°. South faces the camera. North shows the back. Mirror the 3 west views for the east side.

| Unit | South | Southwest | West | Northwest | North |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Rifleman](rifle_squad/README.md) | 0.94444 | 0.89392 | 0.87666 | 0.93492 | 0.89296 |
| [Marksman A — Grey skin](marksman/A/README.md) | 0.92123 | 0.89863 | 0.91495 | 0.93106 | 0.90336 |
| [Marksman B — Skull print](marksman/B/README.md) | 0.92123 | 0.89863 | 0.91560 | 0.93036 | 0.90336 |
| [Marksman C — Skull print and bone fingers](marksman/C/README.md) | 0.92123 | 0.89863 | 0.91495 | 0.93036 | 0.90336 |
| [Sniper](sniper/README.md) | 0.92697 | 0.87524 | 0.90827 | 0.91958 | 0.87833 |
| [Machine gunner](machine_gun/README.md) | 0.92371 | 0.89891 | 0.88559 | 0.90491 | 0.89394 |

All 30 outlines pass the minimum of 0.85. The lowest value is 0.87524 for the southwest sniper. The [results](results.csv) include the pixel counts.

## Camera

I measured the [recruit](../attack-infantry/recruit/README.md) from the first to the last opaque row. Row 0 is at the top.

| Recruit | Full figure | Helmet | Helmet depth |
| --- | --- | --- | ---: |
| South | 21 to 74 | 21 to 44 | 24 px |
| Southwest | 23 to 74 | 23 to 47 | 25 px |

The helmet gives a check of the tilt. These 2 drawings cannot give an exact angle. I used the [infantry estimate](../attack-infantry/README.md) of 40° above the ground for all guides. The rifleman matches both helmet depths. The larger kits and the stance change the full height. The south figures are 55 px high. The other views range from 53 to 58 px.

## Procedure

1. Make the 4 models with [guides.py](guides.py). Use the same model for all 3 marksmen. The script calls the [3D guide renderer](../../../../tools/art/guide/README.md). Each guide PNG includes the outline mask in its alpha channel. The JSON file gives the camera and the projected points.
2. Put the south, southwest and west guides in the top row. Put the northwest and north guides in the lower row. Keep the last space for the loose item.
3. Give the built-in OpenAI image tool the approved M4 recruit and the layout. Use the prompts in the unit folders. Make B first. Use B as the input for A and C.
4. Sample the pixel groups from each sheet. Fit the crown, shoulders and boots to the guides. Use the [shared palette](palette.png). Correct the faces, fingers and kit at 1×. Keep a dark outline 1 px wide.
5. Separate the visible kit. Keep the fingers on the body. Complete the areas behind the kit. Use the [head study](source/heads.png) to draw the parts under the helmet.
6. Put `body.png`, `weapon.png` and `headgear.png` at (0, 0), in that order. Use the files in `layers/<view>/`. The item layer contains the visible part only. In the north view, most of it is behind the figure.
7. Keep each sprite and layer at 80 × 80 px. Put the lowest sole on row 74. Use `headgear-loose.png` for the separate item.
8. Check the [south view](lineup-phone.png) at 2×. Check the [backs](lineup-views.png) for the exposed skull, spine and hand.

The PNG layers contain the final pixel corrections. The source sheets alone cannot reproduce those corrections. I used Node.js and pngjs for the pixel work. The loose mask for B and C sits in the helmet opening.

## Colour and source records

The first 48 colours in [palette.hex](palette.hex) come from the [attacker palette](../attack-infantry/palette.png). The last row adds 8 colours.

| Use | Hex values |
| --- | --- |
| Lens reflections | `385064`, `60829a`, `9ac2ce` |
| Grey skin and shadows | `545953`, `80867c`, `a4a99c`, `c5c6b7` |
| Ivory highlight | `f7e4bf` |

For the [head study](source/heads.png), the inputs were the rifleman, marksman B and machine gunner sheets, in that order. See the [prompt](source/heads.txt). The output ID is `exec-7255732e-a363-43db-95d5-7873e6b42f44`. The tool gave no seed or model version. See the [licence record](../../../licenses/defenders-stage-1.md).

The art took approximately 22 min, including the guides and pixel corrections. The 7 image calls include the head study. The extra cost was $0. I used 0 PixelLab credits, $0 on fal and no Meshy.

## Repeat the checks

Run these commands from the repository root. The first command makes the guides again. The second command reads the saved art and compares the results with the CSV file. Use Python 3.11 with NumPy, Pillow and trimesh.

```powershell
python docs/design/visual/defenders/guides.py
python docs/design/visual/defenders/check.py
```

The check uses all opaque pixels in the complete pose and its guide. Divide the number of pixels common to both images by the number in either image. This ratio is the intersection over union (IoU). The check uses the saved coordinates without a shift. It also checks the palette, transparency, size, contact row, connected pixels and the exact sum of the layers.
