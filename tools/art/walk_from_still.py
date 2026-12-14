"""Make a 4-frame front walk cycle from one approved still sprite.

Frames: left step, pass, right step, pass. The stepping foot goes 1 px down,
the other foot lifts 2 px, the body bobs 1 px, arms swing against the legs.
Usage: python3 tools/art/walk_from_still.py <out_dir>
"""
import sys
from PIL import Image

A = "docs/design/visual/approved/"
UNITS = {
    # sprite, leg_top row, centre x, arm columns (left max, right min), arm rows, flag box
    "armoured_recruit": dict(src=A + "armoured_recruit/v2/straight.png", leg_top=77, cx=48,
                             arms=(24, 71), arm_rows=(44, 76), flag=None),
    "commander": dict(src=A + "commander/straight.png", leg_top=66, cx=40,
                      arms=(27, 53), arm_rows=(42, 62), flag=(52, 8, 64, 26)),
}


def region(im, box):
    return im.crop(box)


def frames_for(cfg):
    src = Image.open(cfg["src"]).convert("RGBA")
    w, h = src.size
    lt, cx = cfg["leg_top"], cfg["cx"]
    body = src.copy()
    body.paste((0, 0, 0, 0), (0, lt, w, h))
    legL = region(src, (0, lt, cx, h))
    legR = region(src, (cx, lt, w, h))
    aL0, aR0 = cfg["arms"]
    r0, r1 = cfg["arm_rows"]
    armL = body.crop((0, r0, aL0, r1))
    armR = body.crop((aR0, r0, w, r1))
    torso = body.copy()
    torso.paste((0, 0, 0, 0), (0, r0, aL0, r1))
    torso.paste((0, 0, 0, 0), (aR0, r0, w, r1))
    flag = None
    if cfg["flag"]:
        fb = cfg["flag"]
        flag = torso.crop(fb)
        torso.paste((0, 0, 0, 0), fb)
    out = []
    # (left leg dy, right leg dy, body dy, left arm dy, right arm dy, flag dx)
    poses = [(1, -2, -1, -1, 1, 1), (0, 0, 0, 0, 0, 0), (-2, 1, -1, 1, -1, -1), (0, 0, 0, 0, 0, 0)]
    for ll, rl, bd, al, ar, fx in poses:
        f = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        for leg, x0, dy in ((legL, 0, ll), (legR, cx, rl)):
            if dy > 0:               # fill the gap above a lowered foot with its top row
                top = leg.crop((0, 0, leg.width, 1))
                for k in range(dy):
                    f.alpha_composite(top, (x0, lt + k))
            f.alpha_composite(leg, (x0, lt + dy))
        f.alpha_composite(torso, (0, bd))
        f.alpha_composite(armL, (0, r0 + bd + al))
        f.alpha_composite(armR, (aR0, r0 + bd + ar))
        if flag is not None:
            f.alpha_composite(flag, (cfg["flag"][0] + fx, cfg["flag"][1] + bd))
        out.append(f)
    return out


if __name__ == "__main__":
    out = sys.argv[1]
    for name, cfg in UNITS.items():
        for i, f in enumerate(frames_for(cfg)):
            f.save(f"{out}/{name}-walk-south-0{i + 1}.png")
