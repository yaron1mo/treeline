"""Round 6 outputs. Run from docs/design/visual/pixellab-test/.
1. South: work/r6/south/01-08.png (round 4 walk + the hand fix, apply_south.py).
   South-west: work/r6/dl/sw-01..08.png (v3 walk from the hand-drawn key frame sw-key.png).
2. A-clean cleanup: snap every pixel to the A-clean palette (work/A-clean-palette.png, 32 colours)
   plus the 2 gun-metal greys (fixed). Remove 1-2 px islands, replace single noise pixels
   (rifle greys and pink hand pixels are protected), close the dark outline.
3. Write ready3/<view>-walk-<nn>.png, GIFs (3x, 8 fps, bg #6b7a4a), compare6.png (4x),
   work/r6/selfcheck.json."""
import json, os
import numpy as np
from PIL import Image

BG = (0x6b, 0x7a, 0x4a)
GL, GM = (0xa2, 0xa8, 0xad), (0x6d, 0x73, 0x7a)
DARK = 48
sw = Image.open('work/A-clean-palette.png').convert('RGB')
apal = np.unique(np.array([sw.getpixel((i * 8 + 4, 4)) for i in range(sw.width // 8)]), axis=0)
pal = np.unique(np.vstack([apal, [GL, GM]]), axis=0).astype(int)

def lum(c): c = np.asarray(c, float); return c[..., 0] * .299 + c[..., 1] * .587 + c[..., 2] * .114
def snap(rgb):
    d = ((rgb[..., None, :].astype(int) - pal[None]) ** 2).sum(-1); return pal[d.argmin(-1)]
def is_grey(c): return tuple(c) in (GL, GM)
def is_pink(c): c = np.asarray(c, int); return (c[0] > 190) & (c[0] - c[2] > 50) & (c[1] < 170)
dark_pal = pal[lum(pal) < DARK]
def outline_of(c):
    cc = c - c.mean(); dd = dark_pal - dark_pal.mean(1, keepdims=True)
    return dark_pal[((dd - cc * 0.25) ** 2).sum(1).argmin()]
N8 = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
N4 = [(-1,0),(1,0),(0,-1),(0,1)]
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

def clean(a):
    op = a[..., 3] > 0; rgb = snap(a[..., :3]); h, w = op.shape; st = [0, 0, 0]
    lab, sizes = components(op)
    for n, s in sizes.items():
        if s <= 2: op[lab == n] = False; st[0] += s
    for _ in range(2):
        new = rgb.copy()
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if not op[y, x] or not all(op[y + dy, x + dx] for dy, dx in N8): continue
                c = rgb[y, x]
                if lum(c) < DARK or is_grey(c) or is_pink(c): continue
                nb = [tuple(rgb[y + dy, x + dx]) for dy, dx in N8 if not is_grey(rgb[y + dy, x + dx])]
                if tuple(c) in nb or not nb: continue
                vals, cnt = np.unique(np.array(nb), axis=0, return_counts=True)
                new[y, x] = vals[cnt.argmax()]; st[1] += 1
        rgb = new
    for y in range(h):
        for x in range(w):
            if not op[y, x]: continue
            edge = any(not (0 <= y + dy < h and 0 <= x + dx < w) or not op[y + dy, x + dx] for dy, dx in N4)
            if edge and lum(rgb[y, x]) >= DARK and not is_grey(rgb[y, x]):
                rgb[y, x] = outline_of(rgb[y, x].astype(float)); st[2] += 1
    out = np.zeros_like(a); out[..., :3] = rgb; out[..., 3] = np.where(op, 255, 0)
    return out, st

src = {}
for i in range(8):
    src[f'south-walk-{i+1:02d}.png'] = f'work/r6/south/{i+1:02d}.png'
    src[f'south-west-walk-{i+1:02d}.png'] = f'work/r6/dl/sw-{i+1:02d}.png'
raw = {k: np.array(Image.open(v).convert('RGBA')) for k, v in src.items()}
before = len(np.unique(np.concatenate([a[a[..., 3] > 0][:, :3] for a in raw.values()]), axis=0))
out, stats = {}, {}
for k, a in raw.items():
    out[k], stats[k] = clean(a)
    Image.fromarray(out[k]).save(f'ready3/{k}')
# SW frame 1 fix (work/r6/fix_sw1.py, applied with pixelart_workbench, same result)
for op in json.load(open('work/r6/ops-sw1.json')):
    a = out['south-west-walk-01.png']
    for x, y, exp, new in op['pixels']:
        cur = '#%02x%02x%02x%02x' % tuple(a[y, x])
        if cur == exp: a[y, x] = [int(new[i:i+2], 16) for i in (1, 3, 5, 7)]
        else: assert cur == new, (x, y, cur)
    Image.fromarray(a).save('ready3/south-west-walk-01.png')
after = np.unique(np.concatenate([a[a[..., 3] > 0][:, :3] for a in out.values()]), axis=0)
print('colours before', before, 'after', len(after), 'palette', len(pal))
print('cleanup (islands, noise, outline):', {k: v for k, v in stats.items()})

def gif(frames, path, s=3):
    ims = []
    for a in frames:
        bg = Image.new('RGBA', (a.shape[1], a.shape[0]), BG + (255,)); bg.alpha_composite(Image.fromarray(a))
        ims.append(bg.convert('RGB').resize((a.shape[1] * s, a.shape[0] * s), Image.NEAREST))
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=125, loop=0)
for v in ('south', 'south-west'):
    gif([out[f'{v}-walk-{i+1:02d}.png'] for i in range(8)], f'ready3/{v}-walk.gif')

# compare6: rows = round 4 south, round 6 south, A-clean diagonal, round 6 south-west; 8 frames; 4x
rows = [[f'ready/south-walk-{i+1:02d}.png' for i in range(8)],
        [f'ready3/south-walk-{i+1:02d}.png' for i in range(8)],
        [f'A-clean/diagonal-walk-{i+1:02d}.png' for i in range(8)],
        [f'ready3/south-west-walk-{i+1:02d}.png' for i in range(8)]]
C, L = 64, 40
sheet = Image.new('RGBA', (L + 8 * C, 4 * C), BG + (255,))
from PIL import ImageDraw
d = ImageDraw.Draw(sheet)
for r, row in enumerate(rows):
    for c_, f in enumerate(row):
        im = Image.open(f).convert('RGBA').crop((8, 10, 72, 74))
        sheet.alpha_composite(im, (L + c_ * C, r * C))
labels = ['r4 south (approved)', 'r6 south', 'A-clean diagonal', 'r6 south-west']
big = sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST)
d = ImageDraw.Draw(big)
for r, t in enumerate(labels): d.text((8, r * C * 4 + 8), t, fill=(255, 255, 255, 255))
big.save('compare6.png')

# ---------- self-check ----------
palset = {tuple(p) for p in pal}
def head_diff(a, ref, ymax):
    best = 10**9
    for dy in range(-3, 4):
        b = np.roll(a, -dy, 0)
        best = min(best, int((b[10:ymax] != ref[10:ymax]).any(-1).sum()))
    return best
ref_s = clean(np.array(Image.open('ready/south-walk-01.png').convert('RGBA')))[0]
ref_sw = clean(np.array(Image.open('work/r6/sw-key.png').convert('RGBA')))[0]
check = {}
for k, a in out.items():
    op = a[..., 3] > 0; ys, xs = np.nonzero(op)
    grey = np.array([[is_grey(a[y, x, :3]) and op[y, x] for x in range(80)] for y in range(80)])
    gy, gx = np.nonzero(grey)
    pink_on = 0
    for y in range(80):
        for x in range(80):
            if op[y, x] and is_pink(a[y, x, :3]) and y > 47 and grey[max(0,y-2):y+3, max(0,x-2):x+3].any():
                pink_on += 1
    south = not k.startswith('south-west')
    colours = {tuple(c) for c in a[op][:, :3]}
    r = {'height': int(ys.max() - ys.min() + 1), 'width': int(xs.max() - xs.min() + 1), 'ground_y': int(ys.max()),
         'palette_ok': colours <= palset, 'greys': [int((a[op][:, :3] == GL).all(1).sum()), int((a[op][:, :3] == GM).all(1).sum())],
         'grey_px': int(grey.sum()), 'pink_on_rifle': pink_on,
         'stock': [int(gx.max()) if not south else int(gx.min()), int(gy.min())],
         'muzzle': [int(gx.min()), int(gy[gx == gx.min()].max())] if not south else [int(gx[gy == gy.max()].mean()), int(gy.max())],
         'head_diff_px': head_diff(a, ref_s if south else ref_sw, 46)}
    if not south and len(gx) > 3:
        m = np.polyfit(gx, gy, 1)[0]; r['rifle_angle_deg'] = round(float(np.degrees(np.arctan(-m))), 1)  # >0 = muzzle lower at left
    check[k] = r
json.dump(check, open('work/r6/selfcheck.json', 'w'), indent=1)
for k, r in check.items(): print(k, r)
