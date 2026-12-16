"""Mock-up: the full attack (infantry + vehicles + aircraft) moves toward the line.

Uses approved sprites and v1 vehicle/aircraft concepts at their game size.
Usage: python3 tools/art/attack_scene.py <out.gif> <out.png>
"""
import random
import sys
from PIL import Image

V = "docs/design/visual/"
W, H = 640, 480
rnd = random.Random(4)


def load(p):
    im = Image.open(V + p).convert("RGBA")
    return im.crop(im.getbbox())


def load_full(p):
    """No crop: keeps walk frames on one shared grid, so they do not jitter."""
    return Image.open(V + p).convert("RGBA")


def ground():
    g = Image.new("RGBA", (W, H), (0x67, 0x7a, 0x4b, 255))
    px = g.load()
    for _ in range(260):                     # grass tufts and dirt patches
        x, y = rnd.randrange(W), rnd.randrange(H)
        c = rnd.choice([(0x5a, 0x6b, 0x40), (0x72, 0x86, 0x52), (0x7a, 0x6a, 0x4a)])
        for dx in range(rnd.randrange(2, 7)):
            for dy in range(rnd.randrange(1, 3)):
                if x + dx < W and y + dy < H:
                    px[x + dx, y + dy] = c + (255,)
    for y in range(H):                       # dirt road down the middle
        cx = 300 + int(18 * __import__("math").sin(y / 60))
        for x in range(cx - 34, cx + 34):
            if rnd.random() < 0.92:
                px[x, y] = (0x7e, 0x6c, 0x4c, 255) if rnd.random() < 0.8 else (0x6e, 0x5e, 0x42, 255)
    for x in range(0, W - 12, 14):           # our line: sandbags at the bottom
        for dx in range(12):
            for dy in range(6):
                px[x + dx, H - 18 + dy] = (0x9a, 0x84, 0x5e, 255) if dy not in (0, 5) and dx not in (0, 11) else (0x4e, 0x40, 0x2c, 255)
    return g


def main(gif, png):
    walk = [load(f"approved/recruit/ready-south/south-walk-0{i}.png") for i in range(1, 9)]
    sprites = {
        "old_tank": load("approved/vehicles/old_tank/straight.png"),
        "modern_tank": load("concepts/vehicles_v1/modern_tank_b_straight.png"),
        "ifv": load("concepts/vehicles_v1/ifv_b_straight.png"),
        "mrap": load("concepts/vehicles_v1/mrap_b_straight.png"),
        "buggy": load("concepts/vehicles_v1/buggy_b_straight.png"),
        "motorbike": load("concepts/vehicles_v1/motorbike_b_straight.png"),
        "van": load("concepts/vehicles_v1/van_b_straight.png"),
        "armoured": [load_full(f"approved/armoured_recruit/walk-south/armoured_recruit-walk-south-0{i}.png") for i in range(1, 5)],
        "commander": [load_full(f"approved/commander/walk-south/commander-walk-south-0{i}.png") for i in range(1, 5)],
        "heli": load("approved/aircraft/helicopter/straight.png"),
        "shahed": load("approved/aircraft/one_way_drone/straight.png"),
        "fpv": load("approved/aircraft/fpv/straight.png"),
        "uav": load("approved/aircraft/recon_uav/straight.png"),
    }
    # (sprite, x, start y, speed px/frame); vehicles slower than the herd
    units = [("old_tank", 110, 100, 0.8), ("modern_tank", 520, 90, 0.8), ("ifv", 300, 60, 0.9),
             ("mrap", 200, 190, 1.0), ("van", 590, 230, 0.9), ("buggy", 420, 220, 1.3), ("motorbike", 50, 250, 1.4),
             ("armoured", 250, 290, 1.1), ("armoured", 360, 296, 1.1), ("commander", 305, 270, 1.0)]
    herd = [(rnd.randrange(150, 480), rnd.randrange(310, 380), rnd.randrange(8)) for _ in range(22)]
    air = [("heli", 470, 110, 0.6, 40), ("shahed", 90, 60, 2.0, 44), ("fpv", 400, 200, 2.2, 26), ("fpv", 440, 214, 2.2, 26),
           ("uav", 210, 40, 0.5, 54)]
    bg = ground()
    frames = []
    for f in range(40):
        im = bg.copy()
        items = []
        for name, x, y0, sp in units:
            spr = sprites[name]
            if isinstance(spr, list):           # walking units: 4-frame cycle, no bob
                items.append((y0 + sp * f, spr[(f // 2) % 4], x, 0))
            else:
                items.append((y0 + sp * f, spr, x, (f // 3) % 2))
        for x, y0, ph in herd:
            items.append((y0 + 1.9 * f, walk[(f + ph) % 8], x, 0))
        for yy, sp, x, bob in sorted(items, key=lambda t: t[0] + t[1].height):
            im.alpha_composite(sp, (int(x - sp.width / 2), int(yy - sp.height + bob)))
        for name, x, y0, sp, alt in air:   # aircraft last: shadow on the ground, sprite above it
            s = sprites[name]
            y = int(y0 + sp * f)
            sh = Image.new("RGBA", s.size, (0, 0, 0, 0))
            sh.putalpha(s.getchannel("A").point(lambda a: 70 if a > 0 else 0))
            im.alpha_composite(sh, (int(x - s.width / 2 + 8), y - s.height + alt))
            im.alpha_composite(s, (int(x - s.width / 2), y - s.height))
        frames.append(im)
    frames[12].resize((W * 2, H * 2), Image.NEAREST).save(png)
    pf = [fr.resize((W * 2, H * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for fr in frames]
    pf[0].save(gif, save_all=True, append_images=pf[1:], duration=90, loop=0)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
