# Infantry fighting vehicle

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The crew stays inside. The turret has a loose hatch. The hull carries logs and a pack. I corrected the thin outline on the pixel grid.

Use the [metadata](meta.json) to place the layers. Each frame measures 176 × 176 px. Play the 4 frames at 8 fps. Draw the turret separately. Add the vertical movement to the pivot on the hull.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.90625. The check includes all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `turret_n` | 0.92069 |
| `turret_ne` | 0.92415 |
| `turret_e` | 0.90732 |
| `turret_se` | 0.92701 |
| `turret_s` | 0.92560 |
| `turret_sw` | 0.90875 |
| `turret_w` | 0.90625 |
| `turret_nw` | 0.93756 |
| `straight` | 0.97700 |
| `straight_full` | 0.97700 |
| `straight_1` | 0.97366 |
| `straight_full_1` | 0.97366 |
| `straight_2` | 0.97700 |
| `straight_full_2` | 0.97700 |
| `straight_3` | 0.96643 |
| `straight_full_3` | 0.96643 |
| `diagonal` | 0.96669 |
| `diagonal_full` | 0.96669 |
| `diagonal_1` | 0.96012 |
| `diagonal_full_1` | 0.96012 |
| `diagonal_2` | 0.96669 |
| `diagonal_full_2` | 0.96669 |
| `diagonal_3` | 0.96051 |
| `diagonal_full_3` | 0.96051 |
| `side` | 0.97976 |
| `side_full` | 0.97976 |
| `side_1` | 0.97483 |
| `side_full_1` | 0.97483 |
| `side_2` | 0.97976 |
| `side_full_2` | 0.97976 |
| `side_3` | 0.96244 |
| `side_full_3` | 0.96244 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-1b8614ed-7d6f-4aad-a352-ae74d85ef1da`. The initial work took about 2 min. The extra cost was $0. I used no PixelLab, fal or Meshy jobs.
