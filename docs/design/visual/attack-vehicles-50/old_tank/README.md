# Old tank

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The crew stays inside. The loose parts include the hatch, pack, spare tyre and visible road wheel. I corrected the long thin outline on the pixel grid.

Use the [metadata](meta.json) to place the layers. Each frame measures 224 × 224 px. Play the 4 frames at 8 fps. Draw the turret separately. Add the vertical movement to the pivot on the hull.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.90160. The check includes all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `turret_n` | 0.96275 |
| `turret_ne` | 0.93341 |
| `turret_e` | 0.92747 |
| `turret_se` | 0.90160 |
| `turret_s` | 0.94095 |
| `turret_sw` | 0.90383 |
| `turret_w` | 0.93957 |
| `turret_nw` | 0.93072 |
| `straight` | 0.97792 |
| `straight_full` | 0.97720 |
| `straight_1` | 0.97295 |
| `straight_full_1` | 0.97144 |
| `straight_2` | 0.97792 |
| `straight_full_2` | 0.97720 |
| `straight_3` | 0.96736 |
| `straight_full_3` | 0.96786 |
| `diagonal` | 0.97103 |
| `diagonal_full` | 0.97055 |
| `diagonal_1` | 0.96159 |
| `diagonal_full_1` | 0.95353 |
| `diagonal_2` | 0.97103 |
| `diagonal_full_2` | 0.97055 |
| `diagonal_3` | 0.96314 |
| `diagonal_full_3` | 0.95756 |
| `side` | 0.97426 |
| `side_full` | 0.97517 |
| `side_1` | 0.96612 |
| `side_full_1` | 0.95269 |
| `side_2` | 0.97426 |
| `side_full_2` | 0.97517 |
| `side_3` | 0.97548 |
| `side_full_3` | 0.96099 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-dbfcf299-3f0a-42d5-96e2-9bf65224932e`. The initial work took about 7 min. The extra cost was $0. I used no PixelLab, fal or Meshy jobs.
