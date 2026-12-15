# Infantry defenders · Stage 1

![South view at 2×](lineup-phone.png)

The figures from left to right are the rifleman, marksman B, sniper, machine gunner and recruit. The recruit gives the scale. The physical size depends on the screen.

[South at 4×](lineup.png) · [All 20 views at 4×](lineup-views.png) · [Body layers at 2×](bodies.png)

## Review of 15 December 2026

- [Compare the rifleman in 5 views](compare-rifleman.png). The top row shows the old drawings. The new rifleman has low eyebrows, a firm jaw and a closed mouth. He has the same helmet and basic kit.
- [Compare the rear views at 4×](compare-back.png). Each row shows one unit. Compare the old and new north views on the left. Compare the northwest views on the right.
- Yaroslav selected [marksman B](marksman/README.md). Live eyes show through the opening in the black mask. The mask has a skull print. Both hands have gloves. Keep [A](marksman/source/rejected/A/README.md) and [C](marksman/source/rejected/C/README.md) for reference only.

The rifleman changes to marksman B. The upper branch leads to the sniper. The lower branch leads to the machine gunner.

![Upgrade path at 4×](progression.png)

## Check the views

The rows in the [view sheet](lineup-views.png) follow the table. The columns go from south to north in steps of 45°. South faces the camera. North shows the back. Mirror the 3 west views for the east side.

| Unit | South | Southwest | West | Northwest | North |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Rifleman](rifle_squad/README.md) | 0.94444 | 0.89392 | 0.87666 | 0.93301 | 0.91201 |
| [Marksman B](marksman/README.md) | 0.92123 | 0.89863 | 0.91560 | 0.92877 | 0.93023 |
| [Sniper](sniper/README.md) | 0.92697 | 0.87524 | 0.90827 | 0.91213 | 0.90603 |
| [Machine gunner](machine_gun/README.md) | 0.92371 | 0.89891 | 0.88559 | 0.88773 | 0.92076 |

All 20 outlines pass the minimum of 0.85. The lowest value is 0.87524 for the southwest sniper. The lowest value for a rear view is 0.88773 for the northwest machine gunner. The [results](results.csv) include the pixel counts.

## Rear views

The north and northwest guides use the same forward pose. The other 3 guides keep the first pose. In the north view, only the muzzle shows above the helmet, to the right of the centre. In the northwest view, it points up and to the left. The hands stay out of view. The skull and spine of the sniper and machine gunner stay visible.

The first input was the [old rear views](source/rear/backs.png). The second input was the [new 3D guides](source/rear/guide.png). In both sheets, the top row shows northwest. The lower row shows north. The built-in OpenAI image tool made the [M4 study](source/rear/m4.png) with this [prompt](source/rear/prompt.txt). The output ID is `exec-859f6991-622d-4d93-bc4b-59a08256b77d`.

I drew the sleeves and tips on the original layers. I moved the northwest figures to the left to fit their guides. The change was 1 px for the marksman and machine gunner and 2 px for the sniper. The rifleman stayed in place. All 4 loose items stayed the same.

## Camera

I measured the [recruit](../attack-infantry/recruit/README.md) from the first to the last opaque row. Row 0 is at the top.

| Recruit | Full figure | Helmet | Helmet depth |
| --- | --- | --- | ---: |
| South | 21 to 74 | 21 to 44 | 24 px |
| Southwest | 23 to 74 | 23 to 47 | 25 px |

The helmet gives a check of the tilt. These 2 drawings cannot give an exact angle. I used the [infantry estimate](../attack-infantry/README.md) of 40° above the ground for all guides. The rifleman matches both helmet depths. The larger kits and the stance change the full height. The south figures are 55 px high. The other views range from 55 to 61 px.

## Procedure

1. Make the 4 models with [guides.py](guides.py). The script calls the [3D guide renderer](../../../../tools/art/guide/README.md). Each guide PNG includes the outline mask in its alpha channel. The JSON file gives the camera and the projected points.
2. Use the approved M4 recruit and the guide layout for the first drawings. See the input files and prompts in each unit folder.
3. For this change, use the [rifleman face study](rifle_squad/README.md#face) and the [rear views](#rear-views).
4. Draw the final pixels with the [shared palette](palette.png). Keep a dark outline 1 px wide. Use the [head study](source/heads.png) for the parts below the helmet.
5. Put `body.png`, `weapon.png` and `headgear.png` at (0, 0), in that order. Use the files in `layers/<view>/`. The weapon layer contains only the visible part.
6. Keep each sprite and layer at 80 × 80 px. Put the lowest sole on row 74. Use `headgear-loose.png` for the separate item.
7. Check the [south view](lineup-phone.png) at 2×. Check the [rear views](compare-back.png) at 4×.

The PNG layers contain the final pixel corrections. The source sheets alone cannot reproduce those corrections. I used Node.js and pngjs for the pixel work. The loose mask for B sits in the helmet opening.

## Colour and source records

The first 48 colours in [palette.hex](palette.hex) come from the [attacker palette](../attack-infantry/palette.png). The last row adds 8 colours.

| Use | Hex values |
| --- | --- |
| Lens reflections | `385064`, `60829a`, `9ac2ce` |
| Grey skin and shadows | `545953`, `80867c`, `a4a99c`, `c5c6b7` |
| Ivory highlight | `f7e4bf` |

For the [head study](source/heads.png), the inputs were the rifleman, marksman B and machine gunner sheets, in that order. See the [prompt](source/heads.txt). The output ID is `exec-7255732e-a363-43db-95d5-7873e6b42f44`. The tool gave no seed or model version. See the [licence record](../../../licenses/defenders-stage-1.md).

The first 7 image calls included the head study. This change used 2 more image calls for the face and the rear views.

## Repeat the checks

Run these commands from the repository root. The first command makes the guides again. The second command reads the saved art and compares the results with the CSV file. Use Python 3.11 with NumPy, Pillow and trimesh.

```powershell
python docs/design/visual/defenders/guides.py
python docs/design/visual/defenders/check.py
```

The check uses all opaque pixels in the complete pose and its guide. Divide the number of pixels common to both images by the number in either image. This ratio is the intersection over union (IoU). The check uses the saved coordinates without a shift. It also checks the palette, transparency, size, contact row, connected pixels and the exact sum of the layers.

For the 8 rear views, the check also compares the visible tip with the point in the guide. The maximum difference is 1 px on each axis. The weapon layer must end above the centre of the head. It must not cover the body.
