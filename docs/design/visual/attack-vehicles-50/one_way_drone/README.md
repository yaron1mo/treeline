# Delta-wing drone

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The wings have canvas patches and worn tips. The rear propeller turns behind the body. The shadow has a soft edge.

Use the [metadata](meta.json) to place the layers. Each frame measures 112 × 112 px. Play the 4 frames at 16 fps. Put the shadow 26 px below the aircraft.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.98000. The check measures the body and all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `straight` | 0.99095 |
| `straight_0` | 0.99169 |
| `straight_1` | 0.99103 |
| `straight_2` | 0.98991 |
| `straight_3` | 0.99107 |
| `diagonal` | 0.98182 |
| `diagonal_0` | 0.98000 |
| `diagonal_1` | 0.98084 |
| `diagonal_2` | 0.98255 |
| `diagonal_3` | 0.98276 |
| `side` | 0.98904 |
| `side_0` | 0.98663 |
| `side_1` | 0.98855 |
| `side_2` | 0.98987 |
| `side_3` | 0.98680 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-7a78b32d-b76d-4de8-9d72-bf151bf445d9`. The work took about 1 min. The extra cost was $0. I used 0 PixelLab, fal or Meshy jobs.
