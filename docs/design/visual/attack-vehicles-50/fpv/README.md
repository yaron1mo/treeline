# FPV drone

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

Each view has 4 rotors. The rotor layer contains all 4 sets of blades. The shadow has a soft edge.

Use the [metadata](meta.json) to place the layers. Each frame measures 72 × 72 px. Play the 4 frames at 16 fps. Put the shadow 20 px below the aircraft.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.91724. The check measures the body and all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `straight` | 0.91724 |
| `straight_0` | 0.93299 |
| `straight_1` | 0.92318 |
| `straight_2` | 0.93170 |
| `straight_3` | 0.93108 |
| `diagonal` | 0.95184 |
| `diagonal_0` | 0.94821 |
| `diagonal_1` | 0.95773 |
| `diagonal_2` | 0.96415 |
| `diagonal_3` | 0.95059 |
| `side` | 0.96132 |
| `side_0` | 0.97055 |
| `side_1` | 0.95669 |
| `side_2` | 0.96921 |
| `side_3` | 0.96447 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-9d88a007-fde6-4635-b2ff-cb8b5f84d022`. The work took about 1 min. The extra cost was $0. I used 0 PixelLab, fal or Meshy jobs.
