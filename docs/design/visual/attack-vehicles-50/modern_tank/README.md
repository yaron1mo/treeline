# Modern tank

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The modern tank has dark camouflage and side skirts. The angular welded turret has reactive armour blocks and a flat anti-drone screen with a mesh cover. The hatch has a separate layer. The `pack` layer contains the rear panel. The [old tank](../old_tank/README.md) keeps its round turret and cage.

Use the [metadata](meta.json) to place the layers. Each frame measures 240 × 240 px. Play the 4 frames at 8 fps. Draw the turret separately. Add the vertical movement to the pivot on the hull.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.92676. The check includes all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `turret_n` | 0.95530 |
| `turret_ne` | 0.93546 |
| `turret_e` | 0.95827 |
| `turret_se` | 0.94772 |
| `turret_s` | 0.94897 |
| `turret_sw` | 0.92676 |
| `turret_w` | 0.95288 |
| `turret_nw` | 0.95080 |
| `straight` | 0.98785 |
| `straight_full` | 0.98708 |
| `straight_1` | 0.98263 |
| `straight_full_1` | 0.98126 |
| `straight_2` | 0.98785 |
| `straight_full_2` | 0.98708 |
| `straight_3` | 0.97845 |
| `straight_full_3` | 0.97857 |
| `diagonal` | 0.95323 |
| `diagonal_full` | 0.95451 |
| `diagonal_1` | 0.96167 |
| `diagonal_full_1` | 0.95377 |
| `diagonal_2` | 0.95323 |
| `diagonal_full_2` | 0.95451 |
| `diagonal_3` | 0.93740 |
| `diagonal_full_3` | 0.93804 |
| `side` | 0.99261 |
| `side_full` | 0.98990 |
| `side_1` | 0.97804 |
| `side_full_1` | 0.96823 |
| `side_2` | 0.99261 |
| `side_full_2` | 0.98990 |
| `side_3` | 0.97612 |
| `side_full_3` | 0.96395 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The tool drew the first sheet in `exec-d88df7e1-b7f2-42e4-b2bf-144f78678ab0`. It used that sheet and the guide for the darker version in `exec-5bb7991d-6a7b-4ccc-acc5-ca3aebb30901`. I used palette index 8 (`#30332A`) for dark green panels to keep the black edges visible. The 2 drawings took about 3 min. The extra cost was $0. I used no PixelLab, fal or Meshy jobs.
