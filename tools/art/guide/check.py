"""Check sprites in place. Do not fit, align or clip a sprite in this step."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from PIL import Image
import trimesh

from render import DEFAULT, VISUAL, camera, raster

COLUMNS = dict(recruit_straight=43, recruit_diagonal=43,
               old_tank_straight=68, old_tank_diagonal=80, old_tank_side=66)


def iou(art, mask):
    union = np.count_nonzero(art | mask)
    if not union or not mask.any():
        raise ValueError("Empty guide")
    return np.count_nonzero(art & mask) / union


def span(mask, x):
    ys = np.flatnonzero(mask[:, x])
    if not len(ys):
        raise ValueError(f"No pixels at x={x}")
    return int(ys[0]), int(ys[-1]+1)


def measure(mask, x, seam):
    start, stop = span(mask, x)
    if not start < seam < stop or not mask[start:stop, x].all():
        raise ValueError(f"Check the sample at x={x}, y={seam}")
    top, wall = seam-start, stop-seam
    return dict(start=start, seam=seam, top=top, wall=wall, ratio=round(top/wall, 4))


def brim(helmet, info, x):
    basis = camera(info["elevation"], info["yaw"])
    verts = helmet.vertices @ basis.T * info["scale"] + [*info["offset"], 0]
    coverage = raster(verts[helmet.faces], np.ones(len(helmet.faces), np.uint8), info["size"])
    return span(coverage, x)[1]


def boundaries(name, guide, art, info, helmet, x):
    if name.startswith("recruit_"):
        start, stop = span(art[:, :, 3], x)
        # Skip the crown. The first ink pixel below it starts the face.
        edge = np.flatnonzero(art[start+21:stop, x, 0] < 42)
        return brim(helmet, info, x), start+21+int(edge[0])
    # Find the first continuous shadow below the guide deck.
    _, stop = span(guide[:, :, 3], x)
    dark = guide[stop-21:stop, x, 0] < 160
    edge = np.flatnonzero(dark[:-2] & dark[1:-1] & dark[2:])
    # The red fender ends above the dark track. Read the sprite independently.
    start, end = span(art[:, :, 3], x)
    r, g, _ = art[start:end, x, :3].astype(int).T
    red = np.flatnonzero((r >= 80) & (r-g >= 20))
    track = start+int(red[-1])+1
    ink = np.flatnonzero(art[track:end, x, :3].max(axis=1) < 60)
    return stop-21+int(edge[0]), track+int(ink[0])


def check(folder, name, manual, helmet, palette):
    guides = folder / "guides"
    info = json.loads((guides / (name+".json")).read_text())
    guide = np.array(Image.open(guides / (name+".png")).convert("RGBA"))
    mask = np.array(Image.open(guides / (name+"_mask.png")).convert("L")) >= 128
    art = np.array(Image.open(folder / (name+".png")).convert("RGBA"))
    if art.shape != guide.shape or not np.array_equal(mask, guide[:, :, 3] >= 128):
        raise ValueError(f"{name}: check size and mask")
    if not np.isin(art[:, :, 3], [0, 255]).all():
        raise ValueError(f"{name}: partial alpha")
    alpha = art[:, :, 3] >= 128
    if not set(map(tuple, art[alpha, :3])) <= palette:
        raise ValueError(f"{name}: colour outside the M4 palette")
    score = iou(alpha, mask)
    result = dict(angle=folder.name, sprite=name, iou=round(score, 5),
                  result="PASS" if score >= .85 else "FAIL")
    if score < .85:
        return result
    if manual:
        x, g, a = manual
    else:
        x = COLUMNS[name]
        g, a = boundaries(name, guide, art, info, helmet, x)
    result["x"] = x
    for label, pixels, y in (("guide", mask, g), ("art", alpha, a)):
        for key, value in measure(pixels, x, y).items():
            result[label+"_"+key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT)
    parser.add_argument("--samples", type=Path, help="JSON with angle/name and [x, guide_y, art_y].")
    args = parser.parse_args()
    palette = np.array(Image.open(VISUAL / "attack-infantry/palette.png").convert("RGB"))
    colours = set(map(tuple, palette[::16, ::16].reshape(-1, 3)))
    if args.samples:
        samples = json.loads(args.samples.read_text(encoding="utf8"))
        helmet = None
    else:
        samples = {f"{a}/{name}": None for a in [40, 50, 60] for name in COLUMNS}
        scene = trimesh.load_scene(VISUAL / "style-test/astra/M2/recruit.glb", process=False)
        helmet = scene.geometry["helmet"]
    results = []
    for key, sample in samples.items():
        angle, name = key.split("/")
        results.append(check(args.out / angle, name, sample, helmet, colours))
    fields = list(dict.fromkeys(k for row in results for k in row))
    with (args.out / "results.csv").open("w", newline="", encoding="utf8") as file:
        writer = csv.DictWriter(file, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    passed = sum(row["result"] == "PASS" for row in results)
    print(f"{passed} of {len(results)} views pass. See {args.out / 'results.csv'}")
    if not results or passed != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
