# Transport helicopter

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The cockpit has dark glass. The main rotor and tail rotor turn together. Each rotor uses its own centre. The shadow has a soft edge.

Use the [metadata](meta.json) to place the layers. Each frame measures 336 × 336 px. Play the 4 frames at 16 fps. Put the shadow 46 px below the aircraft.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.91834. The check measures the body and all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `straight` | 0.95614 |
| `straight_0` | 0.96555 |
| `straight_1` | 0.96198 |
| `straight_2` | 0.96517 |
| `straight_3` | 0.96304 |
| `diagonal` | 0.91834 |
| `diagonal_0` | 0.93335 |
| `diagonal_1` | 0.93254 |
| `diagonal_2` | 0.93269 |
| `diagonal_3` | 0.93355 |
| `side` | 0.93716 |
| `side_0` | 0.94695 |
| `side_1` | 0.94782 |
| `side_2` | 0.94499 |
| `side_3` | 0.95001 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-85afb7e4-ded2-41bf-ae34-314fc33bc1bc`. The work took about 1 min. The extra cost was $0. I used 0 PixelLab, fal or Meshy jobs.
