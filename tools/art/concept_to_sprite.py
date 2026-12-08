"""Convert a large generated concept sheet (poses side by side on white) into
native-grid game sprites (standard.md 10c).

Steps: cut each pose, match the recruit's body height (51 px), mode-downscale
(each target pixel takes the most common source colour of its block, so no
blur), quantize to the sheet's own palette, drop the white background, put the
feet on the recruit baseline in an 80 x 80 frame.

Usage: python3 tools/art/concept_to_sprite.py <sheet.png> <out_dir> <name1,name2,...> [body_px]
"""
import sys
from collections import Counter
import numpy as np
from PIL import Image

FRAME = 80
BASE_Y = 67          # recruit feet row in its 80 x 80 frame
CX = 38


def segments(fg):
    cols = fg.any(axis=0)
    segs, start = [], None
    for x, c in enumerate(cols):
        if c and start is None:
            start = x
        if not c and start is not None:
            if x - start > 40:
                segs.append((start, x))
            start = None
    return segs


def mode_downscale(rgba, fg, k):
    h, w = fg.shape
    oh, ow = int(round(h / k)), int(round(w / k))
    out = np.zeros((oh, ow, 4), np.uint8)
    for j in range(oh):
        for i in range(ow):
            y0, y1 = int(j * k), max(int(j * k) + 1, int((j + 1) * k))
            x0, x1 = int(i * k), max(int(i * k) + 1, int((i + 1) * k))
            m = fg[y0:y1, x0:x1]
            if m.mean() < 0.45:
                continue
            px = rgba[y0:y1, x0:x1][m][:, :3] // 6 * 6
            c = Counter(map(tuple, px)).most_common(1)[0][0]
            out[j, i] = (*c, 255)
    return out


def main(sheet, out, names, body_px=51):
    im = Image.open(sheet).convert("RGBA")
    a = np.array(im)
    fg = (a[..., 3] > 128) & (a[..., :3].min(axis=2) < 232)
    segs = segments(fg)
    # one scale for the whole sheet, from the first pose (the idle pose)
    s0, e0 = segs[0]
    ys = np.where(fg[:, s0:e0].any(axis=1))[0]
    k = (ys.max() - ys.min()) / float(body_px)
    pal_src = Image.fromarray(a[..., :3][fg].reshape(-1, 1, 3)).quantize(48, method=Image.MAXCOVERAGE)
    for (s, e), name in zip(segs, names):
        ys = np.where(fg[:, s:e].any(axis=1))[0]
        crop = a[ys.min():ys.max() + 1, s:e]
        small = mode_downscale(crop, fg[ys.min():ys.max() + 1, s:e], k)
        sp = Image.fromarray(small, "RGBA")
        rgb = sp.convert("RGB").quantize(palette=pal_src, dither=Image.NONE).convert("RGB")
        sp = Image.merge("RGBA", (*rgb.split(), sp.getchannel("A")))
        frame = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
        frame.alpha_composite(sp, (CX - sp.width // 2, BASE_Y - sp.height + 1))
        frame.save(f"{out}/{name}.png")
        print(name, sp.size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3].split(","), int(sys.argv[4]) if len(sys.argv) > 4 else 51)
