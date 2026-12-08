"""Stage 1 (#216) post-process: render passes -> pixel still.

Input: two float passes from recruit_build.py (top row first, RGBA):
  ids: R = part id / 32, G = camo noise (0..1), A = coverage
  nrm: RGB = world normal
Output: PIL RGBA image with
  - cel light: 3 bands (shadow / mid / light) from N.L, light from the upper left
  - every colour taken from the approved recruit palette (APPROVED_PALETTE)
  - 1 px dark outline around the silhouette
"""
import numpy as np
from PIL import Image

# The 27 colours of docs/design/visual/approved/recruit/final/diagonal-ready-01.png.
APPROVED_PALETTE = [
    (0, 0, 0), (38, 32, 23), (68, 65, 50), (82, 82, 63), (56, 49, 37),
    (138, 109, 76), (150, 94, 75), (165, 142, 120), (107, 83, 67), (98, 95, 95),
    (231, 143, 139), (151, 123, 98), (189, 166, 146), (170, 164, 140), (223, 163, 149),
    (130, 118, 102), (133, 88, 73), (120, 101, 74), (207, 182, 165), (91, 68, 58),
    (172, 122, 93), (203, 135, 124), (123, 63, 54), (214, 209, 162), (100, 51, 43),
    (78, 53, 44), (180, 88, 85),
]
OUTLINE = (0, 0, 0)

# part id -> (base tones, camo tones or None, camo threshold); tones = shadow, mid, light.
PART_TONES = {
    1: ([(56, 49, 37), (68, 65, 50), (82, 82, 63)],          # helmet: olive
        [(91, 68, 58), (120, 101, 74), (138, 109, 76)], 0.56),  # brown patches
    2: ([(150, 94, 75), (203, 135, 124), (231, 143, 139)], None, 0),   # pig skin
    3: ([(203, 135, 124), (231, 143, 139), (223, 163, 149)], None, 0),  # snout
    4: ([(123, 63, 54), (180, 88, 85), (203, 135, 124)], None, 0),     # ears
    5: ([(107, 83, 67), (138, 109, 76), (165, 142, 120)],    # torso: tan uniform
        [(56, 49, 37), (68, 65, 50), (82, 82, 63)], 0.58),
    6: ([(107, 83, 67), (138, 109, 76), (165, 142, 120)],    # arms (same cloth)
        [(56, 49, 37), (68, 65, 50), (82, 82, 63)], 0.58),
    7: ([(150, 94, 75), (203, 135, 124), (231, 143, 139)], None, 0),   # hands (pig skin)
    8: ([(91, 68, 58), (120, 101, 74), (151, 123, 98)],      # legs
        [(56, 49, 37), (68, 65, 50), (82, 82, 63)], 0.58),
    9: ([(38, 32, 23), (56, 49, 37), (78, 53, 44)], None, 0),          # boots
    10: ([(0, 0, 0), (38, 32, 23), (98, 95, 95)], None, 0),            # rifle
    11: ([(38, 32, 23), (38, 32, 23), (38, 32, 23)], None, 0),         # eyes
    12: ([(100, 51, 43), (100, 51, 43), (100, 51, 43)], None, 0),      # nostrils
    13: ([(56, 49, 37), (68, 65, 50), (82, 82, 63)],          # chest rig: olive
         [(91, 68, 58), (107, 83, 67), (120, 101, 74)], 0.6),
}
SHADOW_BELOW = 0.10   # N.L below this -> shadow tone
LIGHT_ABOVE = 0.62    # N.L above this -> light tone


def compose(ids, nrm, light_world):
    h, w = ids.shape[:2]
    out = np.zeros((h, w, 4), dtype=np.uint8)
    cover = ids[..., 3] > 0.5
    part = np.rint(ids[..., 0] * 32).astype(int)
    camo = ids[..., 1]
    n = nrm[..., :3]
    n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    ndl = n @ np.asarray(light_world, dtype=np.float32)
    band = np.where(ndl < SHADOW_BELOW, 0, np.where(ndl > LIGHT_ABOVE, 2, 1))
    for y in range(h):
        for x in range(w):
            if not cover[y, x]:
                continue
            base, patch, thr = PART_TONES.get(part[y, x], PART_TONES[5])
            tones = patch if (patch and camo[y, x] > thr) else base
            out[y, x, :3] = tones[band[y, x]]
            out[y, x, 3] = 255
    # 1 px outline: transparent pixels touching the body (4-neighbours).
    solid = out[..., 3] > 0
    ring = np.zeros_like(solid)
    ring[1:, :] |= solid[:-1, :]
    ring[:-1, :] |= solid[1:, :]
    ring[:, 1:] |= solid[:, :-1]
    ring[:, :-1] |= solid[:, 1:]
    ring &= ~solid
    out[ring] = (*OUTLINE, 255)
    img = Image.fromarray(out, "RGBA")
    assert_palette(img)
    return img


def assert_palette(img):
    allowed = set(APPROVED_PALETTE)
    used = {tuple(int(v) for v in p[:3]) for p in np.asarray(img).reshape(-1, 4) if p[3] > 0}
    bad = used - allowed
    if bad:
        raise ValueError(f"colours outside the approved palette: {sorted(bad)}")
