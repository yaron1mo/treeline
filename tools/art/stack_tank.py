"""Sprite stacking prototype: the old tank as horizontal slices.

Builds the tank as 18 top-down slices (1 px each) in the approved
old_tank palette, then draws the stack at any angle. The turret can turn
apart from the hull. Output: slices sheet, a 360 degree GIF and a drive GIF.

Usage: python3 tools/art/stack_tank.py <out_dir>
"""
import math
import random
import sys
from PIL import Image

PAL = {
    "ink": (0x26, 0x20, 0x17), "dark": (0x3c, 0x32, 0x28), "dark2": (0x38, 0x31, 0x25),
    "track": (0x5b, 0x44, 0x3a), "hull": (0x6b, 0x53, 0x43), "hullT": (0x78, 0x65, 0x4a),
    "fender": (0x5a, 0x46, 0x32), "dome": (0x8a, 0x6d, 0x4c), "hi": (0xa5, 0x8e, 0x78),
    "pink": (0xac, 0x7a, 0x5d), "nose": (0x4e, 0x35, 0x2c), "tail": (0x78, 0x5a, 0x3c),
}
W, D = 52, 30          # slice size: x = length (front is +x), y = width
H = 19                 # number of slices


def new_layers():
    return [dict() for _ in range(H)]


def put(L, z, x, y, c):
    if 0 <= z < H and 0 <= x < W and 0 <= y < D:
        L[z][(x, y)] = PAL[c] if isinstance(c, str) else c


