"""Physics units preview: the approved recruit sprite becomes rigid parts that physics throws.

Method B of docs/design/art-pipeline.md (2D runtime). No AI model, deterministic (fixed seed).
The same rules can move to Unity Render (C#). Output: GIFs in docs/design/visual/mockups/physics-units/.

Usage: python tools/art/physics_units.py
"""
import math
import os
import random

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ART = os.path.join(ROOT, "docs", "design", "visual", "approved", "recruit")
OUT = os.path.join(ROOT, "docs", "design", "visual", "mockups", "physics-units")
W, H, SCALE, FPS = 144, 120, 4, 30
DT = 1.0 / FPS
GRAVITY = -420.0  # px/s^2 on the height axis
GROUND = (138, 122, 80)
GOO = [(88, 104, 62), (70, 86, 50), (110, 124, 78)]
CHAR = (34, 28, 24)
ASH = (92, 88, 82)


def load(name):
    return Image.open(os.path.join(ART, name)).convert("RGBA")


def gore(name):
    return load(os.path.join("gore", name + ".png"))


LIVE = load(os.path.join("final", "straight-ready-01.png"))
WALK = [load(os.path.join("final", "walk", "straight-walk-%02d.png" % i)) for i in range(1, 9)]
GROUND_ROW = max(y for y in range(80) for x in range(80) if LIVE.getpixel((x, y))[3] > 0)


def background(seed):
    rnd = random.Random(seed)
    img = Image.new("RGBA", (W, H), GROUND + (255,))
    px = img.load()
    for _ in range(W * H // 6):
        x, y = rnd.randrange(W), rnd.randrange(H)
        d = rnd.choice((-10, -6, 6, 8))
        r, g, b, _a = px[x, y]
        px[x, y] = (r + d, g + d, b + d // 2, 255)
    return img


def cut(img, top, bottom):
    """Rows [top, bottom) of a sprite, the rest transparent."""
    part = Image.new("RGBA", img.size)
    part.paste(img.crop((0, top, img.width, bottom)), (0, top))
    return part.crop(part.getbbox())


class Part:
    def __init__(self, img, x, y, z, vx=0.0, vy=0.0, vz=0.0, va=0.0, goo=True, burn=None):
        self.img, self.x, self.y, self.z = img, x, y, z
        self.vx, self.vy, self.vz, self.va = vx, vy, vz, va
        self.ang, self.goo, self.burn, self.rest = 0.0, goo, burn, False
        self.anchor_bottom = False  # True: z is the bottom of the image (standing pieces)

    def step(self, decals, rnd):
        if self.rest:
            return
        self.vz += GRAVITY * DT
        self.x += self.vx * DT
        self.y += self.vy * DT
        self.z += self.vz * DT
        self.ang += self.va * DT
        if self.z <= 0:
            self.z = 0
            if self.goo and abs(self.vz) > 60:
                decals.append((self.x + rnd.uniform(-2, 2), self.y, rnd.choice(GOO), rnd.randint(2, 4)))
            self.vz = -self.vz * 0.28
            self.vx *= 0.55
            self.vy *= 0.55
            self.va *= 0.45
            if abs(self.vz) < 25:
                self.vz, self.rest = 0, abs(self.vx) + abs(self.vy) < 4
                self.vx *= 0.7
                self.vy *= 0.7


def burned(img, f, rnd):
    """f 0..1: colour to char, embers, then ash that falls off."""
    img = img.copy()
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if f > 0.75 and rnd.random() < (f - 0.75) * 3.2:
                px[x, y] = (0, 0, 0, 0)
                continue
            k = min(1.0, f * 1.6)
            c = CHAR if f < 0.7 else ASH
            r, g, b = (int(r + (c[0] - r) * k), int(g + (c[1] - g) * k), int(b + (c[2] - b) * k))
            if 0.15 < f < 0.8 and rnd.random() < 0.12:
                r, g, b = rnd.choice(((255, 140, 30), (255, 200, 60), (200, 70, 20)))
            px[x, y] = (r, g, b, a)
    return img


class Scene:
    def __init__(self, seed):
        self.rnd = random.Random(seed)
        self.bg = background(seed)
        self.parts, self.decals, self.fx, self.frames = [], [], [], []
        self.standing = []  # (img, x, y) sprites drawn by ground point

    def flash(self, x, y, r, frames=3):
        self.fx.append(["flash", x, y, r, frames])

    def fire(self, x, y, n):
        for _ in range(n):
            self.fx.append(["flame", x + self.rnd.uniform(-5, 5), y, self.rnd.uniform(0, 8), self.rnd.randint(6, 14)])

    def smoke(self, x, y, n):
        for _ in range(n):
            self.fx.append(["smoke", x + self.rnd.uniform(-4, 4), y, self.rnd.uniform(4, 12), self.rnd.randint(14, 30)])

    def render(self, t):
        img = self.bg.copy()
        d = ImageDraw.Draw(img)
        for x, y, c, r in self.decals:
            d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=c + (255,))
        items = [(y, "s", (im, x, y)) for im, x, y in self.standing]
        items += [(p.y, "p", p) for p in self.parts]
        for _y, kind, it in sorted(items, key=lambda i: i[0]):
            if kind == "s":
                im, x, y = it
                img.alpha_composite(im, (int(x - im.width / 2), int(y - im.height)))
                continue
            p = it
            src = p.img if p.burn is None else burned(p.img, min(1.0, max(0.0, (t - p.burn[0]) / p.burn[1])), random.Random(int(t * 1000) + id(p) % 97))
            sh = max(2, src.width // 3)
            d.ellipse((p.x - sh, p.y - 1, p.x + sh, p.y + 1), fill=(96, 84, 56, 255))
            rot = src.rotate(p.ang, resample=Image.NEAREST, expand=True)
            if p.anchor_bottom:  # rotate around the bottom centre (feet stay on the ground)
                a, hh = math.radians(p.ang), src.height / 2
                cx, cy = p.x - hh * math.sin(a), p.y - p.z - hh * math.cos(a)
            else:
                cx, cy = p.x, p.y - p.z - rot.height / 2
            img.alpha_composite(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)))
        for f in self.fx:
            kind = f[0]
            if kind == "flash" and f[4] > 0:
                d.ellipse((f[1] - f[3], f[2] - f[3], f[1] + f[3], f[2] + f[3]), fill=(255, 236, 170, 255))
                d.ellipse((f[1] - f[3] / 2, f[2] - f[3] / 2, f[1] + f[3] / 2, f[2] + f[3] / 2), fill=(255, 255, 240, 255))
            elif kind == "flame" and f[4] > 0:
                c = (255, 200, 60) if f[4] > 8 else (240, 110, 30)
                d.rectangle((f[1], f[2] - f[3], f[1] + 1, f[2] - f[3] + 1), fill=c + (255,))
            elif kind == "smoke" and f[4] > 0:
                r = 1 + (30 - f[4]) // 8
                d.ellipse((f[1] - r, f[2] - f[3] - r, f[1] + r, f[2] - f[3] + r), fill=(70, 66, 60, 200))
        return img

    def tick(self, t):
        for p in self.parts:
            p.step(self.decals, self.rnd)
        for f in self.fx:
            f[4] -= 1
            if f[0] in ("flame", "smoke"):
                f[3] += 0.8 if f[0] == "flame" else 0.5
        self.fx = [f for f in self.fx if f[4] > 0]
        self.frames.append(self.render(t).resize((W * SCALE, H * SCALE), Image.NEAREST).convert("RGB"))

    def save(self, name):
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, name + ".gif")
        self.frames[0].save(path, save_all=True, append_images=self.frames[1:], duration=int(1000 / FPS), loop=0, optimize=True)
        print(path, len(self.frames), "frames")


