# Deterministic pixel filter for the Opus recruit renders (#222).
# No hand-placed pixels: every output pixel comes from the Blender render of the mesh.
#   1. 320x320 Cycles render -> 80x80 by 4x4 box average (alpha-weighted).
#   2. Alpha threshold 50 %: hard sprite edge.
#   3. Each colour snapped to the nearest colour of the approved recruit palette
#      (all colours used 3+ times in straight-ready-01 and diagonal-ready-01).
#   4. Inner contour: a pixel is darkened where the part-ID render (flat colours per part, 80x80, no AA)
#      changes to a different part directly above it (shadow line under the helmet brim, ears, arms, rifle).
#   5. Outer contour: 1 px near-black ring around the silhouette, as in the approved sprites.
# Usage: python3 pixel_filter.py <raw_dir> <ref_dir> <out_dir>
import sys, os
from collections import Counter
from PIL import Image

raw, ref, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)

cnt = Counter()
for n in ("straight-ready-01", "diagonal-ready-01"):
    im = Image.open(os.path.join(ref, n + ".png")).convert("RGBA")
    for p in im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata():
        if p[3] > 200:
            cnt[p[:3]] += 1
palette = [c for c, k in cnt.items() if k >= 3 and sum(c) > 60]  # outline blacks are added by step 5
OUTLINE = (20, 16, 12)


def nearest(c):
    r, g, b = c
    best, bd = None, 1e18
    for p in palette:
        dr, dg, db = r - p[0], g - p[1], b - p[2]
        rm = (r + p[0]) / 2
        d = (2 + rm / 256) * dr * dr + 4 * dg * dg + (2 + (255 - rm) / 256) * db * db
        if d < bd:
            best, bd = p, d
    return best


def shade(c, k):
    return nearest(tuple(int(v * k) for v in c))


for name in ("front", "mid", "diagonal"):
    big = Image.open(os.path.join(raw, f"{name}_x4.png")).convert("RGBA")
    ids = Image.open(os.path.join(raw, f"{name}_id.png")).convert("RGBA")
    W = big.width // 4
    src = big.load()
    idp = ids.load()
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    px = img.load()
    for y in range(W):
        for x in range(W):
            sr = sg = sb = sa = 0
            for j in range(4):
                for i in range(4):
                    r, g, b, a = src[x * 4 + i, y * 4 + j]
                    sr += r * a
                    sg += g * a
                    sb += b * a
                    sa += a
            if sa < 16 * 255 * 0.5:
                continue
            px[x, y] = (*nearest((sr / sa, sg / sa, sb / sa)), 255)
    # inner contour from the part-ID pass
    base = img.copy()
    bp = base.load()
    for y in range(1, W):
        for x in range(W):
            if bp[x, y][3] == 0 or idp[x, y][3] < 128 or idp[x, y - 1][3] < 128:
                continue
            if sum(abs(idp[x, y][k] - idp[x, y - 1][k]) for k in range(3)) > 24:
                px[x, y] = (*shade(bp[x, y][:3], 0.55), 255)
    # outer contour
    ring = []
    for y in range(W):
        for x in range(W):
            if px[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if 0 <= u < W and 0 <= v < W and bp[u, v][3]:
                    ring.append((x, y))
                    break
    for x, y in ring:
        px[x, y] = (*OUTLINE, 255)
    img.save(os.path.join(out, f"{name}.png"))
    print(name, img.getbbox())
