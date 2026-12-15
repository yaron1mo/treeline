# Light van

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The crew stays inside. The roof rack holds a spare tyre and a canvas roll. Each item has a separate layer.

Use the [metadata](meta.json) to place the layers. Each frame measures 128 × 128 px. Play the 4 frames at 12 fps. The wheels touch row 103.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.97096. The check uses frame 0.

| View | IoU |
| --- | ---: |
| `straight` | 0.97096 |
| `diagonal` | 0.97734 |
| `side` | 0.98395 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-ccf462aa-75c3-4437-ab2f-55db424b2065`. The work took about 1 min. The extra cost was $0. I used 0 PixelLab, fal or Meshy jobs.
