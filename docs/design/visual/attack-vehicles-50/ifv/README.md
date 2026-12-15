# Infantry fighting vehicle

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The crew stays inside. The turret has a loose hatch. The hull carries logs and a pack. I corrected the thin outline on the pixel grid.

Use the [metadata](meta.json) to place the layers. Each frame measures 176 × 176 px. Play the 4 frames at 8 fps. Draw the turret separately. Add the vertical movement to the pivot on the hull.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.90588. The check uses frame 0.

| View | IoU |
| --- | ---: |
| `straight` | 0.97700 |
| `straight_full` | 0.97700 |
| `diagonal` | 0.96669 |
| `diagonal_full` | 0.96669 |
| `side` | 0.97976 |
| `side_full` | 0.97976 |
| `turret_s` | 0.91567 |
| `turret_sw` | 0.90640 |
| `turret_w` | 0.90588 |
| `turret_nw` | 0.93353 |
| `turret_n` | 0.91211 |
| `turret_ne` | 0.92385 |
| `turret_e` | 0.90607 |
| `turret_se` | 0.92213 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-1b8614ed-7d6f-4aad-a352-ae74d85ef1da`. The work took about 2 min. The extra cost was $0. I used 0 PixelLab, fal or Meshy jobs.