def build_hull(L):
    # tracks: dark grey-brown, road wheels on the outer side, tread links on top
    for z in range(0, 6):
        for x in range(1, 43):
            for y0 in (1, 22):
                for y in range(y0, y0 + 7):
                    if z in (0, 5) and x in (1, 42):
                        continue
                    outer = y in (1, 28)
                    if z == 5:
                        c = "ink" if x % 3 == 0 else "dark2"
                    elif outer and 1 <= z <= 3 and (x - 3) % 6 in (0, 1, 2, 3):
                        c = "track" if (x - 3) % 6 in (1, 2) else "dark"
                    else:
                        c = "ink" if (x + z) % 3 == 0 else "dark2"
                    put(L, z, x, y, c)
    # hull: sloped front glacis, sloped rear, side skirts
    for z in range(3, 10):
        front = 40 - max(0, z - 5) * 2
        rear = 3 + max(0, z - 7)
        for x in range(rear, front):
            for y in range(7, 23):
                if z == 9:
                    c = "hullT" if (x + y) % 11 else "hi"
                elif x >= front - 2:
                    c = "fender"
                else:
                    c = "hull"
                put(L, z, x, y, c)
    for z in (6, 7):                           # fenders over the tracks
        for x in range(2, 41):
            for y in list(range(1, 8)) + list(range(22, 29)):
                if z == 6:
                    c = "dark"
                else:
                    band = ((x // 5) * 3 + y // 4) % 7
                    c = "pink" if band == 0 else ("hullT" if band in (2, 4) else "hull")
                put(L, z, x, y, c)
    for x in range(4, 40, 5):                  # rivets and tool boxes
        for y in (2, 27):
            put(L, 7, x, y, "hi")
    for x in range(8, 16):
        for y in (3, 4, 25, 26):
            put(L, 8, x, y, "fender")
    for y in (10, 11, 19, 20):                 # exhausts at the rear
        put(L, 8, 3, y, "ink")
    for x in range(38, 42):                    # headlights / front plate
        for y in (8, 21):
            put(L, 6, x, y, "hi")


def build_turret(L):
    rnd = random.Random(3)
    cx, cy = 18.0, 15.0
    for z in range(10, 17):                    # pig-head dome, an ellipsoid
        t = (z - 10) / 7.0
        rx, ry = 12 * math.sqrt(max(0, 1 - t * t * 0.9)), 9.5 * math.sqrt(max(0, 1 - t * t * 0.9))
        for x in range(W):
            for y in range(D):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    edge = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 > 0.72
                    c = "dome"
                    patch = ((x // 4) * 7 + (y // 3) * 13 + z // 3) % 9
                    if z >= 15:
                        c = "hi" if patch < 4 else "dome"
                    elif patch == 0:
                        c = "pink"
                    elif patch == 5:
                        c = "hullT"
                    if z == 10 and edge:
                        c = "ink"
                    put(L, z, x, y, c)
    for (ex, ey, side) in ((16, 5, -1), (16, 25, 1)):   # floppy ears
        for z in (13, 14, 15):
            for dx in range(-4, 4):
                for dy in range(-3, 4):
                    if abs(dy) + abs(dx) // 2 <= 3:
                        put(L, z, ex + dx, ey + dy + side * (15 - z), "pink" if z == 15 else "fender")
    for z in range(11, 16):                    # snout plate, nostrils face forward
        for x in range(27, 33):
            for y in range(9, 22):
                if (y in (9, 21)) and x in (27, 32):
                    continue
                c = "pink"
                if x == 32 and z in (13, 14) and y in (11, 12, 13, 17, 18, 19):
                    c = "nose"
                if z == 15 and x in (30, 31) and y in (12, 18):
                    c = "nose"
                put(L, z, x, y, c)
    for z in (14, 15):                         # eyes above the snout
        for y in (10, 20):
            for x in (25, 26):
                put(L, z, x, y, "ink")
    for z in (12, 13):                         # barrel
        for x in range(30, 51):
            for y in (14, 15, 16):
                c = "hullT" if z == 13 else "hull"
                if x == 50:
                    c = "ink"
                elif x in (38, 39):
                    c = "dark"
                put(L, z, x, y, c)
    tail = [(7, 15), (6, 15), (5, 15), (4, 14), (4, 13), (5, 12), (6, 12), (6, 13)]
    for i, (x, y) in enumerate(tail):          # curled tail on the dome
        put(L, 16 + (1 if i > 2 else 0) + (1 if i > 5 else 0), x, y, "tail")


def outline(L):
    """Darken edge pixels of each slice so the stack keeps a pixel-art outline."""
    for z in range(H):
        keys = set(L[z])
        for (x, y) in list(keys):
            if any((x + dx, y + dy) not in keys for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                r, g, b = L[z][(x, y)]
                L[z][(x, y)] = (int(r * 0.55), int(g * 0.55), int(b * 0.55))


def draw(L_hull, L_tur, canvas, ox, oy, hull_deg, tur_deg, squash=0.72, shade=True):
    """Draw both stacks to canvas. Higher slices go 1 px up the screen."""
    px = canvas.load()
    cw, ch = canvas.size
    pivot_h = (21.5, 14.5)
    pivot_t = (18.0, 15.0)
    for z in range(H):
        k = 0.78 + 0.22 * z / (H - 1) if shade else 1.0
        for layers, deg, piv in ((L_hull, hull_deg, pivot_h), (L_tur, tur_deg, pivot_t)):
            if not layers[z]:
                continue
            a = math.radians(deg)
            ca, sa = math.cos(a), math.sin(a)
            # turret pivot sits on the hull: move it with the hull rotation
            if layers is L_tur:
                hx, hy = pivot_t[0] - pivot_h[0], pivot_t[1] - pivot_h[1]
                ha = math.radians(hull_deg)
                bx = hx * math.cos(ha) - hy * math.sin(ha)
                by = hx * math.sin(ha) + hy * math.cos(ha)
            else:
                bx = by = 0.0
            # inverse-map a bounding box so the slice has no holes
            for sy in range(-34, 35):
                for sx in range(-34, 35):
                    wx, wy = sx - bx, sy / squash - by
                    mx = wx * ca + wy * sa + piv[0]
                    my = -wx * sa + wy * ca + piv[1]
                    c = layers[z].get((int(math.floor(mx)), int(math.floor(my))))
                    if c is None:
                        continue
                    X, Y = ox + sx, oy + sy - z
                    if 0 <= X < cw and 0 <= Y < ch:
                        px[X, Y] = (int(c[0] * k), int(c[1] * k), int(c[2] * k), 255)


def silhouette_outline(canvas, bg):
    """Add a 1 px ink outline around everything that is not background."""
    px = canvas.load()
    w, h = canvas.size
    ink = PAL["ink"] + (255,)
    edge = []
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if px[x, y] == bg and any(px[x + dx, y + dy] != bg and px[x + dx, y + dy][:3] != tuple(int(v * 0.7) for v in bg[:3])
                                      for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                edge.append((x, y))
    for x, y in edge:
        px[x, y] = ink


def shadow(canvas, ox, oy, deg, squash=0.72):
    px = canvas.load()
    a = math.radians(deg)
    for sy in range(-30, 31):
        for sx in range(-30, 31):
            wx, wy = sx, sy / squash
            mx = wx * math.cos(a) + wy * math.sin(a)
            my = -wx * math.sin(a) + wy * math.cos(a)
            if abs(mx) < 21 and abs(my) < 14:
                X, Y = ox + sx + 2, oy + sy + 2
                r, g, b, _ = px[X, Y]
                px[X, Y] = (int(r * 0.7), int(g * 0.7), int(b * 0.7), 255)


def main(out):
    hull, tur = new_layers(), new_layers()
    build_hull(hull)
    build_turret(tur)
    bg = (0x67, 0x7a, 0x4b, 255)
    S = 4

    sheet = Image.new("RGBA", (W * 6 + 7, D * 3 + 4), (0, 0, 0, 0))
    for z in range(H):
        im = Image.new("RGBA", (W, D), (0, 0, 0, 0))
        for (x, y), c in {**hull[z], **tur[z]}.items():
            im.putpixel((x, y), c + (255,))
        sheet.paste(im, (1 + (z % 6) * (W + 1), 1 + (z // 6) * (D + 1)))
    sheet.resize((sheet.width * S, sheet.height * S), Image.NEAREST).save(f"{out}/tank-slices-4x.png")

    frames = []
    for i in range(48):
        c = Image.new("RGBA", (96, 84), bg)
        shadow(c, 48, 50, i * 7.5)
        draw(hull, tur, c, 48, 50, i * 7.5, i * 7.5)
        silhouette_outline(c, bg)
        frames.append(c.resize((96 * S, 84 * S), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
    frames[0].save(f"{out}/tank-stack-360.gif", save_all=True, append_images=frames[1:], duration=70, loop=0)

    # drive: hull follows a curve, turret keeps aim on a fixed target
    recruit = None
    try:
        recruit = Image.open("docs/design/visual/approved/recruit/side/walk-right-1.png").convert("RGBA")
    except OSError:
        pass
    target = (200, 30)
    frames = []
    for i in range(72):
        t = i / 72.0
        x = 20 + 180 * t
        y = 95 - 40 * math.sin(t * math.pi)
        dx = 180
        dy = -40 * math.pi * math.cos(t * math.pi)
        hd = math.degrees(math.atan2(dy * 0.72, dx))
        td = math.degrees(math.atan2((target[1] - y) / 0.72, target[0] - x))
        c = Image.new("RGBA", (240, 130), bg)
        for k in range(0, 240, 9):
            c.putpixel((k, 120), (0x5a, 0x6b, 0x40, 255))
        shadow(c, int(x), int(y), hd)
        draw(hull, tur, c, int(x), int(y), hd, td)
        silhouette_outline(c, bg)
        for yy in range(target[1] - 2, target[1] + 3):
            c.putpixel((target[0], yy), (220, 60, 50, 255))
        for xx in range(target[0] - 2, target[0] + 3):
            c.putpixel((xx, target[1]), (220, 60, 50, 255))
        frames.append(c.resize((240 * 3, 130 * 3), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
    frames[0].save(f"{out}/tank-stack-drive.gif", save_all=True, append_images=frames[1:], duration=60, loop=0)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
