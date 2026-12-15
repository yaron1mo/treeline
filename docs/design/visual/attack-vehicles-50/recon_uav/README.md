# Scout plane

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The long wings identify the scout plane. The front propeller turns on a separate layer. The shadow has a soft edge.

Use the [metadata](meta.json) to place the layers. Each frame measures 96 × 96 px. Play the 4 frames at 16 fps. Put the shadow 34 px below the aircraft.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.94844. The check measures the body and all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `straight` | 0.96594 |
| `straight_0` | 0.96507 |
| `straight_1` | 0.96389 |
| `straight_2` | 0.96445 |
| `straight_3` | 0.96501 |
| `diagonal` | 0.95905 |
| `diagonal_0` | 0.95933 |
| `diagonal_1` | 0.95947 |
| `diagonal_2` | 0.95644 |
| `diagonal_3` | 0.95963 |
| `side` | 0.95303 |
| `side_0` | 0.95180 |
| `side_1` | 0.94844 |
| `side_2` | 0.95207 |
| `side_3` | 0.95260 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-22db2ff1-32ea-403d-b760-a2a4d9e8ee6c`. The work took about 2 min. The extra cost was $0. I used 0 PixelLab, fal or Meshy jobs.
