"""Turn the raw 640px Cycles renders of the mesh into 80x80 sprites and the studio sheet.
Usage: python make_sprites.py <work_dir> <out_dir> <ref_front.png> <ref_diag.png>
Steps are only resampling / palette matching / 1 px outline of the rendered silhouette;
no pixels are drawn by hand. Needs Pillow + numpy.
"""
import sys
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw

work, out, ref_a, ref_b = sys.argv[1:5]

# palette: the most common opaque colours of the two approved references (+ black outline)
cnt = Counter()
for p in (ref_a, ref_b):
    a = np.array(Image.open(p).convert("RGBA"))
    for px in a.reshape(-1, 4):
        if px[3] > 200:
            cnt[tuple(int(v) for v in px[:3])] += 1
pal = [c for c, _ in cnt.most_common(80)]
if (0, 0, 0) not in pal:
    pal.append((0, 0, 0))
pal = np.array(pal, dtype=np.float32)

def sprite(name):
    im = Image.open(f"{work}/raw_{name}.png").convert("RGBA")
    # premultiplied box downsample so edges stay clean
    a = np.asarray(im, dtype=np.float32) / 255.0
    rgb = a[..., :3] * a[..., 3:4]
    k = 8
    h = a.shape[0] // k
    rgb = rgb.reshape(h, k, h, k, 3).mean((1, 3))
    al = a[..., 3].reshape(h, k, h, k).mean((1, 3))
    col = np.where(al[..., None] > 0, rgb / np.maximum(al[..., None], 1e-6), 0) * 255
    mask = al >= 0.5
    # nearest palette colour
    d = ((col[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(-1)
    q = pal[d.argmin(-1)]
    # 1 px black outline around the silhouette
    pad = np.pad(mask, 1)
    dil = np.zeros_like(mask)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 or dy == 0:
                dil |= pad[1 + dy:1 + dy + h, 1 + dx:1 + dx + h]
    outl = dil & ~mask
    res = np.zeros((h, h, 4), dtype=np.uint8)
    res[mask, :3] = q[mask].astype(np.uint8)
    res[mask, 3] = 255
    res[outl] = (0, 0, 0, 255)
    return Image.fromarray(res, "RGBA")

for n in ("front", "mid", "diagonal"):
    s = sprite(n)
    s.save(f"{out}/{n}.png")
    print(n, s.size, s.getbbox())

# review sheet: references next to the three sprites at 6x
sheet = Image.new("RGBA", (5 * 480, 480), (122, 132, 92, 255))
items = [Image.open(ref_a).convert("RGBA"), Image.open(ref_b).convert("RGBA")] + [Image.open(f"{out}/{n}.png") for n in ("front", "mid", "diagonal")]
for i, m in enumerate(items):
    sheet.alpha_composite(m.resize((480, 480), Image.NEAREST), (i * 480, 0))
sheet = sheet.convert("RGB")
d = ImageDraw.Draw(sheet)
for i, t in enumerate(["ref straight", "ref diagonal", "mesh 0 deg", "mesh 22.5 deg", "mesh 45 deg"]):
    d.text((i * 480 + 8, 6), t, fill=(255, 255, 255))
sheet.save(f"{out}/compare.png")

# studio.png: 3x3 grid: 6 shaded views (front, 3/4, side, back-3/4, back, other side) + 3 wireframe, plus pose row
tiles = [f"studio_shaded_{i}.png" for i in range(6)] + [f"studio_wire_{i}.png" for i in range(3)] + ["studio_pose.png"]
T = 400
cols = 5
rows = 2
st = Image.new("RGB", (cols * T, rows * T), (122, 132, 92))
labels = ["front", "3/4 right", "side", "3/4 back", "back", "other side", "wire front", "wire side", "wire back", "posed (rig test)"]
d = ImageDraw.Draw(st)
for i, (t, lab) in enumerate(zip(tiles, labels)):
    im = Image.open(f"{work}/{t}").convert("RGBA")
    bg = Image.new("RGBA", im.size, (122, 132, 92, 255)) if "wire" not in t else Image.new("RGBA", im.size, (20, 24, 28, 255))
    bg.alpha_composite(im)
    x, y = (i % cols) * T, (i // cols) * T
    st.paste(bg.convert("RGB").resize((T, T), Image.LANCZOS), (x, y))
    d.text((x + 8, y + 6), lab, fill=(255, 255, 255))
st.save(f"{out}/studio.png", optimize=True)
