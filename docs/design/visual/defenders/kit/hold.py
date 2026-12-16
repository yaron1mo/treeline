"""Make the 2 south guides. Keep the camera and the anchors of each original pose."""
import json
import sys

import numpy as np
from PIL import Image
import trimesh

from generator import ROOT, load

sys.path.insert(0, str(ROOT.parents[4] / "tools/art/guide"))
from render import camera, raster


def model(marksman):
    parts = []

    def oval(center, radii, box=False):
        mesh = (trimesh.creation.box(extents=[2] * 3) if box
                else trimesh.creation.icosphere(subdivisions=2))
        mesh.apply_scale(radii)
        mesh.apply_translation(center)
        parts.append(mesh)

    # Use the same body, boots and head as the 5 original guides.
    oval((0, 0, 20), (12, 9, 15))
    oval((0, -8, 21), (10, 4, 10))
    for sign in (-1, 1):
        x, y = sign * 6, sign * 3
        oval((x, y, 9), (5, 5, 8))
        oval((x, y+1, 3.5), (4.5, 5.8, 3.4))
        oval((x, y+1, 1), (3.4, 5, 1), True)
        oval((sign*11, 0, 16), (4, 5, 5))
        oval((sign*11, 3, 25), (5.5, 7, 7))
        oval((sign*11, 9, 23+sign), (5, 6, 5))
        if marksman:
            oval((sign*14, 1, 39), (3.4, 5, 5.5))
    oval((0, 2, 39), (13, 12, 12.5))
    oval((0, 0, 44), (15, 14.8, 13))
    oval((0, 4, 38), (15, 13.5, 3.5))

    # All lengths are in art pixels. Keep the hands on the same diagonal.
    start = np.array([11, 10, 28])
    step = np.array([-1, .44, -.20])
    end = start + step * (36 if marksman else 31)
    parts.append(trimesh.creation.cylinder(radius=1.5, segment=[start, end]))
    parts.append(trimesh.creation.cylinder(radius=3, segment=[start, start + step*21]))
    if marksman:
        offset = np.array([0, -1, 4])
        parts.append(trimesh.creation.cylinder(radius=1.8, segment=[
            start + step*6 + offset, start + step*15 + offset]))
    points = {"tip": end}
    for name, distance in (("left_glove", 19), ("right_glove", 7)):
        center = start + step*distance + [0, 2, -2]
        oval(center, (3.5, 3.5, 3.5))
        points[name] = center
    mesh = trimesh.util.concatenate(parts)
    mesh.vertices[:, 2] *= 1.045
    return mesh, points


def export(body):
    mesh, points = model(body == "marksman")
    spec = load(ROOT.parent / body / "guide/s.json")
    # The longer outline must not move the centre of the helmet.
    basis = camera(spec["elevation"], spec["yaw"])
    shift = np.array([*spec["offset"], 0])
    projected = mesh.vertices @ basis.T + shift
    normals = mesh.face_normals @ basis.T
    light = np.array([-.46, -.65, .60])
    tones = (95 + 116*np.maximum(0, normals @ light) + 32*normals[:, 2]).astype("uint8")
    gray = raster(projected[mesh.faces], tones, spec["size"])
    for name, point in points.items():
        xy = basis @ (point * [1, 1, 1.045]) + shift
        spec["points"][name] = xy[:2].round(3).tolist()
    folder = ROOT / "guides" / body
    folder.mkdir(parents=True, exist_ok=True)
    mask = (gray > 0).astype("uint8") * 255
    Image.fromarray(np.dstack((gray, gray, gray, mask))).save(folder / "s.png")
    (folder / "s.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    for name in ("rifle_squad", "marksman"):
        export(name)
