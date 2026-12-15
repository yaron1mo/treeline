# Motorbike

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The pig rides alone. The rider, pack and front wheel have separate layers. I corrected the snout, tusks and lamp on the pixel grid.

Use the [metadata](meta.json) to place the layers. Each frame measures 96 × 96 px. Play the 4 frames at 12 fps. The wheels touch row 76.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.87862. The check includes all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `straight` | 0.94233 |
| `straight_1` | 0.92843 |
| `straight_2` | 0.94233 |
| `straight_3` | 0.92842 |
| `diagonal` | 0.89856 |
| `diagonal_1` | 0.88240 |
| `diagonal_2` | 0.89856 |
| `diagonal_3` | 0.87862 |
| `side` | 0.90832 |
| `side_1` | 0.89197 |
| `side_2` | 0.90832 |
| `side_3` | 0.88698 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-b556821f-2820-40c8-8ad5-56a898784ea4`. The initial work took about 1 min. The extra cost was $0. I used no PixelLab, fal or Meshy jobs.
