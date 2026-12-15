# Buggy

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

Each pig has a separate layer. The buggy carries a canvas pack. I used the [second drawing](source/side.png) for the side view. I kept the heads from the first drawing. The [second prompt](source/side.txt) uses the side guide and the first drawing. Its output ID is `exec-58788dbd-afa9-4329-b274-bf41e0b84013`.

Use the [metadata](meta.json) to place the layers. Each frame measures 120 × 120 px. Play the 4 frames at 12 fps. The wheels touch row 94.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.92468. The check uses frame 0.

| View | IoU |
| --- | ---: |
| `straight` | 0.92468 |
| `diagonal` | 0.93499 |
| `side` | 0.93039 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-55a445b5-538c-43b1-b43d-1a78a7d82636`. The work took about 3 min. The extra cost was $0. I used 0 PixelLab, fal or Meshy jobs.
