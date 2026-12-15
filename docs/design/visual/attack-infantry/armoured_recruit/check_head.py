"""Check the armoured recruit without using another unit as a drawing template."""

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "source/old"
VIEWS = ("straight", "diagonal")
# Eye edges, nostrils, ears, cheek and lower chin. Values index the shared palette.
MARKS = {
    "straight": {(34, 45): 23, (45, 45): 23, (38, 48): 0, (42, 48): 0,
                 (24, 43): 19, (55, 43): 19, (45, 50): 20, (39, 53): 20},
    "diagonal": {(30, 46): 23, (38, 47): 23, (29, 50): 0, (31, 51): 0,
                 (23, 42): 19, (48, 48): 19, (42, 50): 20, (35, 54): 20},
}


def read(path):
    with Image.open(path) as image:
        return image.convert("RGBA")


def details(image, ink):
    """Ignore flat fills, simple edges and mostly empty blocks."""
    pixels = image.load()
    for y in range(image.height - 3):
        for x in range(image.width - 3):
            patch = tuple(pixels[x + i, y + j] for j in range(4) for i in range(4))
            if len(set(patch)) >= 4 and sum(p[3] and p != ink for p in patch) >= 8:
                yield patch


def check_view(view, palette):
    helmet = Path("layers", view, "headgear.png")
    head = read(ROOT / helmet)
    ref = read(ROOT.parent / "recruit" / helmet)
    _, top, _, end = head.getbbox()
    _, ref_top, _, ref_end = ref.getbbox()
    if end - top != ref_end - ref_top or abs(top - ref_top) > 1:
        raise ValueError(f"Check the helmet depth and position in {view}.")
    full = read(ROOT / f"{view}.png")
    for xy, index in MARKS[view].items():
        if full.getpixel(xy) != palette[index]:
            raise ValueError(f"Check the face in {view} at {xy}.")

    body = Path("layers", view, "body.png")
    strip = read(ROOT / "walk" / body)
    lower = (0, 56, 640, 80)
    if strip.crop(lower) != read(OLD / "walk" / body).crop(lower):
        raise ValueError(f"Check the vest and feet against the old {view} walk.")
    offsets = json.loads((ROOT / "walk/offsets.json").read_text())[view]
    base = read(ROOT / body)
    skin = set(palette[16:24])
    face = {(x, y): base.getpixel((x, y)) for y in range(55) for x in range(80)
            if base.getpixel((x, y)) in skin}
    for n, offset in enumerate(offsets):
        dx, dy = offset["headgear"]
        for (x, y), colour in face.items():
            if strip.getpixel((80 * n + x + dx, y + dy)) != colour:
                raise ValueError(f"Check the {view} face in frame {n} at {(x, y)}.")
    print(f"{view}   helmet {end - top} px   {len(face)} skin pixels   8 frames")


def main():
    swatches = read(ROOT.parent / "palette.png")
    palette = [swatches.getpixel((x, y)) for y in range(8, 96, 16) for x in range(8, 128, 16)]
    files = [Path("headgear-loose.png")]
    for view in VIEWS:
        check_view(view, palette)
        files.extend([Path(f"{view}.png"), Path("layers", view, "body.png"),
                      Path("layers", view, "headgear.png")])
    own = {patch for file in files for patch in details(read(ROOT / file), palette[0])}
    for unit in ("recruit", "regular", "special_forces"):
        for file in files:
            if not own.isdisjoint(details(read(ROOT.parent / unit / file), palette[0])):
                raise ValueError(f"Inspect the shared 4 x 4 detail in {unit}/{file}.")
    print("0 shared detailed 4 x 4 blocks in the ready poses, bodies and helmets")


if __name__ == "__main__":
    main()
