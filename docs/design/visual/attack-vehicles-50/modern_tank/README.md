# Modern tank

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The crew stays inside. The turret carries sandbags. The hatch and rear pack have separate layers. I corrected the long thin outline on the pixel grid.

Use the [metadata](meta.json) to place the layers. Each frame measures 240 × 240 px. Play the 4 frames at 8 fps. Draw the turret separately. Add the vertical movement to the pivot on the hull.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.89077. The check uses frame 0.

| View | IoU |
| --- | ---: |
| `straight` | 0.98372 |
| `straight_full` | 0.98298 |
| `diagonal` | 0.96710 |
| `diagonal_full` | 0.96721 |
| `side` | 0.96446 |
| `side_full` | 0.96669 |
| `turret_s` | 0.92150 |
| `turret_sw` | 0.92217 |
| `turret_w` | 0.91130 |
| `turret_nw` | 0.91501 |
| `turret_n` | 0.93969 |
| `turret_ne` | 0.89077 |
| `turret_e` | 0.90977 |
| `turret_se` | 0.92070 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-5c1cd657-5b62-4a45-9e03-e05f7eb47571`. The work took about 2 min. The extra cost was $0. I used 0 PixelLab, fal or Meshy jobs.
