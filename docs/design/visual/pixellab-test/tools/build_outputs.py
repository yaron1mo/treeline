"""Build the final PNG frames, GIFs and compare.png from the PixelLab downloads in work/."""
import glob, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(HERE, 'work')
BG = (0x6b, 0x7a, 0x4a, 255)

def zip_frames(dens, d, anim):
    return [Image.open(f).convert('RGBA') for f in
            sorted(glob.glob(f'{W}/zip{dens}/Idle/animations/{anim}/{d}/frame_*.png'))]

def grid_frames(path, size, n=4):
    s = Image.open(path).convert('RGBA'); cols = s.width // size
    return [s.crop(((i % cols) * size, (i // cols) * size, (i % cols + 1) * size, (i // cols + 1) * size)) for i in range(n)]

sets = {
    ('A', 'straight', 'walk'): zip_frames('A', 'south', 'walk'),
    ('A', 'straight', 'shoot'): grid_frames(f'{W}/fix-b1091d4c-bebc-4a23-abd3-af2c2928fb1e.png', 80),
    ('A', 'diagonal', 'walk'): zip_frames('A', 'south-west', 'walk'),
    ('A', 'diagonal', 'shoot'): zip_frames('A', 'south-west', 'shoot'),
    ('B', 'straight', 'walk'): zip_frames('B', 'south', 'walk'),
    ('B', 'straight', 'shoot'): zip_frames('B', 'south', 'shoot'),
    ('B', 'diagonal', 'walk'): zip_frames('B', 'south-west', 'walk'),
    ('B', 'diagonal', 'shoot'): grid_frames(f'{W}/fix-7bfca0f4-7563-4c7a-a490-1921c1ff5418.png', 96),
}

def binarize(im):
    # keep 1x transparent PNG with hard alpha (pixel art)
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    return im

sizes = {}
for (dens, view, anim), frames in sets.items():
    os.makedirs(f'{HERE}/{dens}', exist_ok=True)
    frames = [binarize(f) for f in frames]
    sets[(dens, view, anim)] = frames
    for i, f in enumerate(frames, 1):
        f.save(f'{HERE}/{dens}/{view}-{anim}-{i:02d}.png')
    gif = []
    for f in frames:
        c = Image.new('RGBA', f.size, BG); c.alpha_composite(f)
        gif.append(c.convert('RGB').resize((f.width * 3, f.height * 3), Image.NEAREST))
    # GIF delays use 10 ms steps: 120/130 ms alternate = 125 ms mean = 8 fps
    gif[0].save(f'{HERE}/{dens}/{view}-{anim}.gif', save_all=True, append_images=gif[1:],
                duration=[120 if i % 2 == 0 else 130 for i in range(len(gif))], loop=0, disposal=1)
    sizes[(dens, view, anim)] = [(f.getbbox()[2] - f.getbbox()[0], f.getbbox()[3] - f.getbbox()[1]) for f in frames]
    print(dens, view, anim, len(frames), frames[0].size, 'body w x h per frame:', sizes[(dens, view, anim)])

# compare.png: rows = reference, A straight, A diagonal, B straight, B diagonal; columns = walk then shoot
ref = [Image.open(f'{HERE}/reference/recruit-straight-{a}-1x.png').convert('RGBA') for a in ('walk', 'shoot')]
rows = [('reference', [ref[0]], [ref[1]])]
for dens in 'AB':
    for view in ('straight', 'diagonal'):
        rows.append((f'{dens}-{view}', sets[(dens, view, 'walk')], sets[(dens, view, 'shoot')]))
def union_box(frames):
    bs = [f.getbbox() for f in frames]
    return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
# one crop box per row and animation, so the motion inside a clip stays true
boxes = {}
for name, walk, shoot in rows:
    for f in walk: boxes[id(f)] = union_box(walk)
    for f in shoot: boxes[id(f)] = union_box(shoot)
crop = lambda f: f.crop(boxes[id(f)])
cell_w = max(crop(f).width for _, w, s in rows for f in w + s) + 4
cell_h = max(crop(f).height for _, w, s in rows for f in w + s) + 4
ncol = 8 + 4
label_w = 22
S = 3
sheet = Image.new('RGBA', ((label_w + ncol * cell_w + 3) * S, (10 + len(rows) * cell_h) * S), BG)
d = ImageDraw.Draw(sheet)
d.text(((label_w + 2) * S, 2 * S), 'walk (8 frames)', fill=(255, 255, 255, 255))
d.text(((label_w + 8 * cell_w + 5) * S, 2 * S), 'shoot (4 frames)', fill=(255, 255, 255, 255))
for r, (name, walk, shoot) in enumerate(rows):
    y0 = 10 + r * cell_h
    d.text((2 * S, (y0 + cell_h // 2) * S), name, fill=(255, 255, 255, 255))
    for c, f in enumerate(walk + [None] * (8 - len(walk)) + shoot):
        if f is None: continue
        x0 = label_w + c * cell_w + (3 if c >= 8 else 0)
        cf = crop(f)
        # bottom-aligned, centred: same ground line for every row
        px, py = x0 + (cell_w - cf.width) // 2, y0 + cell_h - 2 - cf.height
        sheet.alpha_composite(cf.resize((cf.width * S, cf.height * S), Image.NEAREST), (px * S, py * S))
x_sep = (label_w + 8 * cell_w + 1) * S
d.line([(x_sep, 0), (x_sep, sheet.height)], fill=(60, 70, 40, 255), width=S)
sheet.convert('RGB').save(f'{HERE}/compare.png')
print('compare.png', sheet.size)
