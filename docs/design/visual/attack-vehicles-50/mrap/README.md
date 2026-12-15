# Armoured patrol car

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The crew stays inside. The roof has a closed hatch and 2 packs. Remove the hatch, packs or wheel with the layer files.

Use the [metadata](meta.json) to place the layers. Each frame measures 144 × 144 px. Play the 4 frames at 12 fps. The wheels touch row 116.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.96667. The check uses frame 0.

| View | IoU |
| --- | ---: |
| `straight` | 0.96868 |
| `diagonal` | 0.96667 |
| `side` | 0.97593 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-2bdd542e-0b56-4660-8b9b-b0c7294696ca`. The work took about 1 min. The extra cost was $0. I used 0 PixelLab, fal or Meshy jobs.
