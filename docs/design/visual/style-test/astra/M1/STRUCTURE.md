# One drawing per direction

Each folder in `layers/` is a stack of three transparent 80 × 80 drawings. Place body, weapon and helmet at (0,0) in that order. The fingers that cover the prop stay on the base. The bare scalp and hands come from a second edit, clipped to the hidden area. The script checks exact RGBA equality against the dressed painting. B has its own stacks.

| View | Brim centre | Grip | Front foot |
| --- | --- | --- | --- |
| Straight | 39,44 | 36,60 | 43,74 |
| Diagonal | 38,44 | 38,59 | 42,74 |

There is no full skeleton. Keep these points in the source file for each new direction. Supply both painted references for a turn, check the feet and gaze, then trace masks and repair under the gear. To change kit, swap only the masked drawings. A longer sleeve needs a new hand overlap. The weapon layer is the visible part only. Use the complete loose drawing after release.

For a new action, paint key poses against the anchor, pin the gear to each pose and check the contact frame at native size. Here four edited fall drawings carry the weight. The shell has its own hollow mesh in `shell.py`. The two cuts to fresh poses and the exposed wound are hand timed. Reuse the body and clips by build across 30 recruits. New builds need another set of views and joint checks. Bake each approved stack to flat frames for the phone.
