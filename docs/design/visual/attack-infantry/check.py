from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
UNITS = ("recruit", "regular", "special_forces", "armoured_recruit", "commander")
VIEWS = ("straight", "diagonal")
LAYERS = ("body", "weapon", "headgear")
GROUND = (147, 142, 122, 255)


def pixels(path, size=(80, 80)):
    with Image.open(path) as image:
        if image.size != size:
            raise ValueError(f"{path} has size {image.size}. Expected {size}.")
        return list(image.convert("RGBA").getdata())


def sprite(path, palette):
    data = pixels(path)
    visible = set(data) - {(0, 0, 0, 0)}
    if not visible or visible - palette or len(visible) == len(set(data)):
        raise ValueError(f"Check the colours or transparency of {path}.")
    return data


def compare(name, actual, expected):
    count = sum(a != b for a, b in zip(actual, expected, strict=True))
    if count:
        raise ValueError(f"{name} has {count} different pixels.")


def main():
    swatches = pixels(ROOT / "palette.png", (128, 96))
    palette = set(swatches)
    if len(palette) != 48 or any(p[3] != 255 for p in palette):
        raise ValueError("The palette must have 48 opaque colours.")
    sheet = {}
    for unit in UNITS:
        folder = ROOT / unit
        sprite(folder / "headgear-loose.png", palette)
        for view in VIEWS:
            name = f"{unit}/{view}"
            full = sprite(folder / f"{view}.png", palette)
            layers = [sprite(folder / "layers" / view / f"{part}.png", palette)
                      for part in LAYERS]
            stack = [h if h[3] else w if w[3] else b for b, w, h in zip(*layers)]
            compare(name, stack, full)
            occupied = [i for i, p in enumerate(full) if p[3]]
            if max(occupied) // 80 != 74:
                raise ValueError(f"Check the feet of {name}.")
            if unit == "recruit":
                base = pixels(ROOT.parent / "style-test" / "astra" / "M4" / f"{view}.png")
                compare(name + " outline", [p[3] for p in full], [p[3] for p in base])
            width = max(i % 80 for i in occupied) - min(i % 80 for i in occupied) + 1
            print(f"{name}   width {width} px   0 different pixels")
            sheet[unit, view] = full

    for scale, file in [(2, "lineup-phone.png"), (4, "lineup.png")]:
        width, height = 400 * scale, 160 * scale
        data = pixels(ROOT / file, (width, height))
        for i, pixel in enumerate(data):
            x, y = (i % width) // scale, (i // width) // scale
            source = sheet[UNITS[x // 80], VIEWS[y // 80]][y % 80 * 80 + x % 80]
            if pixel != (source if source[3] else GROUND):
                raise ValueError(f"Check {file} at {i % width}, {i // width}.")
        print(f"{file}   0 different pixels")


if __name__ == "__main__":
    main()
