"""Build one Treeline infantry sprite. Use Python 3.11 and Pillow."""
import argparse
from functools import cache
import json
from pathlib import Path
from random import Random

from PIL import Image

ROOT = Path(__file__).resolve().parent
SIZE = (80, 80)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


KIT = load(ROOT / "kit.json")
RAMPS = load(ROOT / "ramps.json")
ANCHORS = load(ROOT / "anchors.json")
TIERS = KIT["tiers"]
SLOTS = {"face": KIT["faces"], "headgear": KIT["headgear"],
         "neck": KIT["neck"], "camo": list(RAMPS)}


def validate(unit):
    if set(unit) != set(KIT["preserve"]):
        raise ValueError("Check the identity fields in kit.json")
    if type(unit["seed"]) is not int or unit["seed"] < 0:
        raise ValueError("Use a nonnegative integer seed")
    for slot, ids in SLOTS.items():
        if unit[slot] not in ids:
            raise ValueError(f"Unknown {slot}: {unit[slot]}")
    marks = unit["marks"]
    if (not isinstance(marks, list) or len(marks) > KIT["max_marks"]
            or any(type(m) is not str or m not in KIT["marks"] for m in marks)
            or len(marks) != len(set(marks))):
        raise ValueError("Check the number and names of the marks")


def spawn(seed):
    rng = Random(seed)
    unit = {"seed": seed, **{key: rng.choice(ids) for key, ids in SLOTS.items()}}
    unit["marks"] = rng.sample(list(KIT["marks"]), rng.randint(0, KIT["max_marks"]))
    validate(unit)
    return unit


def call_sign(unit):
    # One-to-one for distinct seeds. No extra field in the save.
    number, letter = divmod(unit["seed"], 26)
    return f"{chr(65 + letter)}-{number:02d}"


def upgrade(unit, tier, target):
    validate(unit)
    if target not in TIERS[tier]["next"]:
        raise ValueError(f"Invalid upgrade: {tier} -> {target}")
    return unit, target


def guide_path(tier, view):
    spec = TIERS[tier]
    if view in spec.get("kit_guides", ()):
        return ROOT / "guides" / spec["body"] / view
    return ROOT.parent / spec["body"] / "guide" / view


@cache
def anchors(tier, view):
    ref = ANCHORS[view]
    points = load(guide_path(tier, view).with_suffix(".json"))["points"]
    # Round the displacement only once. The artist placed the reference pins.
    base = guide_path(KIT["start"], view).with_suffix(".json")
    origin = load(base)["points"]
    result = {}
    for slot, xy in ref.items():
        point = "crown" if slot == "helmet" else "belt" if slot in ("back", "vest", "arm") else "head"
        result[slot] = tuple(x + round(p - q) for x, p, q in
                             zip(xy, points[point], origin[point]))
    return result


@cache
def palette(camo, patch="."):
    def colors(name):
        ramp = RAMPS[name]
        cloth = ramp["cloth"].copy()
        if name == "woodland" and patch != ".":
            cloth[1:4] = ramp["panels"][1:4] if patch == "B" else ramp["flecks"]
        return [tuple(bytes.fromhex(c)) + (255,) for c in cloth + ramp["panels"] + ramp["flecks"]]
    return dict(zip(colors("olive"), colors(camo), strict=True))


# Keep the pattern at the same place on the cloth when an anchor moves.
# B uses the brown panels. G uses the green flecks.
WOODLAND = (
    "....BB.....GGG..",
    "...BBBB....GGGG.",
    "....BBBB.....GGG",
    "G.....BB.......G",
    "GGG.........BB..",
    ".GGG......BBBBB.",
    "...G...GG..BBB..",
    "......GGG.......",
    "BB....GGGG.....B",
    "BBB.....GG.....B",
    "BB..B...........",
    "....BBB.....GG..",
)


@cache
def layer(path, view, camo=None, delta=(0, 0)):
    with Image.open(ROOT / path / f"{view}.png") as file:
        im = file.convert("RGBA")
    if camo and camo != "olive":
        pattern = WOODLAND if camo == "woodland" else (".",)
        pixels = []
        for index, pixel in enumerate(im.getdata()):
            y, x = divmod(index, im.width)
            row = pattern[y % len(pattern)]
            replace = palette(camo, row[x % len(row)])
            pixels.append(replace.get(pixel, pixel))
        im.putdata(pixels)
    if delta != (0, 0):
        moved = Image.new("RGBA", SIZE)
        moved.paste(im, delta)
        im = moved
    return im


def layers(unit, tier, view):
    """Yield named, registered layers, back to front. Treat cached images as read-only."""
    validate(unit)
    body = TIERS[tier]
    pos = anchors(tier, view)
    rear = view in ("nw", "n")
    folder = "bodies/" + body["body"]
    camo = unit["camo"]

    def part(path, slot, recolor=False):
        delta = tuple(a - b for a, b in zip(pos[slot], ANCHORS[view][slot]))
        return path.replace("/", "-"), layer("items/" + path, view, camo if recolor else None, delta)

    front = "equipment", layer(folder + "/front", view)
    if rear:
        yield front
    yield "body", layer(folder + "/base", view, camo)
    for mark, slot in KIT["marks"].items():
        if slot != "helmet" and mark in unit["marks"]:
            yield part("mark/" + mark, slot)
    yield part("neck/" + unit["neck"], "neck")
    if not rear:
        yield front
    face = unit["face"] if body["face"] == "human" else body["face"]
    yield part("face/" + face, "head")
    if face == "mask" and not rear:
        yield part("eyes/" + unit["face"], "head")
    yield part("headgear/" + unit["headgear"], "helmet", True)
    for extra in body["extras"]:
        yield part("extra/" + extra, "helmet", extra in ("net", "audio"))
    for mark, slot in KIT["marks"].items():
        if slot == "helmet" and mark in unit["marks"]:
            yield part("mark/" + mark, slot)


def render(unit, tier, view):
    sprite = Image.new("RGBA", SIZE)
    for _, image in layers(unit, tier, view):
        sprite.alpha_composite(image)
    return sprite


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--seed", type=int)
    source.add_argument("--identity", type=Path)
    parser.add_argument("--tier", choices=TIERS, default=KIT["start"])
    parser.add_argument("--view", choices=KIT["views"], default="s")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--save", type=Path, help="Save the complete identity as JSON")
    parser.add_argument("--layers", action="store_true")
    args = parser.parse_args()
    unit = spawn(args.seed) if args.identity is None else load(args.identity)
    if args.out.suffix.lower() != ".png" or (args.save and args.save.suffix.lower() != ".json"):
        parser.error("Use .png for --out and .json for --save")
    sprite = render(unit, args.tier, args.view)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.layers:
        folder = args.out.with_suffix(".layers")
        folder.mkdir(exist_ok=False)
        for i, (name, image) in enumerate(layers(unit, args.tier, args.view)):
            image.save(folder / f"{i:02d}-{name}.png")
    sprite.save(args.out)
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        args.save.write_text(json.dumps(unit, indent=2) + "\n", encoding="utf-8")
    print(call_sign(unit), json.dumps(unit))


if __name__ == "__main__":
    main()
