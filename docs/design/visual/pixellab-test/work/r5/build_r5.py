"""Round 5 outputs. Run from docs/design/visual/pixellab-test/.
1. Take the 16 walk frames (south, south-west) from the PixelLab ZIP (work/r5/zip).
2. A-clean cleanup (same steps as tools/clean_a.py): one shared palette of at most 34
   colours (weighted k-means; the 2 new gun-metal greys and the darkest colour are fixed
   entries), remove 1-2 px islands, replace single noise pixels, close the dark outline.
3. Write ready2/<view>-walk-<nn>.png (1x), GIFs (3x, 8 fps, bg #6b7a4a), the palette
   swatch work/r5/palette.png and compare5.png (4x)."""
import os
import numpy as np
from PIL import Image, ImageDraw

BG = (0x6b, 0x7a, 0x4a)
K = 34
DARK = 48
FIXED = [(0xa2, 0xa8, 0xad), (0x6d, 0x73, 0x7a)]       # gun-metal light, mid
DST = 'ready2'
os.makedirs(DST, exist_ok=True)

def lum(c):
    c = np.asarray(c, float); return c[..., 0] * .299 + c[..., 1] * .587 + c[..., 2] * .114

frames = {}
for v in ['south', 'south-west']:
    for i in range(8):
        frames[f'{v}-walk-{i+1:02d}.png'] = np.array(Image.open(
            f'work/r5/zip/Idle/animations/ready-walk-r5/{v}/frame_{i:03d}.png').convert('RGBA'))
allpx = np.concatenate([a[a[..., 3] > 0][:, :3] for a in frames.values()]).astype(float)
before = len(np.unique(allpx, axis=0))

# --- palette ---
u, n = np.unique(allpx, axis=0, return_counts=True)
# pixels near the fixed greys snap to them; cluster the rest
fx = np.array(FIXED, float)
near = ((u[:, None] - fx[None]) ** 2).sum(-1).min(1) < 18 ** 2
neutral = (u.max(1) - u.min(1)) < 14          # grey rifle pixels
body_u, body_n = u[~(near & neutral)], n[~(near & neutral)]
wt = body_n ** 0.25
k = K - len(FIXED)
cent = [body_u[np.argmax(body_n)]]
for _ in range(k - 1):
    d = np.min(((body_u[:, None] - np.array(cent)[None]) ** 2).sum(-1), 1) * wt
    cent.append(body_u[np.argmax(d)])
cent = np.array(cent, float)
for _ in range(60):
    lab = ((body_u[:, None] - cent[None]) ** 2).sum(-1).argmin(1)
    for j in range(k):
        m = lab == j
        if m.any(): cent[j] = (body_u[m] * wt[m, None]).sum(0) / wt[m].sum()
cent[np.argmin(lum(cent))] = body_u[np.argmin(lum(body_u))]
pal = np.unique(np.vstack([cent, fx]).round().astype(int), axis=0)

def snap(rgb):
    d = ((rgb[..., None, :].astype(int) - pal[None]) ** 2).sum(-1); return pal[d.argmin(-1)]
dark_pal = pal[lum(pal) < DARK]
def outline_of(c):
    cc = c - c.mean(); dd = dark_pal - dark_pal.mean(1, keepdims=True)
    return dark_pal[((dd - cc * 0.25) ** 2).sum(1).argmin()]

N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
def components(op):
    h, w = op.shape; lab = np.zeros((h, w), int); k = 0; sizes = {}
    for y in range(h):
        for x in range(w):
            if op[y, x] and not lab[y, x]:
                k += 1; st = [(y, x)]; lab[y, x] = k; s = 0
                while st:
                    cy, cx = st.pop(); s += 1
                    for dy, dx in N8:
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and op[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = k; st.append((ny, nx))
                sizes[k] = s
    return lab, sizes

stats = {}
out = {}
for name, a in frames.items():
    op = a[..., 3] > 0; rgb = snap(a[..., :3]); h, w = op.shape
    isl = noise = outl = 0
    lab, sizes = components(op)
    for k_, s in sizes.items():
        if s <= 2: op[lab == k_] = False; isl += s
    for _ in range(2):
        new = rgb.copy()
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if not op[y, x] or not all(op[y + dy, x + dx] for dy, dx in N8): continue
                c = rgb[y, x]
                if lum(c) < DARK: continue
                nb = [tuple(rgb[y + dy, x + dx]) for dy, dx in N8]
                if tuple(c) in nb: continue
                best = max(set(nb), key=nb.count)
                if nb.count(best) >= 5: new[y, x] = best; noise += 1
        rgb = new
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        if DARK <= lum(rgb[y, x]) <= 150: rgb[y, x] = outline_of(rgb[y, x]); outl += 1
    o = np.zeros_like(a); o[..., :3] = rgb; o[..., 3] = np.where(op, 255, 0); o[~op, :3] = 0
    im = Image.fromarray(o.astype(np.uint8)); im.save(f'{DST}/{name}'); out[name] = im
    stats[name] = (isl, noise, outl)

def flat(im, s):
    b = Image.new('RGBA', im.size, BG + (255,)); b.alpha_composite(im)
    return b.convert('RGB').resize((im.width * s, im.height * s), Image.NEAREST)

rows = {}
for v in ['south', 'south-west']:
    fs = [out[f'{v}-walk-{i:02d}.png'] for i in range(1, 9)]; rows[v] = fs
    for i, f in enumerate(fs):
        b = f.getbbox(); print(v, i + 1, b, 'h', b[3] - b[1], 'w', b[2] - b[0])
    g = [flat(f, 3) for f in fs]
    g[0].save(f'{DST}/{v}-walk.gif', save_all=True, append_images=g[1:], duration=125, loop=0, disposal=1)

sw = Image.new('RGB', (len(pal) * 8, 8))
for i, c in enumerate(pal): sw.paste(tuple(int(x) for x in c), (i * 8, 0, i * 8 + 8, 8))
sw.save('work/r5/palette.png')
used = set()
for im in out.values():
    b = np.array(im); used |= set(map(tuple, b[b[..., 3] > 0][:, :3].tolist()))
print(f'colours: before {before}, palette {len(pal)}, used after {len(used)}')
print('islands, noise, outline:', np.array(list(stats.values())).sum(0).tolist())

ld = lambda p: [Image.open(p % i).convert('RGBA') for i in range(1, 9)]
R = [('round 4 south walk', ld('ready/south-walk-%02d.png')), ('round 5 south walk', rows['south']),
     ('A-clean diagonal walk', ld('A-clean/diagonal-walk-%02d.png')), ('round 5 south-west walk', rows['south-west'])]
S = 4; cw = 80 * S; padg = 8; lb = 20
W = Image.new('RGB', (padg + 8 * (cw + padg), padg + len(R) * (cw + lb + padg)), (40, 40, 40)); d = ImageDraw.Draw(W)
for r, (nm, fs) in enumerate(R):
    y = padg + r * (cw + lb + padg); d.text((padg, y + 4), nm, fill=(230, 230, 230))
    for i, f in enumerate(fs): W.paste(flat(f, S), (padg + i * (cw + padg), y + lb))
W.save('compare5.png'); print(W.size)
