"""Stacked sprite models for every attacker vehicle and aircraft.

Usage: python3 tools/art/stack_attackers.py <out_dir> [unit ...]
Writes <unit>-360.gif per unit, attackers-front.png and attackers-spin.gif.
"""
import math
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import stack_lib as S          # noqa: E402
from stack_lib import Part, camo, pig_head  # noqa: E402


def tracks(p, x0, x1, w, gap, z1=6):
    for z in range(0, z1):
        for x in range(x0, x1):
            for y0 in (0, w - gap):
                for y in range(y0, y0 + gap):
                    if z in (0, z1 - 1) and x in (x0, x1 - 1):
                        continue
                    outer = y in (0, w - 1)
                    if z == z1 - 1:
                        c = "ink" if x % 3 == 0 else "dark2"
                    elif outer and 1 <= z <= 3 and (x - x0 - 2) % 6 in (0, 1, 2, 3):
                        c = "metal" if (x - x0 - 2) % 6 in (1, 2) else "dark"
                    else:
                        c = "ink" if (x + z) % 3 == 0 else "dark2"
                    p.put(x, y, z, c)


def pig_face(p, x, yc, z0, half=5, h=4, ears=True, ear_x=None, ear_z=None):
    """Pink snout plate on a front face at column x, nostrils face +x."""
    for z in range(z0, z0 + h):
        for y in range(yc - half, yc + half + 1):
            if abs(y - yc) == half and z in (z0, z0 + h - 1):
                continue
            c = "pink"
            if z in (z0 + 1, z0 + 2) and abs(y - yc) in (2, 3):
                c = "nose"
            p.put(x, y, z, c)
            p.put(x - 1, y, z, "pink")


def ears(p, x, yc, spread, z, size=3):
    for s in (-1, 1):
        for dz in range(0, 2):
            for dx in range(-size, size):
                for dy in range(0, size + 1):
                    if dy + abs(dx) // 2 <= size:
                        p.put(x + dx, yc + s * (spread + dy), z + dz, "pink" if dz else "fender")


def tail(p, x, y, z):
    pts = [(0, 0, 0), (-1, 0, 0), (-2, 0, 1), (-3, -1, 1), (-3, -2, 1), (-2, -2, 2), (-1, -2, 2), (-1, -1, 2)]
    for dx, dy, dz in pts:
        p.put(x + dx, y + dy, z + dz, "tail")


# ---------------------------------------------------------------- ground
def old_tank():
    import stack_tank as T
    hl, tl = T.new_layers(), T.new_layers()
    T.build_hull(hl)
    T.build_turret(tl)
    body, tur = Part(pivot=(21.5, 14.5)), Part(pivot=(18.0, 15.0), offset=(18.0 - 21.5, 0.5))
    for z, L in enumerate(hl):
        for (x, y), c in L.items():
            body.put(x, y, z, c)
    for z, L in enumerate(tl):
        for (x, y), c in L.items():
            tur.put(x, y, z, c)
    return [body, tur], dict(lift=0, reach=36)


def modern_tank():
    body = Part(pivot=(22, 14.5))
    tracks(body, 0, 44, 29, 7)
    cm = camo("g1", "g2", "sand", 1)
    for z in range(3, 10):
        front = 42 - max(0, z - 5) * 2
        body.box(2 + max(0, z - 8), front, 6, 23, z, z + 1, cm)
    body.box(1, 43, 0, 7, 6, 7, "g1")
    body.box(1, 43, 22, 29, 6, 7, "g1")
    for x in range(3, 42, 4):
        for y in (0, 28):
            body.put(x, y, 6, "g3")                       # side skirt bolts
    tur = Part(pivot=(18, 14.5), offset=(-3, 0))
    tc = camo("g3", "g2", "sandL", 4)
    for z in range(10, 16):
        shrink = max(0, z - 12)
        tur.box(8 + shrink, 29 - shrink, 6 + shrink, 23 - shrink, z, z + 1, tc)
    tur.box(4, 9, 8, 21, 11, 15, "g1")                    # turret bustle
    pig_face(tur, 29, 14, 11, half=4, h=4)
    for z in (11, 12, 13):
        for x in range(29, 54):
            for y in (13, 14, 15):
                tur.put(x, y, z, "ink" if x == 53 else ("g1" if x in (40, 41, 42) or z == 11 else "g3"))
    tur.ring(10)
    ears(tur, 20, 14, 8, 15, 4)
    tur.box(12, 16, 9, 13, 16, 18, "g1")                  # hatch
    tail(tur, 8, 15, 16)
    return [body, tur], dict(lift=0, reach=38)


