# Infantry attackers

![Walk cycles at 2×](walk-lineup-phone.gif)

The top row faces south. The lower row faces southwest. The camera looks down at approximately 40°. The preview shows each art pixel at 2×. The physical size depends on the display.

Open the [4× walk preview](walk-lineup.gif) to check the steps. All 5 units return to frame 0 after 3.6 s.

| Column | Unit and source record | Walk | Cycle | 4× previews |
| --- | --- | --- | --- | --- |
| 1 | [`recruit`](recruit/README.md) | Unequal steps and a pause on the second foot | 900 ms | [Straight](recruit/walk/straight.gif) · [Diagonal](recruit/walk/diagonal.gif) |
| 2 | [`regular`](regular/README.md) | Equal steps at a constant rate | 720 ms | [Straight](regular/walk/straight.gif) · [Diagonal](regular/walk/diagonal.gif) |
| 3 | [`special_forces`](special_forces/README.md) | Fast steps with the head low and the weapon high | 600 ms | [Straight](special_forces/walk/straight.gif) · [Diagonal](special_forces/walk/diagonal.gif) |
| 4 | [`armoured_recruit`](armoured_recruit/README.md) | Slow steps with a large shift from side to side | 1800 ms | [Straight](armoured_recruit/walk/straight.gif) · [Diagonal](armoured_recruit/walk/diagonal.gif) |
| 5 | [`commander`](commander/README.md) | Upright posture and a full arm swing | 900 ms | [Straight](commander/walk/straight.gif) · [Diagonal](commander/walk/diagonal.gif) |

Each `walk/` folder contains 2 transparent strips of 8 frames. Frame 0 matches the ready pose exactly. Use [the layer procedure](STRUCTURE.md#walk-cycles) to change the kit.

The [armoured recruit](armoured_recruit/meta.json) uses a 112 × 112 px canvas. The lowest sole touches row 104. The other 4 units use an 80 × 80 px canvas and row 74. Count from row 0 at the top.

## Ready poses

[Compare the recruit, regular and both sizes of the armoured recruit at 4×](armoured_recruit/compare.png).

![Ready poses at 2×](lineup-phone.png)

The [4× preview](lineup.png) shows all 10 ready poses. Each pose has 3 layers at (0, 0). The set also contains 5 loose items. Both recruit views keep the original M4 outline.

The [licence record](../../../licenses/attack-infantry.md) lists the sources.
