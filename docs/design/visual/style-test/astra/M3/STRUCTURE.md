# One volume per moving piece

[recruit.vox](recruit.vox) and [B/recruit.vox](B/recruit.vox) each contain 14 named objects in a shared 80-cube workspace. [blocks.py](../blocks.py) samples the actual M2 surface, fills enclosed cells and paints the volumes. The code creates both the VOX files and the renders from the same cells. The editor uses inverted Y and a four-cell floor offset. The rig uses the source axes.

A cube has one palette index. Sample the exposed faces and combine the face direction with the local average normal. This damps bright specks as the unit turns. Rotate the volumes together to add a view. In each direction, render bare, held, then dressed. Use differences for the weapon and helmet layers, both at (0,0) above the body.

The joints live in [the M2 hierarchy](../M2/rig.json). Transform each object's face samples around its pivot. Keep the original cells intact across the whole animation. For a new action change the keys in [collapse.py](../collapse.py). For another unit swap the helmet, sleeves and pack volumes and repaint their palette. With 30 units, repeat the silhouette and hand checks after every gear change. A new build needs a new set of volumes. Bake flat sprites for the game.
