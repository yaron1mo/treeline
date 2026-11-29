"""Round 2: C frames + GIFs from work/zipC (and fixed frames), then compare2.png.

compare2.png rows: A (straight, diagonal), A-clean (straight, diagonal), C straight, C diagonal.
Columns: 8 walk frames, then 4 shoot frames. 3x, background #6b7a4a.
Run tools/clean_a.py first (it makes A-clean/).
"""
import glob, json, os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(HERE, 'work')
BG = (0x6b, 0x7a, 0x4a, 255)
VIEWS = {'straight': 'south', 'diagonal': 'south-west'}
# optional replacements of clips by fixed frames: {(view, anim): path of a grid png}
FIXES = json.load(open(f'{W}/C/fixes.json')) if os.path.exists(f'{W}/C/fixes.json') else {}

def zip_frames(d, anim):
    fs = sorted(glob.glob(f'{W}/zipC/*/animations/{anim}/{d}/frame_*.png'))
    return [Image.open(f).convert('RGBA') for f in fs]

def binarize(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    return im

def save_set(folder, view, anim, frames):
    os.makedirs(f'{HERE}/{folder}', exist_ok=True)
    for i, f in enumerate(frames, 1):
        f.save(f'{HERE}/{folder}/{view}-{anim}-{i:02d}.png')
    gif = []
    for f in frames:
        c = Image.new('RGBA', f.size, BG); c.alpha_composite(f)
        gif.append(c.convert('RGB').resize((f.width * 3, f.height * 3), Image.NEAREST))
    gif[0].save(f'{HERE}/{folder}/{view}-{anim}.gif', save_all=True, append_images=gif[1:],
                duration=[120 if i % 2 == 0 else 130 for i in range(len(gif))], loop=0, disposal=1)

C = {}
for view, d in VIEWS.items():
    for anim, n in (('walk', 8), ('shoot', 4)):
        key = f'{view}-{anim}'
        if key in FIXES:
            fs = sorted(glob.glob(f'{W}/C/{FIXES[key]}/*.png'))
            frames = [Image.open(f).convert('RGBA') for f in fs]
        else:
            frames = zip_frames(d, anim)
            # v3 keeps the start frame as frame 0 (n + 1 stored): drop it
            if len(frames) == n + 1:
                frames = frames[1:]
        frames = [binarize(f) for f in frames]
        assert len(frames) == n, (key, len(frames))
        save_set('C', view, anim, frames)
        C[(view, anim)] = frames
        sz = [(f.getbbox()[2] - f.getbbox()[0], f.getbbox()[3] - f.getbbox()[1]) for f in frames]
        print('C', key, frames[0].size, 'body w x h:', sz)

def load(folder, view, anim):
    return [Image.open(f).convert('RGBA') for f in sorted(glob.glob(f'{HERE}/{folder}/{view}-{anim}-[0-9][0-9].png'))]

rows = []
for folder in ('A', 'A-clean'):
    for view in ('straight', 'diagonal'):
        rows.append((f'{folder} {view}', load(folder, view, 'walk'), load(folder, view, 'shoot')))
for view in ('straight', 'diagonal'):
    rows.append((f'C {view}', C[(view, 'walk')], C[(view, 'shoot')]))

def union_box(frames):
    bs = [f.getbbox() for f in frames]
    return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
crops = []
for name, walk, shoot in rows:
    bw, bs = union_box(walk), union_box(shoot)
    crops.append((name, [f.crop(bw) for f in walk], [f.crop(bs) for f in shoot]))
cell_w = max(f.width for _, w, s in crops for f in w + s) + 4
cell_h = max(f.height for _, w, s in crops for f in w + s) + 4
label_w, S = 34, 3
sheet = Image.new('RGBA', ((label_w + 12 * cell_w + 3) * S, (10 + len(crops) * cell_h) * S), BG)
d = ImageDraw.Draw(sheet)
d.text(((label_w + 2) * S, 2 * S), 'walk (8 frames)', fill=(255, 255, 255, 255))
d.text(((label_w + 8 * cell_w + 5) * S, 2 * S), 'shoot (4 frames)', fill=(255, 255, 255, 255))
for r, (name, walk, shoot) in enumerate(crops):
    y0 = 10 + r * cell_h
    d.text((2 * S, (y0 + cell_h // 2) * S), name, fill=(255, 255, 255, 255))
    for c, f in enumerate(walk + shoot):
        x0 = label_w + c * cell_w + (3 if c >= 8 else 0)
        px, py = x0 + (cell_w - f.width) // 2, y0 + cell_h - 2 - f.height
        sheet.alpha_composite(f.resize((f.width * S, f.height * S), Image.NEAREST), (px * S, py * S))
x_sep = (label_w + 8 * cell_w + 1) * S
d.line([(x_sep, 0), (x_sep, sheet.height)], fill=(60, 70, 40, 255), width=S)
sheet.convert('RGB').save(f'{HERE}/compare2.png')
print('compare2.png', sheet.size)
