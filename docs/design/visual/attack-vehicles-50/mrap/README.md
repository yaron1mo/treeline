# Armoured patrol car

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The crew stays inside. The roof has a closed hatch and 2 packs. Remove the hatch, packs or wheel with the layer files.

Use the [metadata](meta.json) to place the layers. Each frame measures 144 × 144 px. Play the 4 frames at 12 fps. The wheels touch row 116.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.95295. The check includes all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `straight` | 0.96868 |
| `straight_1` | 0.96068 |
| `straight_2` | 0.96868 |
| `straight_3` | 0.96019 |
| `diagonal` | 0.96667 |
| `diagonal_1` | 0.95295 |
| `diagonal_2` | 0.96667 |
| `diagonal_3` | 0.96289 |
| `side` | 0.97593 |
| `side_1` | 0.97524 |
| `side_2` | 0.97593 |
| `side_3` | 0.95668 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-2bdd542e-0b56-4660-8b9b-b0c7294696ca`. The initial work took about 1 min. The extra cost was $0. I used no PixelLab, fal or Meshy jobs.
