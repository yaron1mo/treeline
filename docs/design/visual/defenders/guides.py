"""Build the five orthographic reference views for each infantry kit."""
import json
from pathlib import Path
import sys
import tempfile

import numpy as np
from PIL import Image
import trimesh

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[3] / "tools/art/guide"))
import render


def model(role, rear=False):
    heavy = role == "machine_gun"
    scout = role == "sniper"
    marks = role == "marksman"
    parts = []

    def shape(center, radii, box=False, tilt=0):
        mesh = (trimesh.creation.box(extents=[2]*3) if box
                else trimesh.creation.icosphere(subdivisions=2))
        mesh.apply_scale(radii)
        mesh.apply_transform(trimesh.transformations.rotation_matrix(
            np.radians(tilt), [0, 0, 1]))
        mesh.apply_translation(center)
        parts.append(mesh)

    bulk = 2 if heavy else 0
    shape((0, 0, 20), (12+bulk, 9+bulk, 15))
    shape((0, -8, 21), (10+bulk, 4+bulk, 10))
    for sign in (-1, 1):
        x = sign * (6+bulk)
        y = sign * 3
        shape((x, y, 9), (5, 5, 8))
        shape((x, y+1, 3.5), (4.5, 5.8, 3.4))
        shape((x, y+1, 1), (3.4, 5, 1), True)
        shape((sign*(11+bulk), 0, 16), (4, 5, 5))
        shape((sign*(11+bulk), 3, 25), (5.5+bulk, 7, 7))
        shape((sign*(10+bulk), 9, 24), (5+bulk, 7, 5))
        shape((sign*(7+bulk), 13, 25), (5, 5, 4))
    shape((0, 2, 39), (13, 12, 12.5))
    radius = 15 + heavy + 2*scout
    shape((0, 0, 44), (radius, 14.8, 13))
    shape((0, 4, 38), (radius, 13.5, 3.5))
    if role != "rifle_squad":
        for sign in (-1, 1):
            shape((sign*14, 1, 39), (3.4, 5, 5.5))
    if heavy:
        shape((0, 12, 47), (6, 4, 4), True)
        shape((-13, 8, 20), (5, 5, 5), True)
    if scout:
        for i in range(16):
            t = np.pi*i/8
            shape((15*np.sin(t), 14*np.cos(t), 40+i%3), (3, 3, 5))
    # Keep one forward axis for both rear projections. Units are art pixels.
    if rear:
        reach = 42 if scout else 39 if heavy else 37 if marks else 34
        start, end = (-9, 15, 36.5), (-9, reach, 36.5)
        shape((-9, 12, 36.5), (3+heavy, 10, 3), True)
    else:
        reach = 39 if scout else 33 if heavy else 29 if marks else 24
        shape((4, 10, 26), (3+heavy, 12, 3.2+heavy), True, 12)
        shape((3, 16, 26), (2.5+heavy, 7, 3), True, 12)
        start = (3, 15, 26)
        end = (2-0.15*(reach-20), reach, 26+3*scout)
        if marks or scout:
            shape((4, 13, 30), (2, 6, 2), True, 12)
    bar = trimesh.creation.cylinder(radius=1.65+0.65*heavy,
                                    segment=[start, end])
    parts.append(bar)
    mesh = trimesh.util.concatenate(parts)
    mesh.vertices[:, 2] *= 1.045
    return mesh, dict(
        crown=[0, 0, 59.565], head=[0, 0, 45.98], face=[0, 13, 36.575],
        belt=[0, 0, 15.675], tip=[*end[:2], end[2]*1.045])


def export(role, temp):
    poses = (model(role), model(role, rear=True))
    out = ROOT / role / "guide"
    out.mkdir(parents=True, exist_ok=True)
    for yaw, name in enumerate(("s", "sw", "w", "nw", "n")):
        angle = yaw * 45
        mesh, points = poses[name in ("nw", "n")]
        spec = dict(name="kit", size=80, scale=1, row=74.85, points=points)
        render.render(mesh, spec, 40, angle, temp)
        stem = "kit_" + render.YAWS.get(angle, f"yaw{angle}")
        src = temp / "40/guides" / stem
        info = json.loads(src.with_suffix(".json").read_text())
        with Image.open(src.with_suffix(".png")) as im:
            im.save(out / (name + ".png"))
            print(role, name, im.getbbox(), info["points"]["head"], info["points"]["tip"])
        (out / (name + ".json")).write_text(json.dumps(info, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        for role in ("rifle_squad", "marksman", "sniper", "machine_gun"):
            export(role, Path(folder))
