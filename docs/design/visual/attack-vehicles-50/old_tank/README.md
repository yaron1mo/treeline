# Old tank

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The crew stays inside. The loose parts include the hatch, pack, spare tyre and visible road wheel. I corrected the long thin outline on the pixel grid.

Use the [metadata](meta.json) to place the layers. Each frame measures 224 × 224 px. Play the 4 frames at 8 fps. Draw the turret separately. Add the vertical movement to the pivot on the hull.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.90413. The check uses frame 0.

| View | IoU |
| --- | ---: |
| `straight` | 0.97792 |
| `straight_full` | 0.97720 |
| `diagonal` | 0.97103 |
| `diagonal_full` | 0.97055 |
| `side` | 0.97426 |
| `side_full` | 0.97517 |
| `turret_s` | 0.92630 |
| `turret_sw` | 0.90855 |
| `turret_w` | 0.93768 |
| `turret_nw` | 0.93051 |
| `turret_n` | 0.95890 |
| `turret_ne` | 0.93434 |
| `turret_e` | 0.92453 |
| `turret_se` | 0.90413 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-dbfcf299-3f0a-42d5-96e2-9bf65224932e`. The work took about 7 min. The extra cost was $0. I used 0 PixelLab, fal or Meshy jobs.