def ifv():
    body = Part(pivot=(19, 12))
    tracks(body, 0, 38, 25, 6, z1=5)
    cm = camo("g2", "g1", "sand", 2)
    for z in range(3, 13):
        front = 37 - max(0, z - 8) * 2
        body.box(1, front, 4, 21, z, z + 1, cm)
    body.box(0, 38, 0, 6, 5, 6, "g1")
    body.box(0, 38, 19, 25, 5, 6, "g1")
    pig_face(body, 33, 12, 5, half=5, h=4)
    ears(body, 30, 12, 7, 12, 4)
    body.box(3, 8, 6, 19, 13, 14, "g3")                   # rear hatches
    tur = Part(pivot=(5.5, 5.5), offset=(-2, 0))
    for z in range(13, 18):
        sh = max(0, z - 15)
        tur.box(sh, 11 - sh, sh, 11 - sh, z, z + 1, camo("g3", "g2", "sandL", 5))
    tur.ring(13)
    for z in (15, 16):
        for x in range(11, 28):
            for y in (5, 6):
                tur.put(x, y, z, "ink" if x == 27 else "metal")
    tail(body, 3, 12, 13)
    return [body, tur], dict(lift=0, reach=32)


def mrap():
    body = Part(pivot=(16, 9.5))
    for cx in (6, 25):
        body.wheel(cx, 0, 4, 4.2, 4)
        body.wheel(cx, 15, 19, 4.2, 4)
    cm = camo("g2", "g1", "sand", 3)
    body.box(1, 31, 3, 16, 3, 11, cm)                     # lower body
    for z in range(11, 17):
        body.box(4, 26 - max(0, z - 13), 3, 16, z, z + 1, cm)   # cabin, sloped screen
    for z in range(12, 15):
        for y in range(4, 15):
            body.put(26 - max(0, z - 13) - 1, y, z, "glassH" if y in (6, 12) else "glass")
    pig_face(body, 31, 9, 5, half=5, h=4)
    ears(body, 12, 9, 6, 17, 3)
    body.box(8, 14, 6, 13, 17, 18, "g1")                  # roof hatch
    tail(body, 3, 9, 16)
    return [body], dict(lift=0, reach=28)


def buggy():
    body = Part(pivot=(12, 8))
    for cx in (4, 20):
        body.wheel(cx, 0, 3, 3.6, 3.5)
        body.wheel(cx, 13, 16, 3.6, 3.5)
    body.box(2, 23, 4, 12, 3, 5, "sand")
    body.box(18, 24, 5, 11, 5, 7, "sandL")
    pig_face(body, 24, 8, 3, half=3, h=3)
    for x, y in ((6, 4), (6, 11), (15, 4), (15, 11)):     # roll cage posts
        for z in range(5, 14):
            body.put(x, y, z, "metal")
    for x in range(6, 16):
        for y in (4, 11):
            body.put(x, y, 13, "metalL")
    for y in range(4, 12):
        body.put(6, y, 13, "metalL")
        body.put(15, y, 13, "metalL")
    pig_head(body, 10, 8, 9, helmet="g2", r=2.6)
    tail(body, 2, 8, 6)
    return [body], dict(lift=0, reach=22)


