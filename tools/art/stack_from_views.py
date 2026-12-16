"""Build sprite-stack slices from drawn orthographic views (a "visual hull").

Input folder holds, per part (hull, turret, body):
  <part>_top.png        straight down; front (+x) points right; image row 0 = the left side (y = 0)
  <part>_side_left.png  from the left; front points right; image row 0 = the top
  <part>_front.png      from the front; image column 0 = the vehicle's right side
  <part>_back.png       from the back; image column 0 = the vehicle's left side
1 px = 1 voxel. A voxel is kept when all views see something at its place.
Each outside face takes its colour from the view that looks at it.

Usage:
  python3 tools/art/stack_from_views.py <views_dir> <out_dir> [elevation_deg=60]
  python3 tools/art/stack_from_views.py --selftest <out_dir>
"""
import math
import os
import sys
from PIL import Image

BG = (0x67, 0x7a, 0x4b, 255)


def load(path):
    if not os.path.exists(path):
        return None
    im = Image.open(path).convert("RGBA")
    return im


def carve(views):
    top, side, front, back = (views.get(k) for k in ("top", "side_left", "front", "back"))
    L, D = top.size
    H = side.size[1]
    tp, sp = top.load(), side.load()
    fp = front.load() if front else None
    bp = back.load() if back else None
    solid = set()
    for x in range(L):
        for y in range(D):
            if tp[x, y][3] < 128:
                continue
            for z in range(H):
                if sp[x, H - 1 - z][3] < 128:
                    continue
                if fp and fp[D - 1 - y, H - 1 - z][3] < 128:
                    continue
                solid.add((x, y, z))
    vox = {}
    for (x, y, z) in solid:
        if (x, y, z + 1) not in solid:
            c = tp[x, y]
        elif (x + 1, y, z) not in solid and fp:
            c = fp[D - 1 - y, H - 1 - z]
        elif (x - 1, y, z) not in solid and bp:
            c = bp[y, H - 1 - z]
        elif (x, y - 1, z) not in solid or (x, y + 1, z) not in solid:
            c = sp[x, H - 1 - z]
        else:
            c = tp[x, y]
        if c[3] < 128:              # the view has a hole here: take the nearest view that has colour
            c = sp[x, H - 1 - z] if sp[x, H - 1 - z][3] >= 128 else tp[x, y]
        vox[(x, y, z)] = c[:3]
    return vox, (L, D, H)


def render(parts, size, elevation=60.0, scale=3, light=True):
    """parts: list of (vox, pivot(x, y), offset(x, y), heading_deg). Returns an RGBA image."""
    W, Hh = size
    img = Image.new("RGBA", (W, Hh), BG)
    px = img.load()
    squash = math.sin(math.radians(elevation))
    zstep = math.cos(math.radians(elevation))
    ox, oy = W // 2, int(Hh * 0.62)
    zbuf = {}
    for vox, pivot, offset, deg in parts:
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        for (x, y, z), c in vox.items():
            # rotate the voxel centre, then project; draw a 2 x 2 dot so the rotated stack has no holes
            mx, my = x + .5 - pivot[0] + offset[0], y + .5 - pivot[1] + offset[1]
            wx = mx * ca - my * sa
            wy = mx * sa + my * ca
            sx = ox + wx
            sy = oy + wy * squash - z * zstep
            depth = wy * zstep + z * squash          # larger = nearer to the camera
            f = 1.0
            if light:
                top = (x, y, z + 1) not in vox
                f = 1.08 if top else 0.86
            col = (min(255, int(c[0] * f)), min(255, int(c[1] * f)), min(255, int(c[2] * f)), 255)
            for dx in (0, 1):
                for dy in (0, 1):
                    X, Y = int(sx) + dx, int(sy) + dy
                    if 0 <= X < W and 0 <= Y < Hh and depth >= zbuf.get((X, Y), -1e9):
                        zbuf[(X, Y)] = depth
                        px[X, Y] = col
    # outline
    edge = []
    for (X, Y) in zbuf:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (X + dx, Y + dy) not in zbuf and 0 <= X + dx < W and 0 <= Y + dy < Hh:
                edge.append((X + dx, Y + dy))
    for X, Y in edge:
        px[X, Y] = (0x26, 0x20, 0x17, 255)
    return img.resize((W * scale, Hh * scale), Image.NEAREST)


