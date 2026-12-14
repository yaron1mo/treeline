"""Small sprite stacking library for Treeline attackers.

A model is a set of parts. A part is a dict {(x, y, z): (r, g, b)} with a pivot.
Front of every model is +x. Each z level is one slice (1 px).
Parts can turn apart from the body (turret, rotor).
"""
import math
from PIL import Image

P = {
    "ink": (0x26, 0x20, 0x17), "dark": (0x3c, 0x32, 0x28), "dark2": (0x38, 0x31, 0x25),
    "track": (0x5b, 0x44, 0x3a), "hull": (0x6b, 0x53, 0x43), "hullT": (0x78, 0x65, 0x4a),
    "fender": (0x5a, 0x46, 0x32), "dome": (0x8a, 0x6d, 0x4c), "hi": (0xa5, 0x8e, 0x78),
    "pink": (0xac, 0x7a, 0x5d), "pinkL": (0xc4, 0x8f, 0x72), "nose": (0x4e, 0x35, 0x2c),
    "tail": (0x78, 0x5a, 0x3c),
    "g1": (0x48, 0x40, 0x2e), "g2": (0x5f, 0x58, 0x3a), "g3": (0x7a, 0x70, 0x4c),
    "sand": (0x9a, 0x84, 0x5e), "sandL": (0xb4, 0x9e, 0x74), "glass": (0x2e, 0x36, 0x34),
    "glassH": (0x5a, 0x6a, 0x62), "metal": (0x55, 0x55, 0x4e), "metalL": (0x80, 0x7e, 0x72),
    "tyre": (0x2a, 0x26, 0x22), "rust": (0x84, 0x5a, 0x3a),
}
BG = (0x67, 0x7a, 0x4b, 255)
SQUASH = 0.72