def motorbike():
    body = Part(pivot=(8, 3))
    body.wheel(2.5, 2, 4, 3, 3)
    body.wheel(14, 2, 4, 3, 3)
    body.box(3, 14, 1, 5, 4, 7, "g1")                     # frame and tank
    body.box(12, 15, 0, 6, 7, 8, "metal")                 # handlebar
    body.box(4, 10, 1, 5, 7, 11, "g2")                    # rider body
    pig_head(body, 8, 3, 13, helmet="g2", r=2.4)
    body.put(15, 3, 6, "pink")
    body.put(15, 3, 5, "nose")
    return [body], dict(lift=0, reach=16)


def van():
    body = Part(pivot=(15, 8.5))
    for cx in (5, 24):
        body.wheel(cx, 0, 3, 3.4, 3.4)
        body.wheel(cx, 14, 17, 3.4, 3.4)
    cm = camo("g2", "g3", "sand", 6)
    for z in range(3, 17):
        front = 29 - (1 if z > 13 else 0) - (1 if z > 15 else 0)
        rear = 1 + (1 if z > 15 else 0)
        body.box(rear, front, 2, 15, z, z + 1, cm)
    for z in range(10, 14):
        for y in range(3, 14):
            body.put(29 - (1 if z > 13 else 0), y, z, "glassH" if y in (5, 11) else "glass")
    pig_face(body, 30, 8, 4, half=4, h=4)
    ears(body, 24, 8, 6, 16, 3)
    body.box(6, 20, 3, 14, 17, 18, "metal")               # roof rack
    body.box(8, 14, 4, 9, 18, 20, "sand")                 # cargo
    tail(body, 2, 8, 15)
    return [body], dict(lift=0, reach=26)


