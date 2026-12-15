# Modern tank

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The crew stays inside. The turret carries sandbags. The hatch and rear pack have separate layers. I corrected the long thin outline on the pixel grid.

Use the [metadata](meta.json) to place the layers. Each frame measures 240 × 240 px. Play the 4 frames at 8 fps. Draw the turret separately. Add the vertical movement to the pivot on the hull.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.88723. The check includes all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `turret_n` | 0.94197 |
| `turret_ne` | 0.88723 |
| `turret_e` | 0.91175 |
| `turret_se` | 0.92165 |
| `turret_s` | 0.94087 |
| `turret_sw` | 0.92076 |
| `turret_w` | 0.91366 |
| `turret_nw` | 0.91624 |
| `straight` | 0.98372 |
| `straight_full` | 0.98298 |
| `straight_1` | 0.97995 |
| `straight_full_1` | 0.97852 |
| `straight_2` | 0.98372 |
| `straight_full_2` | 0.98298 |
| `straight_3` | 0.97418 |
| `straight_full_3` | 0.97439 |
| `diagonal` | 0.96710 |
| `diagonal_full` | 0.96721 |
| `diagonal_1` | 0.95634 |
| `diagonal_full_1` | 0.95202 |
| `diagonal_2` | 0.96710 |
| `diagonal_full_2` | 0.96721 |
| `diagonal_3` | 0.96489 |
| `diagonal_full_3` | 0.96091 |
| `side` | 0.96446 |
| `side_full` | 0.96669 |
| `side_1` | 0.97644 |
| `side_full_1` | 0.96198 |
| `side_2` | 0.96446 |
| `side_full_2` | 0.96669 |
| `side_3` | 0.94988 |
| `side_full_3` | 0.94128 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-5c1cd657-5b62-4a45-9e03-e05f7eb47571`. The initial work took about 2 min. The extra cost was $0. I used no PixelLab, fal or Meshy jobs.
