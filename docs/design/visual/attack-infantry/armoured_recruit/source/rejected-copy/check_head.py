"""Compare the head in each walk frame with the M4 recruit."""

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
RECRUIT = ROOT.parent / "recruit"

# The head fills the top of the sprite through row 45.
# These spans follow the face and ears on rows 46 to 52. Include both ends.
SPANS = {
    "straight": [(32, 49), (32, 49), (33, 48), (34, 47), (35, 45), (35, 44), (36, 44)],
    "diagonal": [(30, 54), (30, 54), (31, 55), (30, 54), (31, 53), (31, 53), (32, 40)],
}


def read(path):
    with Image.open(path) as image:
        return image.convert("RGBA")


def head_pixels(view):
    ref = read(RECRUIT / f"{view}.png")
    for y in range(53):
        left, right = (0, 79) if y < 46 else SPANS[view][y - 46]
        for x in range(80):
            ear = view == "straight" and y == 46 and x in (24, 25, 54, 55)
            colour = ref.getpixel((x, y))
            if colour[3] and (ear or left <= x <= right):
                yield x, y, colour


def main():
    offsets = json.loads((ROOT / "walk/offsets.json").read_text())
    for item in ["headgear-loose.png", *(f"layers/{v}/headgear.png" for v in SPANS)]:
        if read(ROOT / item).tobytes() != read(RECRUIT / item).tobytes():
            raise ValueError(f"Check {item} against the recruit.")
    for view in SPANS:
        pixels = list(head_pixels(view))
        strip = read(ROOT / "walk" / f"unit_armoured_recruit_{view}_walk.png")
        for frame in range(8):
            dx, dy = offsets[view][frame]["headgear"]
            for x, y, colour in pixels:
                if strip.getpixel((80 * frame + x + dx, y + dy)) != colour:
                    raise ValueError(f"Check {view} frame {frame} at head pixel ({x}, {y}).")
        print(f"{view}   {len(pixels)} head pixels per frame   8 frames   0 different pixels")


if __name__ == "__main__":
    main()
