# Rigid hierarchy

[recruit.glb](recruit.glb) holds 14 named meshes. [rig.json](rig.json) records the parent and pivot of each. The GLB has no embedded animation. [collapse.py](../collapse.py) evaluates those joints. X runs right, Y forward, Z up. The camera looks down 40°. Rotate the whole figure 45° to its left for the diagonal.

1. [carve.py](../carve.py) reads the exposed body and attachments from M4. Mask each visible region, align the two views and intersect their signed distances. Limit thickness by distance to the contour. Extract a surface with marching cubes. The prop uses its oblique outline and observed shoulder and grip line. There are no primitive body parts.
2. [bake.py](../bake.py) samples the actual surfaces, keeps the nearest sample, shades it and applies the palette. The two photos are registered texture projections. Face and brim use the nearer view to avoid a double eye. Turn the camera to request another view and paint the unseen part if it stretches. A new back view will need a third painting.
3. Render bare, held, then dressed. Store each change with its outline in the layer above. Stack body, weapon, helmet from (0,0) without offsets. The script tests the reconstruction.
4. For a new action key the pelvis, neck, shoulders and boots. The arms swing toward separate landing points. The held drawing yields to a complete prop on release. The wound is a pixel overlay on the projected head. The chest and boots have extra shading on the previously hidden surfaces.

For 30 units keep one source per build, replace equipment by node name and repeat the same joints and views. Check contacts and silhouettes at the phone scale. Bake the clips once. No part of this script runs on the phone.
