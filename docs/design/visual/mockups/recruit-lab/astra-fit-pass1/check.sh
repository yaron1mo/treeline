#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 sprites.py
review=${BLENDER_IMAGE_TO_3D:?Set BLENDER_IMAGE_TO_3D to the blender-image-to-3d skill directory}/scripts/compose_review.py
for pair in '0 front' '1 diagonal'; do
    set -- $pair
    python3 "$review" --ref "../recruit-v2/ref$1.png" --render "$2.png" --out "overlay-$2.png" --measure --gameplay-px 54
done
