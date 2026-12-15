"""Check the armoured recruit without using another unit as a drawing template."""

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
NORMAL = ROOT / "source/normal-size"
META = json.loads((ROOT / "meta.json").read_text())
SIZE = META["frame_size"]
FOOT = META["ground_contact_row"]
VIEWS = ("straight", "diagonal")
# Eye edges, nostrils, ears, cheek and lower chin. Values index the shared palette.
MARKS = {
    "straight": {(47, 62): 23, (64, 62): 23, (52, 65): 0, (59, 65): 0,
                 (32, 60): 20, (79, 60): 20, (45, 68): 20, (55, 73): 20},
    "diagonal": {(37, 63): 23, (52, 64): 23, (35, 67): 0, (41, 69): 0,
                 (27, 58): 20, (67, 61): 19, (54, 69): 20, (48, 75): 20},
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


def bounds(image):
    left, top, right, bottom = image.getbbox()
    return right - left, bottom - top


def check_view(view, palette):
    helmet = Path("layers", view, "headgear.png")
    head = read(ROOT / helmet)
    full = read(ROOT / f"{view}.png")
    width, height = bounds(full)
    normal_width, normal_height = bounds(read(NORMAL / f"{view}.png"))
    ratio = height / bounds(read(ROOT.parent / "recruit" / f"{view}.png"))[1]
    if not 1.35 <= ratio <= 1.5 or width / normal_width <= height / normal_height:
        raise ValueError(f"Check the height and extra width in {view}.")
    depth = bounds(head)[1]
    target = bounds(read(NORMAL / helmet))[1] * height / normal_height
    if abs(depth - target) > 1 or head.getbbox()[1] != full.getbbox()[1]:
        raise ValueError(f"Check the helmet depth and position in {view}.")
    for xy, index in MARKS[view].items():
        if full.getpixel(xy) != palette[index]:
            raise ValueError(f"Check the face in {view} at {xy}.")

    body = Path("layers", view, "body.png")
    strip = read(ROOT / "walk" / body)
    walk = read(ROOT / "walk" / f"unit_armoured_recruit_{view}_walk.png")
    offsets = json.loads((ROOT / "walk/offsets.json").read_text())[view]
    base = read(ROOT / body)
    skin = set(palette[16:24])
    # Follow the chin below the cheeks. The hands can move separately.
    face = {(x, y): base.getpixel((x, y)) for y in range(73) for x in range(SIZE)
            if base.getpixel((x, y)) in skin}
    for y in range(73, SIZE):
        for x in range(SIZE):
            if (x, y - 1) in face and base.getpixel((x, y)) in skin:
                face[x, y] = base.getpixel((x, y))
    for n, offset in enumerate(offsets):
        dx, dy = offset["headgear"]
        for (x, y), colour in face.items():
            point = (SIZE * n + x + dx, y + dy)
            if strip.getpixel(point) != colour or walk.getpixel(point) != full.getpixel((x, y)):
                raise ValueError(f"Check the {view} face in frame {n} at {(x, y)}.")
        for xy, index in MARKS[view].items():
            if walk.getpixel((SIZE * n + xy[0] + dx, xy[1] + dy)) != palette[index]:
                raise ValueError(f"Check the {view} face in frame {n} at {xy}.")
        soles = [x for x in range(SIZE) if strip.getpixel((SIZE * n + x, FOOT))[3]]
        if not soles or any((x >= SIZE // 2) != (n < 4) for x in soles):
            raise ValueError(f"Check the support foot in {view}, frame {n}.")
    print(f"{view}   {width} x {height}   {ratio:.2f}x recruit   helmet {depth} px   8 frames")


def check_comparison():
    board = read(ROOT / "compare.png")
    columns = ((ROOT.parent / "recruit", 40), (ROOT.parent / "regular", 120),
               (NORMAL, 204), (ROOT, 306))
    for view, baseline in zip(VIEWS, (105, 201)):
        for folder, centre in columns:
            tile = read(folder / f"{view}.png")
            top = baseline - (FOOT if folder == ROOT else 74)
            left = centre - tile.width // 2
            x, y, right, bottom = tile.getbbox()
            sprite = tile.crop((x, y, right, bottom))
            crop = board.crop(((left + x) * 4, (top + y) * 4,
                               (left + right) * 4, (top + bottom) * 4))
            expected = Image.new("RGBA", sprite.size, "#938E7A")
            expected.alpha_composite(sprite)
            if expected.resize(crop.size, Image.Resampling.NEAREST) != crop:
                raise ValueError(f"Check the 4x comparison for {folder.name}/{view}.")
    print("8 poses at 4x on the same ground line in each view")


def main():
    check_comparison()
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
