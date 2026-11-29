"""Round 2: make A-clean from the A frames (no regeneration).

1. One shared palette of at most 32 colours for all 24 A frames (k-means on the unique
   colours, weight count^0.25; 3 flash colours are kept as fixed entries).
2. Remove stray pixels: opaque islands of 1-2 px outside the body, and single
   interior pixels whose colour does not touch the same colour in the 8 neighbours
   (noise inside large areas). Dark details (eyes, nostrils) are kept.
3. Close the 1 px dark outline: an edge pixel (next to transparency, 4-neighbour)
   that is not dark gets the darkest palette colour of the nearest hue. The flash is
   not outlined.
Output: A-clean/<view>-<anim>-<nn>.png (1x) and GIFs, plus work/A-clean-palette.png.
"""
import glob, os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, DST = f'{HERE}/A', f'{HERE}/A-clean'
BG = (0x6b, 0x7a, 0x4a)
K = 32
DARK = 48          # luminance below this = outline / dark detail
rng = np.random.default_rng(1)

def lum(c):
    c = np.asarray(c, float)
    return c[..., 0] * .299 + c[..., 1] * .587 + c[..., 2] * .114

def is_flash(c):
    c = np.asarray(c, int)
    L = lum(c)
    return (c[..., 0] > 180) & (L > 150) & (((c[..., 1] - c[..., 2]) > 40) | (L > 210))

files = sorted(glob.glob(f'{SRC}/*.png'))
frames = {os.path.basename(f): np.array(Image.open(f).convert('RGBA')) for f in files}
allpx = np.concatenate([a[a[..., 3] > 0][:, :3] for a in frames.values()]).astype(float)

# --- 1. shared palette ---------------------------------------------------------
# Cluster the UNIQUE colours, weighted by count^0.25: rare but important colours
# (rifle grey, snout pink, flash) keep their own entry; large camo areas do not
# take all 32 entries.
flash_m = is_flash(allpx)
fl, fl_n = np.unique(allpx[flash_m], axis=0, return_counts=True)
fixed = []
if len(fl):
    # 3 flash entries: brightest (core), median, most saturated (orange rim)
    sat = fl.max(1) - fl.min(1)
    fixed = [fl[np.argmax(lum(fl))], np.median(allpx[flash_m], axis=0), fl[np.argmax(sat)]]
body_u, body_n = np.unique(allpx[~flash_m], axis=0, return_counts=True)
wt = body_n ** 0.25
k = K - len(fixed)
# farthest-point init (deterministic), then weighted k-means
cent = [body_u[np.argmax(body_n)]]
for _ in range(k - 1):
    d = np.min(((body_u[:, None] - np.array(cent)[None]) ** 2).sum(-1), 1) * wt
    cent.append(body_u[np.argmax(d)])
cent = np.array(cent, float)
for _ in range(60):
    lab = ((body_u[:, None] - cent[None]) ** 2).sum(-1).argmin(1)
    for j in range(k):
        m = lab == j
        if m.any():
            cent[j] = (body_u[m] * wt[m, None]).sum(0) / wt[m].sum()
# keep the darkest real colour so the outline stays as dark as before
cent[np.argmin(lum(cent))] = body_u[np.argmin(lum(body_u))]
pal = np.vstack([cent] + ([np.array(fixed)] if fixed else [])).round().astype(int)
pal = np.unique(pal, axis=0)

def snap(rgb):
    d = ((rgb[..., None, :].astype(int) - pal[None]) ** 2).sum(-1)
    return pal[d.argmin(-1)]

# darkest palette colour for each palette colour, same hue family (for the outline)
dark_pal = pal[lum(pal) < DARK]
def outline_of(c):
    # nearest dark colour by chroma direction, so a pink edge gets a dark brown-red
    cc = c - c.mean(); dd = dark_pal - dark_pal.mean(1, keepdims=True)
    return dark_pal[((dd - cc * 0.25) ** 2).sum(1).argmin()]

N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
N4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]

def components(op):
    h, w = op.shape; lab = np.zeros((h, w), int); n = 0; sizes = {}
    for y in range(h):
        for x in range(w):
            if op[y, x] and not lab[y, x]:
                n += 1; st = [(y, x)]; lab[y, x] = n; s = 0
                while st:
                    cy, cx = st.pop(); s += 1
                    for dy, dx in N8:
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and op[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = n; st.append((ny, nx))
                sizes[n] = s
    return lab, sizes

stats = {}
os.makedirs(DST, exist_ok=True)
for name, a in frames.items():
    op = a[..., 3] > 0
    rgb = snap(a[..., :3])
    h, w = op.shape
    removed_islands = despeckled = outlined = 0
    # 2a. islands of 1-2 px (not the flash)
    lab, sizes = components(op)
    for n, s in sizes.items():
        m = lab == n
        if s <= 2 and not is_flash(rgb[m]).any():
            op[m] = False; removed_islands += s
    # 2b. single noise pixels inside large areas (2 passes)
    for _ in range(2):
        new = rgb.copy()
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if not op[y, x] or not all(op[y + dy, x + dx] for dy, dx in N8):
                    continue
                c = rgb[y, x]
                if lum(c) < DARK or is_flash(c):
                    continue
                nb = [tuple(rgb[y + dy, x + dx]) for dy, dx in N8]
                if tuple(c) in nb:
                    continue
                best = max(set(nb), key=nb.count)
                if nb.count(best) >= 5:
                    new[y, x] = best; despeckled += 1
        rgb = new
    # 3. closed dark outline
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        c = rgb[y, x]
        if DARK <= lum(c) <= 150 and not is_flash(c):   # bright edge = flash, smoke: no outline
            rgb[y, x] = outline_of(c); outlined += 1
    out = np.zeros_like(a)
    out[..., :3] = rgb; out[..., 3] = np.where(op, 255, 0)
    out[~op, :3] = 0
    Image.fromarray(out.astype(np.uint8)).save(f'{DST}/{name}')
    stats[name] = (removed_islands, despeckled, outlined)

# GIFs (3x, 8 fps, background), same rule as build_outputs.py
for g in sorted({n.rsplit('-', 1)[0] for n in frames}):
    fr = [Image.open(f) for f in sorted(glob.glob(f'{DST}/{g}-*.png'))]
    gif = []
    for f in fr:
        c = Image.new('RGBA', f.size, BG + (255,)); c.alpha_composite(f)
        gif.append(c.convert('RGB').resize((f.width * 3, f.height * 3), Image.NEAREST))
    gif[0].save(f'{DST}/{g}.gif', save_all=True, append_images=gif[1:],
                duration=[120 if i % 2 == 0 else 130 for i in range(len(gif))], loop=0, disposal=1)

swatch = Image.new('RGB', (len(pal) * 8, 8))
for i, c in enumerate(pal):
    swatch.paste(tuple(int(v) for v in c), (i * 8, 0, i * 8 + 8, 8))
swatch.save(f'{HERE}/work/A-clean-palette.png')

used = set()
for f in glob.glob(f'{DST}/*.png'):
    b = np.array(Image.open(f).convert('RGBA')); used |= set(map(tuple, b[b[..., 3] > 0][:, :3].tolist()))
before = len(set(map(tuple, allpx.astype(int).tolist())))
print(f'colours: before {before}, palette {len(pal)}, used after {len(used)}')
tot = np.array(list(stats.values())).sum(0)
print('islands px removed, noise px replaced, outline px darkened:', tot.tolist())
for n, s in stats.items():
    print(n, s)
