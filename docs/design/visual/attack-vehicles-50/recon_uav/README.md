# Scout plane

![straight](layers/straight/pose.png) ![diagonal](layers/diagonal/pose.png) ![side](layers/side/pose.png)

The red nose and the light band show the heading. The dark tail is at the opposite end. The propeller turns on a separate layer.

| View | Yaw | Nose on the screen |
| --- | ---: | --- |
| `straight` | 0° | Down |
| `diagonal` | 45° | Down and left |
| `side` | 90° | Left |

I checked the nose position in all 12 frames. I also checked the 3 headings for `fpv`, `one_way_drone` and `helicopter`. All 4 aircraft use the same yaw angles.

Use the [metadata](meta.json) to place the layers. Each frame measures 96 × 96 px. Play the 4 frames at 16 fps. Put the shadow 34 px below the aircraft.

## Outline check

All views use 50° above the ground. The limit is 0.85. The lowest IoU is 0.92772. The check includes all 4 frames in each view.

| View | IoU |
| --- | ---: |
| `straight` | 0.95842 |
| `straight_0` | 0.95776 |
| `straight_1` | 0.95891 |
| `straight_2` | 0.95734 |
| `straight_3` | 0.95906 |
| `diagonal` | 0.92772 |
| `diagonal_0` | 0.92833 |
| `diagonal_1` | 0.92817 |
| `diagonal_2` | 0.93006 |
| `diagonal_3` | 0.93196 |
| `side` | 0.97100 |
| `side_0` | 0.97029 |
| `side_1` | 0.96750 |
| `side_2` | 0.97042 |
| `side_3` | 0.97067 |

## Source and cost

The built-in OpenAI image tool drew the [M4 sheet](source/redraw.png). It used the [3D guide](guide/sheet.png) and the [style reference](../../attack-vehicles/lineup-phone.png). See the [prompt](source/prompt.txt), [model](source/model.py) and [pixel settings](source/layout.json).

The output ID is `exec-c0e7433e-e51f-493e-a7ce-f84b23d16c23`. The redraw took about 2 min. The extra cost was $0. I used no PixelLab, fal or Meshy jobs.