def views_of(vox, dims):
    """Make the 4 ortho views of a voxel model (used by the self test)."""
    L, D, H = dims
    out = {k: Image.new("RGBA", s, (0, 0, 0, 0)) for k, s in
           (("top", (L, D)), ("side_left", (L, H)), ("front", (D, H)), ("back", (D, H)))}
    for (x, y, z), c in sorted(vox.items(), key=lambda t: t[0][2]):
        out["top"].putpixel((x, y), c + (255,))
    for (x, y, z), c in sorted(vox.items(), key=lambda t: -t[0][1]):
        out["side_left"].putpixel((x, H - 1 - z), c + (255,))
    for (x, y, z), c in sorted(vox.items(), key=lambda t: t[0][0]):
        out["front"].putpixel((D - 1 - y, H - 1 - z), c + (255,))
    for (x, y, z), c in sorted(vox.items(), key=lambda t: -t[0][0]):
        out["back"].putpixel((y, H - 1 - z), c + (255,))
    return out


def gif(parts_fn, path, frames=36, elevation=60.0):
    fr = [render(parts_fn(i * 360.0 / frames), (180, 150), elevation) for i in range(frames)]
    pf = [f.convert("P", palette=Image.ADAPTIVE) for f in fr]
    pf[0].save(path, save_all=True, append_images=pf[1:], duration=80, loop=0)


def build_dir(vdir):
    parts = {}
    for part in ("hull", "turret", "body"):
        views = {k: load(os.path.join(vdir, f"{part}_{k}.png")) for k in ("top", "side_left", "front", "back")}
        if views["top"] is not None and views["side_left"] is not None:
            parts[part] = carve(views)
    return parts


def selftest(out):
    sys.path.insert(0, os.path.dirname(__file__))
    import stack_tank as T
    hl, tl = T.new_layers(), T.new_layers()
    T.build_hull(hl)
    T.build_turret(tl)
    os.makedirs(out, exist_ok=True)
    built = {}
    for name, layers in (("hull", hl), ("turret", tl)):
        vox = {}
        for z, L in enumerate(layers):
            for (x, y), c in L.items():
                for a in range(2):                 # 2x, as the drawn views will be
                    for b in range(2):
                        for e in range(2):
                            vox[(x * 2 + a, y * 2 + b, z * 2 + e)] = c
        dims = (104, 60, 38)
        v = views_of(vox, dims)
        for k, im in v.items():
            im.save(f"{out}/{name}_{k}.png")
        built[name] = carve(v)[0]
    hull, tur = built["hull"], built["turret"]

    def parts(deg):
        return [(hull, (43, 29), (0, 0), deg), (tur, (43, 29), (0, 0), deg)]
    gif(parts, f"{out}/selftest-360-60deg.gif", elevation=60)
    render(parts(90), (180, 150), 60).save(f"{out}/selftest-front-60deg.png")
    render(parts(90), (180, 150), 45).save(f"{out}/selftest-front-45deg.png")


if __name__ == "__main__":
    if sys.argv[1] == "--selftest":
        selftest(sys.argv[2])
    else:
        vdir, out = sys.argv[1], sys.argv[2]
        el = float(sys.argv[3]) if len(sys.argv) > 3 else 60.0
        os.makedirs(out, exist_ok=True)
        parts = build_dir(vdir)
        name = os.path.basename(os.path.normpath(vdir))
        for part, (vox, dims) in parts.items():
            print(part, dims, len(vox), "voxels")

        def pf(deg):
            res = []
            for part, (vox, dims) in parts.items():
                res.append((vox, (dims[0] / 2.0, dims[1] / 2.0), (0, 0), deg))
            return res
        gif(pf, f"{out}/{name}-360-{int(el)}deg.gif", elevation=el)