def walk_in(scene, x, y, n=12):
    for i in range(n):
        scene.standing = [(WALK[i % 8].crop(WALK[i % 8].getbbox()), x, y - (n - i) * 0.6)]
        scene.tick(i * DT)
    scene.standing = []
    return n * DT


def body_parts(x, y, rnd, burst, up, names):
    parts = []
    for name, z in names:
        img = gore(name)
        if rnd.random() < 0.5:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        a = rnd.uniform(0, 2 * math.pi)
        s = burst * rnd.uniform(0.5, 1.2)
        parts.append(Part(img, x + rnd.uniform(-4, 4), y + rnd.uniform(-2, 2), z,
                          math.cos(a) * s, math.sin(a) * s * 0.6, up * rnd.uniform(0.6, 1.3), rnd.uniform(-700, 700),
                          goo=name not in ("helmet", "rifle")))
    return parts


ALL = [("helmet", 46), ("head-destroyed-jaw", 42), ("upper-body-rifle", 30), ("lower-body", 16), ("arm-left", 28),
       ("arm-right", 28), ("leg", 6), ("leg", 6), ("ribs", 24), ("leg-bone", 8), ("chunk-01", 20), ("chunk-02-bone", 20),
       ("chunk-03-cloth", 20), ("chunk-04-snout", 40), ("chunk-05", 18), ("chunk-06-bone", 18), ("chunk-07-cloth", 22), ("chunk-08", 14)]


def fpv(seed=1):
    s = Scene(seed)
    x, y = W / 2, 84
    t = walk_in(s, x, y)
    s.flash(x, y - 20, 14)
    s.smoke(x, y, 14)
    s.parts = body_parts(x, y, s.rnd, 85, 120, ALL)
    for i in range(80):
        s.tick(t + i * DT)
    s.save("01-fpv-blast")


