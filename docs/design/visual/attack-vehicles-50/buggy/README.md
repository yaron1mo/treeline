# Buggy

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The [west view](source/side.png) shows 2 wheels in 1 row. Both pigs look left. Each pig has a separate layer. The [3D model](source/model.py) puts 1 seat forward in this view to show both faces. The other 2 views keep the original seats.

The [west prompt](source/side.txt) uses the [west guide](guide/side.png) at 8× and the [M4 reference](../../attack-vehicles/lineup-phone.png). The output ID is `exec-c1497fbb-8541-4fab-b676-db45ecd50f43`.

Use the [metadata](meta.json) to place the layers. Each frame measures 120 × 120 px. Play the 4 frames at 12 fps. The wheels touch row 94. Use (60, 82) for the west pivot.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.90981. The check includes all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `straight` | 0.92468 |
| `straight_1` | 0.91413 |
| `straight_2` | 0.92468 |
| `straight_3` | 0.90981 |
| `diagonal` | 0.93499 |
| `diagonal_1` | 0.92169 |
| `diagonal_2` | 0.93499 |
| `diagonal_3` | 0.93073 |
| `side` | 0.97472 |
| `side_1` | 0.94289 |
| `side_2` | 0.97472 |
| `side_3` | 0.93905 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The first output ID is `exec-55a445b5-538c-43b1-b43d-1a78a7d82636`. The first sheet took about 3 min. The 2 west drawings took about 2 min. The extra cost was $0. I used no PixelLab, fal or Meshy jobs.
