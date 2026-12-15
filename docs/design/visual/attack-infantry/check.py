import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
UNITS = ("recruit", "regular", "special_forces", "armoured_recruit", "commander")
VIEWS = ("straight", "diagonal")
LAYERS = ("body", "weapon", "headgear")
GROUND = (147, 142, 122, 255)
BIG = "armoured_recruit"
SIZES = {u: 112 if u == BIG else 80 for u in UNITS}
SOLES = {u: 104 if u == BIG else 74 for u in UNITS}


def pixels(path, size=(80, 80)):
    with Image.open(path) as image:
        if image.size != size:
            raise ValueError(f"{path} has size {image.size}. Expected {size}.")
        return list(image.convert("RGBA").getdata())


def sprite(path, palette, size):
    data = pixels(path, (size, size))
    visible = set(data) - {(0, 0, 0, 0)}
    if not visible or visible - palette or len(visible) == len(set(data)):
        raise ValueError(f"Check the colours or transparency of {path}.")
    return data


def compare(name, actual, expected):
    count = sum(a != b for a, b in zip(actual, expected, strict=True))
    if count:
        raise ValueError(f"{name} has {count} different pixels.")


def main():
    meta = json.loads((ROOT / BIG / "meta.json").read_text())
    if (meta["frame_size"], meta["ground_contact_row"], meta["frames"]) != (SIZES[BIG], SOLES[BIG], 8):
        raise ValueError("Check the armoured recruit canvas, foot row and frame count.")
    swatches = pixels(ROOT / "palette.png", (128, 96))
    palette = set(swatches)
    if len(palette) != 48 or any(p[3] != 255 for p in palette):
        raise ValueError("The palette must have 48 opaque colours.")
    sheet = {}
    for unit in UNITS:
        folder = ROOT / unit
        size = SIZES[unit]
        sprite(folder / "headgear-loose.png", palette, size)
        for view in VIEWS:
            name = f"{unit}/{view}"
            full = sprite(folder / f"{view}.png", palette, size)
            layers = [sprite(folder / "layers" / view / f"{part}.png", palette, size)
                      for part in LAYERS]
            stack = [h if h[3] else w if w[3] else b for b, w, h in zip(*layers)]
            compare(name, stack, full)
            occupied = [i for i, p in enumerate(full) if p[3]]
            if max(occupied) // size != SOLES[unit]:
                raise ValueError(f"Check the feet of {name}.")
            if unit == "recruit":
                base = pixels(ROOT.parent / "style-test" / "astra" / "M4" / f"{view}.png")
                compare(name + " outline", [p[3] for p in full], [p[3] for p in base])
            width = max(i % size for i in occupied) - min(i % size for i in occupied) + 1
            print(f"{name}   width {width} px   0 different pixels")
            sheet[unit, view] = full

    for scale, file in [(2, "lineup-phone.png"), (4, "lineup.png")]:
        height = max(SIZES.values())
        board = Image.new("RGBA", (sum(SIZES.values()), height * len(VIEWS)), GROUND)
        for j, view in enumerate(VIEWS):
            x = 0
            for unit, size in SIZES.items():
                tile = Image.new("RGBA", (size, size))
                tile.putdata(sheet[unit, view])
                board.alpha_composite(tile, (x, j * height + max(SOLES.values()) - SOLES[unit]))
                x += size
        expected = board.resize((board.width * scale, board.height * scale), Image.Resampling.NEAREST)
        compare(file, pixels(ROOT / file, expected.size), expected.getdata())
        print(f"{file}   0 different pixels")


if __name__ == "__main__":
    main()
