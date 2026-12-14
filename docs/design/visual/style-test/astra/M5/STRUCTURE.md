# One rig, painted key poses

The 14 named parts of [recruit.glb](recruit.glb) and their [pivots](rig.json) produce the two still guides. The same hierarchy with M2's revised boot and pouch fit drives the fall. The script checks that the original two guides in `source/` can be reproduced. Both cameras look down 40°. The model screenshot includes a clay view between the two painted directions.

| View | Brim | Grip | Lead sole |
| --- | --- | --- | --- |
| Straight | 40,46 | 38,62 | 44,74 |
| Diagonal | 38,46 | 31,59 | 41,74 |

For a new view, rotate the guide before rendering and repaint it beside a known view. Trace the visible gear after painting. The matching bare edit supplies only covered pixels. Stack the drawings from `layers/` at the origin in the order body, weapon, helmet. B uses the same attachments with its own textures.

For another animation, set contact times on the rig and export up to nine 80 px poses per edit. Compare each new head with its guide. Repaint once, then keep the accepted keys. `repaint.py` places the damage at the moving temple. The loose pieces follow their own paths. Use the same keys for all units with this build, replacing only areas where their equipment differs. For a family of 30, the cost risk is redrawing every pose for a new build or a new type of fall. Bake compact flat clips after checking each assembled stack.