class Part:
    def __init__(self, pivot=(0.0, 0.0), offset=(0.0, 0.0)):
        self.v = {}
        self.pivot = pivot      # model x, y the part turns around
        self.offset = offset    # pivot position relative to the body pivot

    def put(self, x, y, z, c):
        self.v[(int(x), int(y), int(z))] = P[c] if isinstance(c, str) else c

    def box(self, x0, x1, y0, y1, z0, z1, c):
        for z in range(z0, z1):
            for y in range(y0, y1):
                for x in range(x0, x1):
                    self.put(x, y, z, c(x, y, z) if callable(c) else c)

    def ellipsoid(self, cx, cy, cz, rx, ry, rz, c, z_min=None):
        for z in range(int(cz - rz), int(cz + rz) + 1):
            if z_min is not None and z < z_min:
                continue
            for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                    d = ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 + ((z + .5 - cz) / rz) ** 2
                    if d <= 1:
                        self.put(x, y, z, c(x, y, z) if callable(c) else c)

    def wheel(self, cx, y0, y1, r, cz):
        """A wheel seen from the side: a disc in the x-z plane, y0..y1 wide."""
        for z in range(int(cz - r), int(cz + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                d = (x + .5 - cx) ** 2 + (z + .5 - cz) ** 2
                if d <= r * r:
                    for y in range(y0, y1):
                        hub = d <= (r * 0.4) ** 2 and y in (y0, y1 - 1)
                        self.put(x, y, z, "metalL" if hub else "tyre")

    def ring(self, z, color="ink"):
        """Darken the edge of slice z (a seam between two parts)."""
        pts = {(x, y) for (x, y, zz) in self.v if zz == z}
        for (x, y) in pts:
            if any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                self.put(x, y, z, color)

    def layers(self):
        out = {}
        for (x, y, z), c in self.v.items():
            out.setdefault(z, {})[(x, y)] = c
        return out


def camo(a="g1", b="g2", c="sand", seed=0):
    """Blotchy camo: patches about 4 px wide."""
    def f(x, y, z):
        u = x + 3 * math.sin((y + seed) * 0.5)
        v = y + 3 * math.sin((x + seed) * 0.4)
        h = ((int(u) // 7) * 73 + (int(v) // 6) * 151 + (z // 5) * 29 + seed * 17) % 7
        return c if h == 0 else (b if h in (1, 2, 3) else a)
    return f


def pig_head(part, cx, cy, cz, helmet="g2", r=3.2):
    """Small pig crew head with a helmet and a forward snout (+x)."""
    part.ellipsoid(cx, cy, cz, r, r, r, "pink")
    part.ellipsoid(cx, cy, cz + 1.2, r + .4, r + .4, r * .75, helmet, z_min=int(cz))
    part.box(int(cx + r - 1), int(cx + r + 1), int(cy - 1), int(cy + 2), int(cz - 1), int(cz + 1), "pinkL")
    part.put(cx + r, cy - 1, cz, "nose")
    part.put(cx + r, cy + 1, cz, "nose")
    for s in (-1, 1):
        part.put(cx - 1, cy + s * (r + 1), cz, "pink")


def draw(parts, canvas, ox, oy, angles, lift=0, shade=True, reach=40):
    """Draw parts. angles: one heading per part (degrees). lift: px above ground."""
    px = canvas.load()
    cw, ch = canvas.size
    body = parts[0]
    zs = sorted({z for p in parts for z in p.layers()})
    zmin, zmax = zs[0], zs[-1]
    cache = [p.layers() for p in parts]
    for z in zs:
        k = 0.76 + 0.24 * (z - zmin) / max(1, zmax - zmin) if shade else 1.0
        for p, L, deg in zip(parts, cache, angles):
            if z not in L:
                continue
            sl = L[z]
            a = math.radians(deg)
            ca, sa = math.cos(a), math.sin(a)
            hb = math.radians(angles[0])
            bx = p.offset[0] * math.cos(hb) - p.offset[1] * math.sin(hb)
            by = p.offset[0] * math.sin(hb) + p.offset[1] * math.cos(hb)
            for sy in range(-reach, reach + 1):
                for sx in range(-reach, reach + 1):
                    wx, wy = sx - bx, sy / SQUASH - by
                    mx = wx * ca + wy * sa + p.pivot[0]
                    my = -wx * sa + wy * ca + p.pivot[1]
                    c = sl.get((int(math.floor(mx)), int(math.floor(my))))
                    if c is None:
                        continue
                    X, Y = ox + sx, oy + sy - z - lift
                    if 0 <= X < cw and 0 <= Y < ch:
                        px[X, Y] = (int(c[0] * k), int(c[1] * k), int(c[2] * k), 255)


def shadow(parts, canvas, ox, oy, angles, soft=False):
    """Ground shadow: the body footprint, darkened, 2 px down-right."""
    px = canvas.load()
    cw, ch = canvas.size
    foot = {}
    for p, deg in zip(parts, angles):
        a = math.radians(deg)
        hb = math.radians(angles[0])
        bx = p.offset[0] * math.cos(hb) - p.offset[1] * math.sin(hb)
        by = p.offset[0] * math.sin(hb) + p.offset[1] * math.cos(hb)
        for (x, y, z) in p.v:
            mx, my = x + .5 - p.pivot[0], y + .5 - p.pivot[1]
            wx = mx * math.cos(a) - my * math.sin(a) + bx
            wy = mx * math.sin(a) + my * math.cos(a) + by
            foot[(int(round(wx)) + 2, int(round(wy * SQUASH)) + 2)] = 1
    f = 0.82 if soft else 0.7
    for (sx, sy) in foot:
        X, Y = ox + sx, oy + sy
        if 0 <= X < cw and 0 <= Y < ch:
            r, g, b, _ = px[X, Y]
            if (r, g, b) == BG[:3]:
                px[X, Y] = (int(r * f), int(g * f), int(b * f), 255)


def outline(canvas):
    px = canvas.load()
    w, h = canvas.size
    sh = tuple(int(v * 0.7) for v in BG[:3])
    sh2 = tuple(int(v * 0.82) for v in BG[:3])
    ground = {BG[:3], sh, sh2}
    edge = []
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if px[x, y][:3] in ground:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if px[x + dx, y + dy][:3] not in ground:
                        edge.append((x, y))
                        break
    for x, y in edge:
        px[x, y] = P["ink"] + (255,)


def frame(parts, size, angles, lift=0, scale=4, reach=40):
    c = Image.new("RGBA", size, BG)
    ox, oy = size[0] // 2, size[1] // 2 + 10 + lift // 2
    shadow(parts, c, ox, oy, angles, soft=lift > 0)
    draw(parts, c, ox, oy, angles, lift=lift, reach=reach)
    outline(c)
    return c.resize((size[0] * scale, size[1] * scale), Image.NEAREST)


def save_gif(frames, path, ms=70):
    pf = [f.convert("P", palette=Image.ADAPTIVE) for f in frames]
    pf[0].save(path, save_all=True, append_images=pf[1:], duration=ms, loop=0)
