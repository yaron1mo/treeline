# Motorbike

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The pig rides alone. The rider, pack and front wheel have separate layers. I corrected the snout, tusks and lamp on the pixel grid.

Use the [metadata](meta.json) to place the layers. Each frame measures 96 × 96 px. Play the 4 frames at 12 fps. The wheels touch row 76.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.89856. The check uses frame 0.

| View | IoU |
| --- | ---: |
| `straight` | 0.94233 |
| `diagonal` | 0.89856 |
| `side` | 0.90832 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-b556821f-2820-40c8-8ad5-56a898784ea4`. The work took about 1 min. The extra cost was $0. I used 0 PixelLab, fal or Meshy jobs.
