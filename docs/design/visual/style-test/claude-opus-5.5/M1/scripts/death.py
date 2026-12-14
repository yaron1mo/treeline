"""Head-hit death, diagonal view: PixelLab frames + a small physics pass for loose parts.

Inputs (all PixelLab outputs, see calls.md):
  look/diagonal-ready.png            frame 0 (intact)
  look/diagonal-headshot-5102.png    impact body (head blown open, no helmet, no rifle)
  gen/fall-edit-9101/f02..f11.png    fall frames (pixminimax 7101, head edit 9101)
  gen/helmet-whole-3101.png / gen/helmet-inside-3102.png   loose helmet, 2 sides
  look/diagonal-rifle.png            rifle layer (cut from the look), cleaned of hand pixels here
  gen/debris-8101.png                bone / goo / skin pieces
  ../../../approved/recruit/gore/splat-03.png   goo pool (approved gore set)
The script only moves, turns and layers these sprites. It draws no body part.

World: x = screen x, g = ground row on screen (feet at 74), z = height in px. Screen y = g - z.
Run: python scripts/death.py   (deterministic, seed 1234)
"""
import math, os, random
import numpy as np
from PIL import Image
from scipy import ndimage

random.seed(1234)
OUT = 'death'
os.makedirs(OUT + '/frames', exist_ok=True)
PAL = np.array(Image.open('look/palette-death.png').convert('RGB')).reshape(-1, 3).astype(int)
OUTLINE = (30, 24, 22, 255)


def load(p):
    return np.array(Image.open(p).convert('RGBA'))


def snap(a):
    a = a.copy()
    rgb = a[..., :3].reshape(-1, 3).astype(int)
    idx = ((rgb[:, None] - PAL[None]) ** 2).sum(-1).argmin(1)
    a[..., :3] = PAL[idx].reshape(a.shape[0], a.shape[1], 3)
    a[..., 3] = np.where(a[..., 3] > 127, 255, 0)
    a[a[..., 3] == 0] = 0
    return a


def crop(a):
    ys, xs = np.nonzero(a[..., 3])
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def scale2x(a):
    """EPX / Scale2x: pixel-art safe 2x upscale (keeps edges sharp before rotation)."""
    h, w = a.shape[:2]
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode='edge')
    E = p[1:-1, 1:-1]; B = p[:-2, 1:-1]; H = p[2:, 1:-1]; D = p[1:-1, :-2]; F = p[1:-1, 2:]
    eq = lambda u, v: (u == v).all(-1)
    c = (~eq(B, H)) & (~eq(D, F))
    o = np.zeros((h * 2, w * 2, 4), a.dtype)
    o[0::2, 0::2] = np.where((c & eq(D, B))[..., None], D, E)
    o[0::2, 1::2] = np.where((c & eq(B, F))[..., None], F, E)
    o[1::2, 0::2] = np.where((c & eq(D, H))[..., None], D, E)
    o[1::2, 1::2] = np.where((c & eq(H, F))[..., None], F, E)
    return o


def rotsprite(a, deg):
    """RotSprite-style turn: scale2x x3 (8x), nearest rotate, sample back to 1x."""
    if abs(deg) < 1:
        return a
    b = scale2x(scale2x(scale2x(a)))
    im = Image.fromarray(b).rotate(deg, resample=Image.NEAREST, expand=True)
    r = np.array(im)
    h, w = r.shape[0] // 8, r.shape[1] // 8
    r = r[4::8, 4::8][:h, :w]
    r[r[..., 3] < 128] = 0
    return crop(r) if r[..., 3].any() else a


def paste(canvas, spr, cx, cy):
    """Alpha paste, sprite centre at (cx, cy); clipped to the canvas."""
    h, w = spr.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    for yy in range(h):
        Y = y0 + yy
        if not 0 <= Y < canvas.shape[0]:
            continue
        for xx in range(w):
            X = x0 + xx
            if 0 <= X < canvas.shape[1] and spr[yy, xx, 3]:
                canvas[Y, X] = spr[yy, xx]


def outline(a):
    op = a[..., 3] > 0
    ring = ndimage.binary_dilation(op) & ~op
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)))
    ring = np.pad(ring, 1)
    p[ring] = OUTLINE
    return crop(p)


# ---------- parts ----------
ready = load('look/diagonal-ready.png')
impact = snap(load('look/diagonal-headshot-5102.png'))
fall = [snap(load(f'gen/fall-edit-9101/f{i:02d}.png')) for i in (2, 3, 4, 5, 6, 7, 8, 9, 11)]
helm_up = snap(crop(load('gen/helmet-whole-3101.png')))
helm_in = snap(crop(load('gen/helmet-inside-3102.png')))

