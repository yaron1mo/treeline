"""Stage 1 (#216): compare sheet, approved recruit vs the 3D-rendered recruit.

Rows: 1x | 4x | phone size (a 390 px wide battlefield frame, body about 1 cm:
390 pt is about 6.1 cm on an iPhone, so 1 cm is about 64 px).
Usage: python tools/art/pipeline3d/recruit_compare.py [stage1_dir]
"""
import os
import random
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
APPROVED = os.path.join(REPO, "docs", "design", "visual", "approved", "recruit", "final")
STAGE1 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    REPO, "docs", "design", "visual", "mockups", "pipeline-experiment", "stage1")

BG = (0x6b, 0x7a, 0x4a, 255)          # preview background from standard.md section 9
SHEET_BG = (40, 40, 40, 255)
TEXT = (230, 230, 220, 255)
PHONE_W, PHONE_H = 390, 300
PHONE_BODY_PX = 64                   # about 1 cm on the phone (standard.md 8a)


def load(path):
    return Image.open(path).convert("RGBA")


def ground(w, h, seed=7):
    rnd = random.Random(seed)
    g = Image.new("RGBA", (w, h), BG)
    px = g.load()
    for _ in range(w * h // 400):
        x, y = rnd.randrange(w), rnd.randrange(h)
        c = rnd.choice([(0x5a, 0x6b, 0x40), (0x72, 0x86, 0x52), (0x7a, 0x6a, 0x4a)])
        for dx in range(rnd.randrange(2, 7)):
            for dy in range(rnd.randrange(1, 3)):
                if x + dx < w and y + dy < h:
                    px[x + dx, y + dy] = c + (255,)
    return g


def scaled(im, factor):
    return im.resize((round(im.width * factor), round(im.height * factor)), Image.NEAREST)


def phone_frame(sprites):
    """sprites: list of (label, image). Each sprite is placed twice in the field."""
    frame = ground(PHONE_W, PHONE_H)
    body = max(im.getbbox()[3] - im.getbbox()[1] for _, im in sprites)
    f = PHONE_BODY_PX / body
    d = ImageDraw.Draw(frame)
    cols = len(sprites)
    for i, (label, im) in enumerate(sprites):
        s = scaled(im, f)
        x = int((i + 0.5) * PHONE_W / cols - s.width / 2)
        frame.alpha_composite(s, (x, 20))
        frame.alpha_composite(s, (x + 18, 140))
        d.text((x + 6, PHONE_H - 16), label, fill=(20, 20, 20, 255))
    return frame


def main():
    a_front = load(os.path.join(APPROVED, "straight-ready-01.png"))
    a_diag = load(os.path.join(APPROVED, "diagonal-ready-01.png"))
    t_front = load(os.path.join(STAGE1, "recruit-3d-front.png"))
    t_diag = load(os.path.join(STAGE1, "recruit-3d-diagonal.png"))
    cells = [("approved front", a_front), ("3D front", t_front),
             ("approved diagonal", a_diag), ("3D diagonal", t_diag)]
    pad = 16
    w = pad + 4 * (320 + pad)
    h = 40 + 80 + 40 + 320 + 40 + PHONE_H + pad
    sheet = Image.new("RGBA", (w, h), SHEET_BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 8), "Stage 1 (#216): approved recruit vs Blender 3D render, 60 deg camera, "
           "approved palette, 1 px outline", fill=TEXT)
    y1 = 40
    for i, (label, im) in enumerate(cells):            # 1x on the preview ground
        x = pad + i * (320 + pad)
        cell = Image.new("RGBA", (80, 80), BG)
        cell.alpha_composite(im)
        sheet.alpha_composite(cell, (x, y1))
        bb = im.getbbox()
        d.text((x + 90, y1 + 4), f"{label}\n1x, body {bb[3] - bb[1]} px", fill=TEXT)
    y2 = y1 + 80 + 40
    d.text((pad, y2 - 20), "4x", fill=TEXT)
    for i, (label, im) in enumerate(cells):            # 4x
        x = pad + i * (320 + pad)
        cell = Image.new("RGBA", (80, 80), BG)
        cell.alpha_composite(im)
        sheet.alpha_composite(scaled(cell, 4), (x, y2))
    y3 = y2 + 320 + 40
    d.text((pad, y3 - 20), f"phone size: {PHONE_W} px wide battlefield frame, "
           "body about 1 cm", fill=TEXT)
    sheet.alpha_composite(phone_frame([("approved", a_front), ("3D", t_front)]), (pad, y3))
    sheet.alpha_composite(phone_frame([("approved", a_diag), ("3D", t_diag)]),
                          (pad + PHONE_W + pad, y3))
    out = os.path.join(STAGE1, "compare.png")
    sheet.convert("RGB").save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
