# Special forces

![Straight view](straight.png) ![Diagonal view](diagonal.png) ![Loose headgear](headgear-loose.png)

The dark helmet has 2 green lenses above the eyes. The headset, pack and dark vest distinguish this unit from the regular.

## Sources

The first input for the redraw is the [approved pair](../recruit/source/reference.png).

The second input is the [kit reference](source/reference.png). I used frame 0 from `unit_special_forces_straight_walk.png` and `unit_special_forces_diagonal_walk.png`. The straight cell measures 64 × 64 px. The diagonal cell measures 80 × 80 px. I aligned the lower edges of the crops at 10×. Each crop is 64 px wide before enlargement.

I used the redraw for the bare drawing.

The [loose drawing](../recruit/source/loose.png) uses a [separate prompt](../recruit/source/loose.txt). This unit uses item 3 in reading order.

## Generation record

I used the built-in OpenAI image tool with a transparent background. The tool gives no seed or model version. The files below contain the exact prompts and original outputs.

| Prompt | Output | Output ID |
| --- | --- | --- |
| [redraw](source/redraw.txt) | [redraw.png](source/redraw.png) | `exec-a7596853-e2fd-4592-aa34-b169d713242a` |
| [bare](source/bare.txt) | [bare.png](source/bare.png) | `exec-08332b7b-d2be-4749-bb5b-cebbd9fb17cf` |

I estimate 3 min for this unit. The estimate includes a share of the common work. The extra cost is $0. See the [procedure](../STRUCTURE.md) for the checks and time estimates.
