# Recruit art studies for #215

![Four independent recruit candidates](contest/compare.png)

[Owner’s working visual brief](visual-direction.md)

The approved 2D front and diagonal remain the visual targets. Yaroslav selected the [original Astra model](contest/astra/model.blend) as the starting point for this study. The decision on a production pipeline is open.

| Study | Review material |
| --- | --- |
| Visual direction | [Battlefield concept](concept.png) |
| Initial rotation and procedural rebuild | [16-direction turntable](rotation/turn.gif), [rotation atlas](rotation/atlas.png), [second prototype](recruit-v2/comparison.png) |
| Independent models | [Shared brief](contest/brief.md), [Astra](contest/astra/studio.png), [Terra](contest/terra/studio.png), [Opus PR #224](https://github.com/yaron1mo/treeline/pull/224), [Sonnet-requested PR #225](https://github.com/yaron1mo/treeline/pull/225). The team could not independently verify which Claude model created the geometry for #225. |
| Rejected detail pass | [Studio view](astra-recruit-field/model-review.jpg), [2D comparison](astra-recruit-field/comparison.png). The owner preferred the earlier Astra proportions. |
| Geometry fit | [First pass](astra-fit-pass1/model.blend), [subsequent muzzle and grip experiment](astra-fit/model.blend) |

## Silhouette review

The score is intersection over union after alignment by bounding box. It measures the contour. The face, grip, and clothing need visual review at 80 × 80.

| Candidate | Front | Diagonal |
| --- | --- | --- |
| Astra baseline | [0.857](review/astra-front.png) | [0.755](review/astra-diagonal.png) |
| First fit, last published to the live viewer | [0.894](astra-fit-pass1/overlay-front.png) | [0.826](astra-fit-pass1/overlay-diagonal.png) |
| Muzzle and grip experiment | [0.888](astra-fit/overlay-front.png) | [0.819](astra-fit/overlay-diagonal.png) |

Open either fit scene in Blender to inspect the model. The next art review concerns the snout under the helmet rim, the sleeve volume and the position of both hands on the weapon. Each candidate includes the working source scripts.

## Reproduce the review

From this directory launch the local viewer with `python3 live/server.py` and open port 3000. It displays the first fit. To preview a revision, copy its rendered PNGs into `live/renders/` using the same names. Pages check for changes every three seconds.

The fitting experiment used Blender 4.3.2 and Python with Pillow and NumPy. Run `blender -b contest/astra/model.blend -P astra-fit/fit.py` to build the later experiment, then `sh astra-fit/check.sh` to generate its sprites and overlays. Set `BLENDER_IMAGE_TO_3D` to the skill folder before running the checks. The two reference PNGs in recruit-v2 are the inputs used for these measurements.

The workspace used [blender-image-to-3d at f5a1a73](https://github.com/majidmanzarpour/blender-game-skills/tree/f5a1a73/skills/blender-image-to-3d), the [Blender skill pack at 904f095](https://github.com/arjun988/blender-skills/tree/904f095), and [MCP for Blender at 7bb4106](https://github.com/ahujasid/mcp-for-blender/tree/7bb4106). Their repositories include installation instructions for Codex and Claude. The local viewer uses standard Python.
