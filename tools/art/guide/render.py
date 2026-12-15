"""Render orthographic guides. Run from any directory."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
import trimesh

from block import tank

VISUAL = Path(__file__).resolve().parents[3] / "docs/design/visual"
DEFAULT = VISUAL / "camera-test"
YAWS = {0: "straight", 45: "diagonal", 90: "side"}


def camera(angle, yaw):
    """Use X right, Y south, Z up. Return right, down and near."""
    a, b = np.radians([angle, yaw])
    c, s = np.cos(b), np.sin(b)
    return np.array([[c, -s, 0],
                     [s*np.sin(a), c*np.sin(a), -np.cos(a)],
                     [s*np.cos(a), c*np.cos(a), np.sin(a)]])


def raster(tri, tones, size):
    """Test pixel centres in each triangle. Keep the nearest surface."""
    z = np.full(size * size, -np.inf)
    colour = np.zeros(size * size, np.uint8)
    lo = np.ceil(tri[:, :, :2].min(axis=1)).astype(int)
    wh = np.floor(tri[:, :, :2].max(axis=1)).astype(int) - lo + 1
    counts = wh.prod(axis=1)
    ids = np.flatnonzero(counts)
    # Limit the space for large faces. Most small faces have no samples.
    groups = counts[ids].cumsum() // 150000
    for group in np.split(ids, np.flatnonzero(np.diff(groups)) + 1):
        if not len(group):
            continue
        n = counts[group]
        idx = np.repeat(group, n)
        k = np.arange(len(idx)) - np.repeat(n.cumsum() - n, n)
        x = lo[idx, 0] + k % wh[idx, 0]
        y = lo[idx, 1] + k // wh[idx, 0]
        p, q, r = tri[idx].transpose(1, 2, 0)
        u, v = q - p, r - p
        d = u[0]*v[1] - u[1]*v[0]
        dx, dy = x - p[0], y - p[1]
        with np.errstate(divide="ignore", invalid="ignore"):
            a = (dx*v[1] - dy*v[0]) / d
            b = (dy*u[0] - dx*u[1]) / d
            inside = (abs(d) > 1e-10) & (a >= -1e-8) & (b >= -1e-8) & (a+b <= 1+1e-8)
            depth = (p[2] + a*u[2] + b*v[2])[inside]
        pixel = (x + size*y)[inside]
        np.maximum.at(z, pixel, depth)
        visible = depth == z[pixel]
        colour[pixel[visible]] = tones[idx[inside][visible]]
    return colour.reshape(size, size)


def render(mesh, spec, angle, yaw, root):
    size, scale = spec["size"], spec["scale"]
    basis = camera(angle, yaw)
    points = spec["points"]
    # Set the lowest point on the ground plane at the contact row.
    verts = np.asarray(mesh.vertices)
    projected = verts @ basis.T * scale
    ground = projected[np.isclose(verts[:, 2], verts[:, 2].min(), atol=.02)]
    shift = np.array([(size-1 - projected[:, 0].min() - projected[:, 0].max())/2,
                      spec["row"] - ground[:, 1].max(), 0])
    # Leave space for items that project past the feet at steep angles.
    shift[1] = np.clip(shift[1], 1 - projected[:, 1].min(), size-2 - projected[:, 1].max())
    projected += shift
    if projected[:, :2].min() < 0 or projected[:, :2].max() > size-1:
        raise ValueError(f"{spec['name']} {angle} {yaw}: increase size or change row")
    normals = mesh.face_normals @ basis.T
    light = np.array([-.46, -.65, .60])
    tones = (95 + 116*np.maximum(0, normals @ light) + 32*normals[:, 2]).astype("uint8")
    gray = raster(projected[mesh.faces], tones, size)
    mask = (gray > 0).astype("uint8") * 255
    folder = root / f"{angle:g}" / "guides"
    folder.mkdir(parents=True, exist_ok=True)
    view = YAWS.get(yaw, f"yaw{yaw:g}")
    name = f"{spec['name']}_{view}"
    Image.fromarray(np.dstack((gray, gray, gray, mask))).save(folder / (name+".png"))
    Image.fromarray(mask).save(folder / (name+"_mask.png"))
    points_px = {key: (basis @ xyz * scale + shift)[:2].round(3).tolist()
                 for key, xyz in points.items()}
    info = dict(elevation=angle, yaw=yaw, size=size, scale=scale,
                offset=shift[:2].round(3).tolist(), points=points_px)
    (folder / (name+".json")).write_text(json.dumps(info, indent=2)+"\n", encoding="utf8")


def run(spec, angles, yaws, root):
    # Apply all node transforms. Each input must use the axes in camera().
    mesh = trimesh.load_scene(spec["mesh"], process=False).to_mesh()
    for a in angles:
        for b in yaws or spec["yaws"]:
            render(mesh, spec, a, b, root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--angles", type=float, nargs="+", default=[40, 50, 60])
    parser.add_argument("--yaws", type=float, nargs="+")
    parser.add_argument("--out", type=Path, default=DEFAULT)
    parser.add_argument("--spec", type=Path, help="Use a JSON file for another mesh.")
    args = parser.parse_args()
    if args.spec:
        spec = json.loads(args.spec.read_text(encoding="utf8"))
        spec["mesh"] = args.spec.parent / spec["mesh"]
        run(spec, args.angles, args.yaws, args.out)
        return
    with TemporaryDirectory() as temp:
        path = Path(temp) / "old_tank.obj"
        tank(path)
        for spec in [
            dict(name="recruit", mesh=VISUAL / "style-test/astra/M2/recruit.glb",
                 size=80, row=74, scale=1, yaws=[0, 45],
                 points=dict(ground_contact=[4.196, .932, -.196],
                             head_top=[-.404, .307, 61.008],
                             helmet_top=[.600, 3.143, 68.301])),
            dict(name="old_tank", mesh=path, size=176, row=136, scale=108/6.5,
                 yaws=[0, 45, 90], points=dict(ground_contact=[1.32, 0, 0],
                                              base_center=[0, 0, 0],
                                              turret_pivot=[0, .38, 1.36])),
        ]:
            run(spec, args.angles, args.yaws, args.out)


if __name__ == "__main__":
    main()
