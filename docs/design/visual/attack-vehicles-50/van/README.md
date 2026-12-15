# Light van

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The crew stays inside. The roof rack holds a spare tyre and a canvas roll. Each item has a separate layer.

Use the [metadata](meta.json) to place the layers. Each frame measures 128 × 128 px. Play the 4 frames at 12 fps. The wheels touch row 103.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.95603. The check includes all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `straight` | 0.97096 |
| `straight_1` | 0.96215 |
| `straight_2` | 0.97096 |
| `straight_3` | 0.95603 |
| `diagonal` | 0.97734 |
| `diagonal_1` | 0.96034 |
| `diagonal_2` | 0.97734 |
| `diagonal_3` | 0.96294 |
| `side` | 0.98395 |
| `side_1` | 0.96613 |
| `side_2` | 0.98395 |
| `side_3` | 0.96962 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-ccf462aa-75c3-4437-ab2f-55db424b2065`. The initial work took about 1 min. The extra cost was $0. I used no PixelLab, fal or Meshy jobs.
