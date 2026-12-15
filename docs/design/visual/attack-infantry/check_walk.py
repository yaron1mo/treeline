"""Check the walk strips and previews. Do not change the files."""

import json
from math import lcm

from PIL import Image, ImageSequence

from check import BIG, GROUND, ROOT, SIZES, SOLES, UNITS, VIEWS, compare, pixels


def frames(path, palette, unit):
    size = SIZES[unit]
    data = pixels(path, (8 * size, size))
    if set(data) - palette - {(0, 0, 0, 0)}:
        raise ValueError(f"Check the palette or alpha values in {path}.")
    result = []
    for n in range(8):
        tile = tuple(data[(y * 8 + n) * size + x] for y in range(size) for x in range(size))
        if max(i for i, p in enumerate(tile) if p[3]) // size != SOLES[unit]:
            raise ValueError(f"Check the soles in {path}, frame {n}.")
        result.append(tile)
    if len(set(result)) != 8:
        raise ValueError(f"Check for duplicate frames in {path}.")
    return result


def shifted(index, offset, size):
    dx, dy = offset
    x, y = index % size + dx, index // size + dy
    if not (0 <= x < size and 0 <= y < size):
        raise ValueError("An offset puts a pixel outside the frame.")
    return y * size + x


def check_view(unit, view, offsets, palette, skin):
    folder = ROOT / unit
    walk = folder / "walk"
    name = f"{unit}/{view}"
    size = SIZES[unit]
    full = frames(walk / f"unit_{unit}_{view}_walk.png", palette, unit)
    bodies = frames(walk / "layers" / view / "body.png", palette, unit)
    compare(name, full[0], pixels(folder / f"{view}.png", (size, size)))
    layers = {part: pixels(folder / "layers" / view / f"{part}.png", (size, size))
              for part in ("body", "weapon", "headgear")}
    compare(name, bodies[0], layers["body"])
    if offsets[0]["weapon"] != [0, 0] or offsets[0]["headgear"] != [0, 0]:
        raise ValueError(f"Check the first offsets for {name}.")
    last_row = {"commander": 49, BIG: 72}.get(unit, 52)
    face = {i: p for i, p in enumerate(full[0]) if i // size <= last_row and p in skin}
    for n, offset in enumerate(offsets):
        stack = list(bodies[n])
        for part in ("weapon", "headgear"):
            for i, p in enumerate(layers[part]):
                if p[3]:
                    stack[shifted(i, offset[part], size)] = p
        compare(f"{name} frame {n}", stack, full[n])
        if any(stack[shifted(i, offset["headgear"], size)] != p for i, p in face.items()):
            raise ValueError(f"Check the face in {name}, frame {n}.")
    print(f"{name}   8 stacks   0 different pixels")
    return full


def check_gif(path, scale, rows, timing):
    # Compare complete scan lines, including the ground and all repeated pixels.
    units = list(timing)
    period = lcm(*(sum(timing[u]) for u in units))
    changes = {0, period}
    for u in units:
        delays = timing[u]
        for start in range(0, period, sum(delays)):
            for n in range(8):
                changes.add(start + sum(delays[:n]))
    times = sorted(changes)
    width = scale * sum(SIZES[u] for u in units)
    height = max(SIZES[u] for u in units)
    with Image.open(path) as gif:
        if gif.info.get("loop") != 0 or gif.size != (width, height * scale * len(rows)):
            raise ValueError(f"Check the size or loop setting of {path}.")
        for frame, start, end in zip(ImageSequence.Iterator(gif), times[:-1], times[1:], strict=True):
            if frame.info["duration"] != end - start:
                raise ValueError(f"Check the delay in {path} at {start} ms.")
            actual = frame.convert("RGB").tobytes()
            for j, row in enumerate(rows):
                strips = []
                for u in units:
                    delays = timing[u]
                    t = start % sum(delays)
                    n = next(k for k in range(8) if t < sum(delays[:k + 1]))
                    strips.append(row[u][n])
                for y, parts in enumerate(zip(*strips, strict=True)):
                    expected = b"".join(parts) * scale
                    pos = (j * height + y) * width * scale * 3
                    if actual[pos:pos + len(expected)] != expected:
                        raise ValueError(f"Check {path} at {start} ms, row {y}.")
    print(f"{path.relative_to(ROOT)}   {period} ms   0 different pixels")


def main():
    swatches = pixels(ROOT / "palette.png", (128, 96))
    skin = {swatches[128 * 40 + x] for x in range(8, 128, 16)}
    timing, sheets = {}, {}
    for u in UNITS:
        record = json.loads((ROOT / u / "walk" / "offsets.json").read_text())
        timing[u] = record["duration_ms"]
        if len(timing[u]) != 8 or min(timing[u]) <= 0:
            raise ValueError(f"Check the delays for {u}.")
        for v in VIEWS:
            if [r["frame"] for r in record[v]] != list(range(8)):
                raise ValueError(f"Check the frame numbers for {u}/{v}.")
            sheets[u, v] = check_view(u, v, record[v], set(swatches), skin)

    for scale, file in [(2, "walk-lineup-phone.gif"), (4, "walk-lineup.gif")]:
        rgb = {p: bytes(p[:3]) * scale for p in set(swatches)}
        rgb[0, 0, 0, 0] = bytes(GROUND[:3]) * scale
        rows = []
        for v in VIEWS:
            row = {}
            for u in UNITS:
                size = SIZES[u]
                row[u] = [[b"".join(rgb[p] for p in tile[y:y + size]) for y in range(0, size**2, size)]
                          for tile in sheets[u, v]]
                if scale == 4:
                    check_gif(ROOT / u / "walk" / f"{v}.gif", scale, [row], {u: timing[u]})
                top = max(SOLES.values()) - SOLES[u]
                bottom = max(SIZES.values()) - size - top
                ground = bytes(GROUND[:3]) * size * scale
                row[u] = [[ground] * top + tile + [ground] * bottom for tile in row[u]]
            rows.append(row)
        check_gif(ROOT / file, scale, rows, timing)


if __name__ == "__main__":
    main()
