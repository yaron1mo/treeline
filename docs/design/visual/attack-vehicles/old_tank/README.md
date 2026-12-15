# Old tank

![South](straight.png) ![Southwest](diagonal.png) ![West](side.png)

The hull has a spare tyre, logs and a canvas roll. The turret has a rusty cage. The camera looks down from about 40° above the ground.

The canvas measures 176 × 176 px. The tracks touch row 136. The upper left corner is (0, 0). The x value increases to the right. The y value increases down.

## Fit the turret

The pivot on each [turret](turret/) is (88, 88). Use the same point for all 8 directions. The table gives the position of this point on the hull.

| View | Hull width | Hull pivot (x, y) | Turret offset (x, y) | Initial direction |
| --- | ---: | --- | --- | --- |
| `straight` | 90 px | (88, 78) | (0, −10) | `s` |
| `diagonal` | 108 px | (91, 81) | (3, −7) | `sw` |
| `side` | 108 px | (90, 89) | (2, 1) | `w` |

1. Put `hull.png`, `roll.png` and `tyre.png` from `layers/<view>/` at (0, 0) in that order.
2. Select a world direction from `n`, `ne`, `e`, `se`, `s`, `sw`, `w` or `nw`.
3. Put `turret/<direction>.png` at the offset in the table.
4. Add the vertical movement from [`body_y`](move/offsets.json) to the offset for each movement frame.

The file `layers/<view>/turret.png` already includes the offset for the initial direction. Use it at (0, 0) for the full pose.

For a separate hatch, use `base.png` and `hatch.png` in `turret/layers/<direction>/`. Both files use the same offset as the turret. Put the hatch on top. The base shows the opening when you remove the hatch.

The [turn preview](../turret.gif) starts at north. Each step takes 250 ms. The [movement strips](move/) contain 4 frames of 140 ms each. Each strip measures 704 × 176 px.

## Sources

The [recruit pair](../../attack-infantry/recruit/source/reference.png) gives the style. Each row lists the inputs in order. The prompt links give the exact text that I sent to the image tool.

| Sheet | Inputs | Prompt | Output ID |
| --- | --- | --- | --- |
| [Hull](source/hull.png) | Recruit pair | [Hull prompt](source/hull.txt) | `exec-ff9279d4-fc37-43af-861c-2e7c1e0c736d` |
| [Turret](source/turret.png) | Hull, recruit pair | [Turret prompt](source/turret.txt) | `exec-da1ea878-2efe-403e-a69a-c552e25fe2ad` |
| [Bare hull](source/bare.png) | Hull | [Bare hull prompt](source/bare.txt) | `exec-859f2d01-2f32-4269-90a5-ebaca48ed839` |

I took the 3 hull views from 1 drawing. I used the bare hull to fill the areas behind the roll and tyre. The logs stay on the hull.

I used the first 5 views of the turret sheet in row order. I increased the length of the barrel in the drawings. This makes the end visible against the spare tyre. I removed a light scratch that looked like a letter. I made the east views from the west views.

I moved the track pattern and the light spots on the wheels. The hull moves up and down by 1 px. The [procedure](../STRUCTURE.md) gives the layer order for each frame.

## Time and cost

I estimate 7 min for the art and export. The built-in OpenAI image tool made 3 sheets. I used 0 PixelLab generations, 0 fal jobs and 0 Meshy jobs. The extra cost was $0.