def sniper_head(seed=2):
    s = Scene(seed)
    x, y = W / 2, 84
    t = walk_in(s, x, y)
    live = LIVE.crop(LIVE.getbbox())
    neck = 30
    body = cut(live, neck, live.height)
    helm = Part(gore("helmet"), x + 2, y, 44, -30, -70, 230, 900, goo=False)
    bits = body_parts(x, y, s.rnd, 70, 120, [("head-destroyed-jaw", 40), ("chunk-04-snout", 40), ("chunk-08", 40), ("chunk-02-bone", 40)])
    torso = Part(body, x, y, 0, goo=False)
    torso.anchor_bottom = True
    torso.rest = True
    s.parts = [torso, helm] + bits
    s.flash(x + 1, y - 42, 4, 2)
    for i in range(90):
        if i > 14:  # stands a moment without a head, then falls back
            torso.ang = min(90, (i - 14) ** 1.6 * 0.9)
        if i == 40:
            s.decals.append((x - 14, y - 2, GOO[0], 4))
        s.tick(t + i * DT)
    s.save("02-sniper-head")


def mine(seed=3):
    s = Scene(seed)
    x, y = W / 2, 88
    t = walk_in(s, x, y)
    live = LIVE.crop(LIVE.getbbox())
    legs = cut(live, live.height - 14, live.height)
    upper = cut(live, 0, live.height - 14)
    s.flash(x, y - 2, 12)
    s.smoke(x, y, 18)
    s.decals.append((x, y, (60, 54, 40), 7))
    up = Part(upper, x, y, 14, 12, -40, 170, 380)
    s.parts = [up] + body_parts(x, y, s.rnd, 90, 150, [("leg", 4), ("leg-bone", 4), ("chunk-01", 8), ("chunk-05", 8), ("chunk-06-bone", 6)])
    stump = Part(legs, x, y, 0, goo=False)
    stump.anchor_bottom = True
    stump.rest = True
    s.parts.append(stump)
    for i in range(80):
        if i == 30:
            stump.ang = 70
        s.tick(t + i * DT)
    s.save("03-mine")


def fire_legs_stay(seed=4):
    s = Scene(seed)
    x, y = W / 2, 84
    t = walk_in(s, x, y)
    live = LIVE.crop(LIVE.getbbox())
    split = live.height - 16
    top = Part(cut(live, 0, split), x, y, 16, goo=False, burn=(t, 1.8))
    top.anchor_bottom = True
    top.rest = True
    legs = Part(cut(live, split, live.height), x, y, 0, goo=False)
    legs.anchor_bottom = True
    legs.rest = True
    s.parts = [legs, top]
    for i in range(105):
        if i % 2 == 0 and i < 60:
            s.fire(x, y - 22, 3)
        if i % 4 == 0:
            s.smoke(x, y - 26, 1)
        if i == 62:
            s.parts.remove(top)
            s.decals.append((x, y + 2, (60, 58, 52), 5))
        if i == 95:
            legs.ang = -80
        s.tick(t + i * DT)
    s.save("04-fire-legs-stay")


def crowd_fire(seed=5):
    """A crowd walks into fire: each pig burns with its own timing. Shows the cost per unit (one sprite + shader)."""
    s = Scene(seed)
    rnd = s.rnd
    pigs = [[rnd.uniform(12, W - 12), rnd.uniform(20, 100), rnd.uniform(0.6, 1.8), rnd.randrange(8)] for _ in range(22)]
    for i in range(110):
        t = i * DT
        s.standing = []
        s.parts = []
        for p in pigs:
            px_, py_, ignite, ph = p
            frame = WALK[(i + ph) % 8]
            spr = frame.crop(frame.getbbox())
            if t < ignite:
                s.standing.append((spr, px_, py_ + i * 0.15))
                continue
            f = (t - ignite) / 1.4
            if f >= 1:
                continue
            q = Part(spr, px_ + rnd.uniform(-0.6, 0.6), py_ + i * 0.15, 0, goo=False, burn=(ignite, 1.4))
            q.anchor_bottom, q.rest = True, True
            q.ang = min(80, f * 120) * (1 if ph % 2 else -1)
            s.parts.append(q)
            if i % 2 == 0:
                s.fire(px_, py_ + i * 0.15 - 10, 2)
            if f > 0.9 and not any(abs(dx - px_) < 1 and abs(dy - py_) < 1 for dx, dy, _c, _r in s.decals):
                s.decals.append((px_, py_ + i * 0.15, (52, 48, 42), 4))
        s.tick(t)
    s.save("05-crowd-fire")


if __name__ == "__main__":
    fpv()
    sniper_head()
    mine()
    fire_legs_stay()
    crowd_fire()