rifle_full = load('look/diagonal-rifle.png')
# drop the hand pixels (pinkish skin tones) from the cut layer; what is left is metal and wood
r, g, b = [rifle_full[..., i].astype(int) for i in range(3)]
skin = (r > g + 18) & (r > b + 25) & (r + g + b > 330)
# PixelLab refused every rifle image (content filter), so fill the ~20 hand pixels with the nearest rifle colour
keep = (rifle_full[..., 3] > 0) & ~skin
_, (iy, ix) = ndimage.distance_transform_edt(~keep, return_indices=True)
rifle_full[skin] = rifle_full[iy[skin], ix[skin]]
lab, n = ndimage.label(rifle_full[..., 3] > 0, structure=np.ones((3, 3)))
if n > 1:
    sizes = ndimage.sum(rifle_full[..., 3] > 0, lab, range(1, n + 1))
    rifle_full[lab != 1 + int(np.argmax(sizes))] = 0
rifle = crop(rifle_full)
ys, xs = np.nonzero(rifle_full[..., 3]); RIFLE_C = (xs.mean(), ys.mean())

deb = load('gen/debris-8101.png')
dl, dn = ndimage.label(deb[..., 3] > 127, structure=np.ones((3, 3)))
pieces = [snap(crop(np.where((dl == i + 1)[..., None], deb, 0).astype('uint8'))) for i in range(dn)]
def half(a):
    h, w = a.shape[:2]
    return outline(snap(np.array(Image.fromarray(a).resize((max(2, w // 2), max(2, h // 2)), Image.NEAREST))))
BONE = [half(pieces[i]) for i in (0, 2, 3)]
GOO = [half(pieces[i]) for i in (4, 5, 7)] + [pieces[i] for i in (6, 7)]
SKIN = [half(pieces[i]) for i in (9, 10)]

pool_src = snap(load('../../../approved/recruit/gore/splat-03.png'))

GOO_C = [(74, 94, 72, 255), (60, 63, 50, 255), (113, 118, 96, 255), (148, 155, 126, 255)]
BONE_C = [(208, 188, 167, 255), (189, 166, 146, 255)]

# ---------- timeline (15 fps) ----------
# 0 ready | 1-2 impact + hit-stop | 3-11 fall | 12-21 corpse settles
BODY = [ready, impact, impact] + fall + [fall[-1]] * 10
N = len(BODY)
HEAD = (37, 31)       # head centre on screen at impact
HEAD_G = 72           # its ground row (the unit stands on row 74)
GRAV = 1.35
GRAV_H = 1.35

# helmet: launched up and back (bullet comes from the front-left)
T_LAND = 10  # helmet lands behind the unit (up the screen) after 10 frames
_z0 = HEAD_G - (HEAD[1] - 2)
helm = dict(x=HEAD[0] + 1, g=HEAD_G, z=_z0, vx=(20 - HEAD[0]) / T_LAND, vg=(45 - HEAD_G) / T_LAND,
            vz=GRAV_H * T_LAND / 2 - _z0 / T_LAND, a=0.0, w=36.0, rest=False)
# rifle: held until frame 3, then drops in front with weight
rif = dict(x=RIFLE_C[0], g=73, z=73 - RIFLE_C[1], vx=-0.7, vg=0.15, vz=0.8, a=0.0, w=-5.0, rest=False)

chunks, drops, stains = [], [], []


def spawn(t):
    """Exit spray: most of it goes back and up (away from the shooter)."""
    k = 1.0 if t == 1 else 0.45
    for _ in range(int(9 * k) + 1):
        spr = random.choice(BONE + GOO + SKIN)
        ang = math.radians(random.uniform(-35, 70))
        sp = random.uniform(0.9, 2.3)
        chunks.append(dict(spr=spr, x=HEAD[0] + random.uniform(-3, 3), g=HEAD_G + random.uniform(-2, 1),
                           z=HEAD_G - HEAD[1] + random.uniform(-3, 3), vx=sp * math.cos(ang) + 0.6,
                           vg=-sp * 0.55 * math.sin(ang) - 0.3, vz=random.uniform(2.5, 6.5),
                           a=random.uniform(0, 360), w=random.uniform(-40, 40), rest=False))
    for _ in range(int(70 * k)):
        ang = math.radians(random.uniform(-60, 95))
        sp = random.uniform(0.8, 3.6)
        c = random.choice(GOO_C[:2] * 3 + GOO_C[2:] + BONE_C[:1])
        drops.append(dict(c=c, x=HEAD[0] + random.uniform(-2, 2), g=HEAD_G, z=HEAD_G - HEAD[1] + random.uniform(-2, 2),
                          vx=sp * math.cos(ang) + 0.9, vg=-sp * 0.5 * math.sin(ang) - 0.2,
                          vz=random.uniform(-0.5, 5.5), px=None, py=None, rest=False))


def step(o, bounce=0.38, fric=0.55, spin_keep=0.5):
    if o['rest']:
        return
    o['vz'] -= GRAV
    o['x'] += o['vx']; o['g'] += o['vg']; o['z'] += o['vz']
    if 'a' in o:
        o['a'] += o['w']
    if o['z'] <= 0:
        o['z'] = 0
        if abs(o['vz']) < 2.2:
            o['rest'] = True
            o['vz'] = 0
        else:
            o['vz'] = -o['vz'] * bounce
            o['vx'] *= fric; o['vg'] *= fric
            if 'w' in o:
                o['w'] *= spin_keep


frames = []
for t in range(N):
    # physics update first
    if t in (1, 2):
        spawn(t)
    if t == 1:
        helm['z'] += 6
    if t >= 1:
        step(helm, bounce=0.3, fric=0.3, spin_keep=0.4)
        if helm['rest']:
            # settle upside down, rocking a little
            target = 180.0
            d = ((target - helm['a'] + 180) % 360) - 180
            helm['a'] += d * 0.6 + (3 * math.sin(t * 1.9) if t < N - 3 else 0)
    if t >= 3:
        step(rif, bounce=0.25, fric=0.4, spin_keep=0.3)
        if rif['rest']:
            rif['a'] += (-22 - rif['a']) * 0.7  # lies flat
    for c in chunks:
        step(c, bounce=0.3, fric=0.45)
    chunks[:] = [c for c in chunks if 2 <= c['x'] <= 77 and c['g'] <= 78]
    for d in drops:
        if d['rest']:
            continue
        d['px'], d['py'] = d['x'], d['g'] - d['z']
        d['vz'] -= GRAV
        d['x'] += d['vx']; d['g'] += d['vg']; d['z'] += d['vz']
        if d['z'] <= 0:
            d['rest'] = True
            stains.append((int(round(d['x'])), int(round(d['g'])), d['c']))

    cv = np.zeros((80, 80, 4), np.uint8)
    # ground layer: pool (grows under the corpse head) + stains
    if t >= 12:
        k = min(1.0, (t - 11) / 8.0)
        ph, pw = pool_src.shape[:2]
        yy, xx = np.mgrid[0:ph, 0:pw]
        m = ((xx - pw * 0.42) / (pw * 0.5)) ** 2 + ((yy - ph * 0.5) / (ph * 0.5)) ** 2 <= k * k
        pool = np.where(m[..., None], pool_src, 0).astype(np.uint8)
        paste(cv, pool, 64, 44)
    for (sx, sg, c) in stains:
        if 0 <= sx < 80 and 0 <= sg < 80:
            cv[sg, sx] = c
    # chunks resting on the ground go under the body
    for c in chunks:
        if c['rest']:
            paste(cv, rotsprite(c['spr'], round(c['a'] / 90) * 90), c['x'], c['g'] - c['z'])
    # rifle under the body once it lies
    def draw_helm():
        # tumble around the horizontal axis: phi 0 = upright, 180 = upside down (inside up)
        phi = helm['a'] % 360
        c = math.cos(math.radians(phi))
        spr = helm_up if c >= 0 else helm_in
        sy = max(0.4, abs(c))
        if sy < 0.98:
            h, w = spr.shape[:2]
            spr = np.array(Image.fromarray(spr).resize((w, max(3, round(h * sy))), Image.NEAREST))
            spr = outline(spr[1:-1, 1:-1]) if spr.shape[0] > 4 else spr
        tilt = 0 if helm['rest'] else 16 * math.sin(math.radians(phi))
        spr = rotsprite(spr, tilt)
        paste(cv, spr, helm['x'], helm['g'] - helm['z'])

    def draw_rifle():
        spr = rotsprite(rifle, rif['a'])
        paste(cv, spr, rif['x'], rif['g'] - rif['z'])
    if helm['rest']:
        draw_helm()
    # body
    body = BODY[t]
    m = body[..., 3] > 0
    cv[m] = body[m]
    if 1 <= t <= 2:
        cv_r = rifle_full.copy()  # still in the hands, it slips 1 px on the hit-stop frame
        sh = np.roll(cv_r, t - 1, axis=0)
        mm = sh[..., 3] > 0
        cv[mm] = sh[mm]
    if t >= 3:
        draw_rifle()  # it lies nearer the camera than the legs, so it draws on top
    # flying chunks, helmet, drops on top
    for c in chunks:
        if not c['rest']:
            paste(cv, rotsprite(c['spr'], c['a']), c['x'], c['g'] - c['z'])
    if t >= 1 and not helm['rest']:
        draw_helm()
    for d in drops:
        if d['rest'] or d['px'] is None:
            continue
        x1, y1 = d['x'], d['g'] - d['z']
        n = int(max(abs(x1 - d['px']), abs(y1 - d['py'])) * 0.7) if t <= 3 else 0
        for s in range(n + 1):  # short streak = motion read at 15 fps
            X = int(round(x1 + (d['px'] - x1) * s / (n + 1))); Y = int(round(y1 + (d['py'] - y1) * s / (n + 1)))
            if 0 <= X < 80 and 0 <= Y < 80:
                cv[Y, X] = d['c']
    frames.append(cv)

for i, f in enumerate(frames):
    Image.fromarray(f).save(f'{OUT}/frames/diagonal-headshot-{i:02d}.png')
print('frames', len(frames), 'helmet rest at', round(helm['x']), round(helm['g']), 'rifle at', round(rif['x']), round(rif['g']))
