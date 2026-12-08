"""Clean aircraft concept sprites for game use.

1. Remove semi-transparent pixels (drawn ground shadow bar and haze).
2. Peel off opaque grey haze pixels that touch the outside.
3. Drop islands under 8 px.
4. Add a 1 px ink outline where the sprite has none.
Usage: python3 tools/art/clean_aircraft.py <out_dir>
"""
import sys
from PIL import Image

SRC = "docs/design/visual/concepts/aircraft_v1/"
INK = (0x26, 0x20, 0x1b, 255)
# haze colours per unit: grey-beige, no red cast stronger than these ranges
HAZE = {
    "helicopter": lambda r, g, b: 0x80 <= r <= 0x8a and 0x70 <= g <= 0x78 and 0x60 <= b <= 0x68,
    "one_way_drone": lambda r, g, b: 0x82 <= r <= 0x87 and 0x69 <= g <= 0x6e and 0x59 <= b <= 0x5e,
    "fpv": lambda r, g, b: False,
    "recon_uav": lambda r, g, b: False,
}


def clean(name, view, out):
    im = Image.open(f"{SRC}{name}_{view}.png").convert("RGBA")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            if 0 < px[x, y][3] < 255:
                px[x, y] = (0, 0, 0, 0)
    haze = HAZE[name]
    changed = True
    while changed:
        changed = False
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if a and haze(r, g, b):
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        X, Y = x + dx, y + dy
                        if not (0 <= X < w and 0 <= Y < h) or px[X, Y][3] == 0:
                            px[x, y] = (0, 0, 0, 0)
                            changed = True
                            break
    seen = set()                          # drop small islands (stray haze dots)
    for y in range(h):
        for x in range(w):
            if px[x, y][3] and (x, y) not in seen:
                comp, stack = [], [(x, y)]
                seen.add((x, y))
                while stack:
                    cx, cy = stack.pop()
                    comp.append((cx, cy))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                        X, Y = cx + dx, cy + dy
                        if 0 <= X < w and 0 <= Y < h and px[X, Y][3] and (X, Y) not in seen:
                            seen.add((X, Y))
                            stack.append((X, Y))
                if len(comp) < 8:
                    for cx, cy in comp:
                        px[cx, cy] = (0, 0, 0, 0)
    edge = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < w and 0 <= Y < h and px[X, Y][3] and px[X, Y][:3] != INK[:3]:
                        r, g, b, _ = px[X, Y]
                        if r + g + b > 150:     # skip pixels that are already dark
                            edge.append((x, y))
                            break
    for x, y in edge:
        px[x, y] = INK
    im.save(f"{out}/{name}_{view}.png")
    return im


if __name__ == "__main__":
    out = sys.argv[1]
    for n in HAZE:
        for v in ("straight", "front-left"):
            clean(n, v, out)
