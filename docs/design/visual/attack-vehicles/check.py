"""Check the art files without changing them. Run with Python 3.10+ and Pillow."""

import json
from pathlib import Path

from PIL import Image, ImageChops, ImageOps

ROOT = Path(__file__).resolve().parent
INFANTRY = ROOT.parent / "attack-infantry"
VIEWS = ("straight", "diagonal", "side")
DIRECTIONS = ("n", "ne", "e", "se", "s", "sw", "w", "nw")
GROUND = "#938E7A"
with Image.open(INFANTRY / "palette.png") as sheet:
    PALETTE = set(sheet.convert("RGB").getdata())
assert len(PALETTE) == 48


def same(actual, expected, label):
    assert actual.size == expected.size, label
    diff = ImageChops.difference(actual.convert("RGBA"), expected.convert("RGBA"))
    assert not any(band.getbbox() for band in diff.split()), label


def read(path, size, count=1):
    with Image.open(path) as source:
        assert source.size == (size * count, size), path
        assert source.mode == "RGBA", path
        image = source.copy()
    colours = image.getcolors(256)
    assert colours and image.getbbox(), path
    for _, (r, g, b, a) in colours:
        assert a == 0 or (a == 255 and (r, g, b) in PALETTE), path
    return image


def offset(image, dx, dy):
    x, y, right, bottom = image.getbbox()
    assert 0 <= x + dx and right + dx <= image.width
    assert 0 <= y + dy and bottom + dy <= image.height
    result = Image.new("RGBA", image.size)
    result.alpha_composite(image, (dx, dy))
    return result


def stack(parts):
    result = Image.new("RGBA", parts[0].size)
    for part in parts:
        result.alpha_composite(part)
    return result


def strip(path, size):
    image = read(path, size, 4)
    return [image.crop((i * size, 0, (i + 1) * size, size)) for i in range(4)]


def check_turrets(folder, size):
    turrets = {}
    for direction in DIRECTIONS:
        layers = folder / "layers" / direction
        parts = [read(layers / f"{name}.png", size) for name in ("base", "hatch")]
        turrets[direction] = read(folder / f"{direction}.png", size)
        same(stack(parts), turrets[direction], direction)
    for east, west in zip(("ne", "e", "se"), ("nw", "w", "sw")):
        same(turrets[east], ImageOps.mirror(turrets[west]), east)
    assert len({image.tobytes() for image in turrets.values()}) == 8
    return turrets


def check_unit(unit, size, contact, widths, delay):
    folder = ROOT / unit
    move = folder / "move"
    setup = json.loads((move / "offsets.json").read_text(encoding="utf-8"))
    assert setup["size"] == size and setup["contact_y"] == contact
    assert setup["duration_ms"] == [delay] * 4
    assert setup["body_y"] == [0, -1, 0, 1]
    tank = unit == "old_tank"
    if tank:
        assert tuple(setup["directions"]) == DIRECTIONS
        turrets = check_turrets(folder / "turret", size)
        tx, ty = setup["turret_pivot"]
    moves, turn = [], []
    for index, view in enumerate(VIEWS):
        info = setup["views"][view]
        names = info["layers"]
        static = {k: read(folder / "layers" / view / f"{k}.png", size) for k in names}
        pose = read(folder / f"{view}.png", size)
        same(stack(list(static.values())), pose, (unit, view, "pose"))
        hull = stack([static[k] for k in names if k != "turret"])
        x, _, right, bottom = hull.getbbox()
        assert right - x == widths[index] and bottom == contact + 1, (unit, view)
        animated = {k: strip(move / "layers" / view / f"{k}.png", size)
                    for k in info["animated"]}
        for k, sequence in animated.items():
            same(sequence[0], static[k], (unit, view, k))
            if k.startswith("tyre-"):
                assert len({im.tobytes() for im in sequence}) == 4, (view, k)
                assert len({im.getbbox() for im in sequence}) == 1, (view, k)
            elif tank:
                # The last 7 rows contain only the tracks.
                tracks = [im.crop((0, contact - 6, size, contact + 1)) for im in sequence]
                assert len({im.tobytes() for im in tracks}) == 4, view
        frames = strip(move / f"unit_{unit}_{view}_move.png", size)
        same(frames[0], pose, (unit, view, "frame 0"))
        assert len({frame.tobytes() for frame in frames}) == 4
        for n, frame in enumerate(frames):
            dy = setup["body_y"][n]
            parts = {k: animated[k][n] if k in animated else offset(static[k], 0, dy)
                     for k in names}
            same(stack(list(parts.values())), frame, (unit, view, n))
            assert frame.getbbox()[3] == contact + 1, (unit, view, n)
            assert parts["hull"].getbbox()[1] == static["hull"].getbbox()[1] + dy
            if tank:
                px, py = info["pivot"]
                for direction, turret in turrets.items():
                    layer = offset(turret, px - tx, py - ty + dy)
                    if direction == info["direction"]:
                        same(layer, parts["turret"], (view, n, direction))
                    if view == "diagonal" and n == 0:
                        turn.append(stack([hull, layer]))
        moves.append(frames)
    return moves, turn


def lineup(tank, buggy, tick, recruit=False):
    margin = 0 if recruit else 60
    image = Image.new("RGBA", (464 - margin, 220), GROUND)
    for row, (group, frame, y, ground) in enumerate(
            ((tank, tick // 2, 112, 136), (buggy, tick % 4, 203, 93))):
        if recruit:
            pig = read(INFANTRY / "recruit" / f"{VIEWS[row]}.png", 80)
            left, _, right, sole = pig.getbbox()
            assert right - left == 36 and sole == 75
            image.alpha_composite(pig, (-4, y - 74))
        for x, sequence in zip((126, 251, 396), group):
            unit = sequence[frame]
            image.alpha_composite(unit, (x - margin - unit.width // 2, y - ground))
    return image


def enlarged(image, scale):
    return image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)


def check_gif(name, frames, delay):
    with Image.open(ROOT / name) as gif:
        assert gif.n_frames == len(frames) and gif.info["loop"] == 0
        for n, frame in enumerate(frames):
            gif.seek(n)
            assert gif.info["duration"] == delay, (name, n)
            same(gif, enlarged(frame, 4), (name, n))


def main():
    tank, turn = check_unit("old_tank", 176, 136, (90, 108, 108), 140)
    buggy, _ = check_unit("buggy", 112, 93, (60, 72, 72), 70)
    for name, scale in (("lineup.png", 4), ("lineup-phone.png", 2)):
        with Image.open(ROOT / name) as image:
            same(image, enlarged(lineup(tank, buggy, 0, True), scale), name)
    check_gif("move.gif", [lineup(tank, buggy, n) for n in range(8)], 70)
    ground = Image.new("RGBA", turn[0].size, GROUND)
    check_gif("turret.gif", [stack([ground, frame]) for frame in turn], 250)
    print("0 different pixels in 6 poses, 24 move frames, 8 turrets and 4 previews.")
    print("All 96 turret placements fit the moving hulls.")


if __name__ == "__main__":
    main()
