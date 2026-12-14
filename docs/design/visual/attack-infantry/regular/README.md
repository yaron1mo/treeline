# Regular

![Straight view](straight.png) ![Diagonal view](diagonal.png) ![Loose headgear](headgear-loose.png)

The smooth olive helmet has a cloth band and 2 straps. The vest, gloves, pouches and pack distinguish this unit from the recruit.

## Sources

The first input for the redraw is the [approved pair](../recruit/source/reference.png).

The second input is the [kit reference](source/reference.png). I used frame 0 from `unit_regular_straight_walk.png` and `unit_regular_diagonal_walk.png`. The straight cell measures 64 × 64 px. The diagonal cell measures 80 × 80 px. I aligned the lower edges of the crops at 10×. Each crop is 64 px wide before enlargement.

I used the redraw for the bare drawing.

The [loose drawing](../recruit/source/loose.png) uses a [separate prompt](../recruit/source/loose.txt). This unit uses item 2 in reading order.

## Generation record

I used the built-in OpenAI image tool with a transparent background. The tool gives no seed or model version. The files below contain the exact prompts and original outputs.

| Prompt | Output | Output ID |
| --- | --- | --- |
| [redraw](source/redraw.txt) | [redraw.png](source/redraw.png) | `exec-746e3385-9977-4aa7-a6c7-5b8680c74709` |
| [bare](source/bare.txt) | [bare.png](source/bare.png) | `exec-654c6ad9-cfc6-4585-bf8a-239746c7628b` |

I estimate 3 min for this unit. The estimate includes a share of the common work. The extra cost is $0. See the [procedure](../STRUCTURE.md) for the checks and time estimates.
