# Buggy

![South](straight.png) ![Southwest](diagonal.png) ![West](side.png)

The open buggy carries 2 pig recruits. The driver holds the steering wheel. The passenger holds the frame. The camera looks down from about 40° above the ground.

The canvas measures 112 × 112 px. The tyres touch row 93. The upper left corner is (0, 0). The x value increases to the right. The y value increases down.

## Layers

Use the files in `layers/<view>/`. The table gives the order from left to right on the screen for the separate tyres.

| View | Direction | Width | `tyre-1` | `tyre-2` | `tyre-3` |
| --- | --- | ---: | --- | --- | --- |
| `straight` | South | 60 px | Left front | Right front | — |
| `diagonal` | Southwest | 72 px | Far front | Near front | Near rear |
| `side` | West | 72 px | Front | Rear | — |

1. Put `hull.png` at (0, 0).
2. Put `roll.png` at (0, 0).
3. Add the tyre layers at (0, 0) in number order.
4. Put `crew.png` at (0, 0).

The tyre layers contain the visible parts of the tyres. The small rear tyre areas in the straight view stay on the hull. The crew layer contains both pigs. The seats show when you remove the crew. The buggy has no turret.

Each [movement strip](move/) measures 448 × 112 px. Each of the 4 frames lasts 70 ms. The [offsets](move/offsets.json) move the crew and roll with the hull. The tyre layers stay at the same height.

## Sources

Each row lists the inputs in order. The prompt links give the exact text that I sent to the image tool.

| Sheet | Inputs | Prompt | Output ID |
| --- | --- | --- | --- |
| [Buggy](source/buggy.png) | [Recruit pair](../../attack-infantry/recruit/source/reference.png), [tank hull](../old_tank/source/hull.png) | [Buggy prompt](source/buggy.txt) | `exec-caef5652-c023-4412-8ef7-9423e6dd2221` |
| [Empty buggy](source/empty.png) | Buggy | [Empty buggy prompt](source/empty.txt) | `exec-1876e588-cb58-4372-aa17-e3f0692c4369` |

I corrected the eyes, snouts and helmet highlights at 1 px intervals. I used the empty buggy to fill the area behind the crew. I checked the frame above the seats with the crew layer off.

I moved the tyre pattern and the light spots on the wheels. I kept the tyre contact points fixed. The [procedure](../STRUCTURE.md) gives the layer order for each frame.

## Time and cost

I estimate 5 min for the art and export. The built-in OpenAI image tool made 2 sheets. I used 0 PixelLab generations, 0 fal jobs and 0 Meshy jobs. The extra cost was $0.