# ---------------------------------------------------------------- air
def fpv():
    body = Part(pivot=(6, 6))
    body.box(3, 10, 4, 9, 0, 3, "g2")                     # frame core
    body.box(9, 11, 5, 8, 1, 3, "ink")                    # camera
    for (x, y) in ((1, 1), (10, 1), (1, 10), (10, 10)):
        for t in range(0, 6):
            body.put(x + (6 - x) * t // 5, y + (6 - y) * t // 5, 1, "metal")
        body.box(x - 1, x + 2, y - 1, y + 2, 1, 2, "dark")
    body.box(2, 10, 5, 8, 3, 5, "sand")                   # strapped charge
    body.box(9, 11, 5, 8, 3, 4, "pink")                   # pig nose on the charge
    rot = Part(pivot=(6, 6))
    for (x, y) in ((1, 1), (10, 1), (1, 10), (10, 10)):
        for dx in range(-3, 4):
            rot.put(x + dx, y, 2, "metalL")
            rot.put(x, y + dx, 2, "hi")
    return [body, rot], dict(lift=22, reach=12, spin=[1])


def one_way_drone():
    body = Part(pivot=(13, 12))
    for x in range(0, 26):                                # fuselage
        for y in (11, 12, 13):
            body.put(x, y, 2, "sand")
            if 4 < x < 22:
                body.put(x, y, 3, "sandL" if y == 12 else "sand")
    for x in range(2, 22):                                # delta wing
        half = int((22 - x) * 0.55) if x > 2 else 0
        half = min(11, max(0, int((x - 2) * 0.62)))
        for y in range(12 - half, 13 + half):
            body.put(24 - x, y, 2, "sand" if (x + y) % 9 else "rust")
    for y in (1, 23):                                     # wing tip fins
        for z in (2, 3, 4, 5):
            body.put(3, y, z, "sandL")
            body.put(4, y, z, "sandL")
    body.box(0, 2, 10, 15, 2, 5, "metal")                 # rear engine
    body.box(26, 28, 11, 14, 2, 4, "pink")                # pig nose cone
    body.put(28, 11, 3, "nose")
    body.put(28, 13, 3, "nose")
    rot = Part(pivot=(1, 12))
    for y in range(9, 16):
        rot.put(-1, y, 3, "metalL")
    return [body, rot], dict(lift=26, reach=22, spin=[1])


def recon_uav():
    body = Part(pivot=(10, 13))
    body.box(2, 20, 12, 15, 1, 4, "g3")                   # fuselage
    body.box(17, 21, 12, 15, 1, 4, "pink")
    body.put(21, 12, 2, "nose")
    body.put(21, 14, 2, "nose")
    body.box(9, 13, 0, 27, 3, 4, "g3")                    # straight wing
    body.box(0, 3, 8, 19, 2, 3, "g2")                     # tail plane
    for z in (3, 4, 5, 6):
        body.put(1, 13, z, "g2")
    body.box(14, 16, 12, 15, 0, 1, "ink")                 # camera ball
    rot = Part(pivot=(0, 13), offset=(-10, 0))
    for y in range(10, 17):
        rot.put(-1, y, 2, "metalL")
    return [body, rot], dict(lift=30, reach=20, spin=[1])


def helicopter():
    body = Part(pivot=(18, 7.5))
    cm = camo("g2", "g1", "sand", 7)
    body.ellipsoid(18, 7.5, 6, 11, 6, 6, cm)              # cabin
    body.box(0, 10, 6, 9, 6, 9, "g1")                     # tail boom
    for z in range(6, 13):
        body.put(0, 7, z, "g2")                           # tail fin
    for z in range(5, 9):
        for y in range(3, 12):
            body.put(28, y, z, "glassH" if y in (4, 10) else "glass")
    pig_face(body, 30, 7, 3, half=3, h=3)
    ears(body, 20, 7, 5, 11, 3)
    body.box(12, 16, 0, 2, 1, 4, "g1")                    # door gunner pod
    body.box(12, 16, 13, 15, 1, 4, "g1")
    for x in range(8, 28):                                # skids
        body.put(x, 2, 0, "metal")
        body.put(x, 13, 0, "metal")
    rot = Part(pivot=(22, 22), offset=(2, 0))
    for i in range(-22, 23):                              # 2 long blades
        rot.put(22 + i, 22, 14, "metal" if abs(i) > 2 else "ink")
        rot.put(22, 22 + i, 14, "metal" if abs(i) > 2 else "ink")
    tr = Part(pivot=(0, 0), offset=(-18, 0))
    for d in range(-3, 4):
        tr.put(d, 0, 10, "metalL")
    return [body, rot, tr], dict(lift=24, reach=34, spin=[1, 2])


UNITS = {
    "old_tank": old_tank, "modern_tank": modern_tank, "ifv": ifv, "mrap": mrap,
    "buggy": buggy, "motorbike": motorbike, "van": van,
    "fpv": fpv, "one_way_drone": one_way_drone, "recon_uav": recon_uav, "helicopter": helicopter,
}


def angles_for(parts, opt, heading, t):
    out = [heading] * len(parts)
    for i in opt.get("spin", []):
        out[i] = heading + t * 97.0 * (3 if i == len(parts) - 1 and len(parts) > 2 else 1)
    return out


def main(out, names):
    os.makedirs(out, exist_ok=True)
    built = {n: UNITS[n]() for n in names}
    cell = (84, 90)
    # front sheet: heading 90 = moving toward the camera (down the screen), and 60
    sheet = Image.new("RGBA", (cell[0] * 4 * len(built), cell[1] * 4 * 2), S.BG)
    for i, (n, (parts, opt)) in enumerate(built.items()):
        for j, hd in enumerate((90, 60)):
            fr = S.frame(parts, cell, angles_for(parts, opt, hd, 0.3), lift=opt["lift"], reach=opt["reach"])
            sheet.paste(fr, (i * cell[0] * 4, j * cell[1] * 4))
    sheet.save(f"{out}/attackers-front.png")
    for n, (parts, opt) in built.items():
        frames = [S.frame(parts, cell, angles_for(parts, opt, k * 10, k), lift=opt["lift"], reach=opt["reach"], scale=3)
                  for k in range(36)]
        S.save_gif(frames, f"{out}/{n}-360.gif", ms=80)
        print("done", n, flush=True)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    main(out, sys.argv[2:] or list(UNITS))
