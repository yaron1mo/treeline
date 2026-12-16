"""Check every legal kit, all standing poses and the saved review sheets."""
from functools import cache
from itertools import combinations, product
import json
from time import perf_counter

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from generator import (ANCHORS, KIT, RAMPS, ROOT, SIZE, SLOTS, TIERS, anchors, call_sign,
                       guide_path, layer, layers, load, render, spawn, upgrade, validate)
from previews import ROSTER, PATHS, sheets

PALETTE = set((ROOT.parent / "palette.hex").read_text().split())
SKIN = {bytes.fromhex(c) for c in ("c76a56", "e58a70", "f9ac88", "ffc79b", "f7e4bf")}
MARKS = [s for n in range(KIT["max_marks"] + 1) for s in combinations(KIT["marks"], n)]


def check_data():
    assert spawn(100) == load(ROOT / "identity.json")
    assert set(PATHS) <= set(ROSTER)
    assert len({call_sign(spawn(i)) for i in ROSTER}) == len(ROSTER)
    for i in ROSTER:
        unit = spawn(i)
        saved = json.dumps(unit)
        for tier, spec in TIERS.items():
            for target in spec["next"]:
                kept, result = upgrade(unit, tier, target)
                assert json.dumps(kept) == saved and result == target
    for marks in (["pack", "pack"], ["bad"], list(KIT["marks"])):
        try:
            validate(dict(spawn(0), marks=marks))
        except ValueError:
            continue
        raise AssertionError(marks)
    for groups in RAMPS.values():
        for group, colors in groups.items():
            assert len(colors) == len(RAMPS["olive"][group]) and set(colors) <= PALETTE
    for folder in ("bodies", "items"):
        for path in (ROOT / folder).rglob("*.png"):
            with Image.open(path) as art:
                assert art.size == SIZE and art.mode == "RGBA", path
                assert bool(art.getbbox()) == (path.parent.name != "none"), path
                for _, (r, g, b, a) in art.getcolors(6400):
                    assert a in (0, 255) and (not a or bytes((r, g, b)).hex() in PALETTE), path


def check_width(sprite):
    phone = sprite.resize((160, 160), Image.Resampling.NEAREST)

    def skin(x, y):
        return bytes(phone.getpixel((x, y))[:3]) in SKIN

    # Measure the temple span on the eye row. Exclude ears, hair and beard.
    xs = [x for x in range(60, 100) if skin(x, 92)]
    ys = [y for y in range(84, 106) if skin(80, y)]
    w, h = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    assert 32 <= w <= 36 and h == 18 and w > h, (w, h)
    return w, h


@cache
def outline(alpha):
    mask = Image.frombytes("L", SIZE, alpha)
    assert mask.getbbox()[3] == 75
    # Close only the background connected to the outside of the canvas.
    outside = mask.copy()
    ImageDraw.floodfill(outside, (0, 0), 255)
    assert outside.getextrema() == (255, 255), "hole inside outline"
    pixels = set(zip(*np.nonzero(np.asarray(mask))))
    todo = [pixels.pop()]
    while todo:
        y, x = todo.pop()
        for dy, dx in product((-1, 0, 1), repeat=2):
            neighbor = y + dy, x + dx
            if neighbor in pixels:
                pixels.remove(neighbor)
                todo.append(neighbor)
    assert not pixels, ("detached", pixels)
    return np.asarray(mask) != 0


def check_fit(unit, tier, view, sprite, parts):
    by_slot = {key.split("-")[0]: im for key, im in parts}
    head = by_slot["face"].getchannel("A")
    helmet = by_slot["headgear"].getchannel("A")
    contact = ImageChops.multiply(head.filter(ImageFilter.MaxFilter(3)), helmet)
    assert contact.histogram()[255] >= 12, ("helmet", tier, view, unit)
    pos = anchors(tier, view)
    if TIERS[tier]["face"] in ("human", "mask") and view in ("s", "sw", "w"):
        eyes = layer("items/eyes/" + unit["face"], view)
        dx, dy = [p - r for p, r in zip(pos["head"], ANCHORS[view]["head"])]
        sample = sprite.crop((dx, dy, 80 + dx, 80 + dy))
        sample.paste((0, 0, 0, 0), mask=ImageChops.invert(eyes.getchannel("A")))
        assert sample.tobytes() == eyes.tobytes(), ("eyes", unit, tier, view)
    if view in ("nw", "n"):
        folder = ROOT.parent / TIERS[tier]["body"]
        tip = load(folder / "guide" / (view + ".json"))["points"]["tip"]
        equipment = by_slot["equipment"]
        assert equipment.tobytes() == layer(folder / "layers" / view, "weapon").tobytes()
        assert equipment.getbbox()[3] <= pos["head"][1]
        assert any(abs(x - tip[0]) <= 1 and abs(y - tip[1]) <= 1
                   and equipment.getpixel((x, y))[3]
                   and sprite.getpixel((x, y)) == equipment.getpixel((x, y))
                   for x in range(int(tip[0]) - 1, int(tip[0]) + 2)
                   for y in range(int(tip[1]) - 1, int(tip[1]) + 2)), ("rear", tier, view)
    if unit["neck"] != "none":
        bare = render(dict(unit, neck="none"), tier, view)
        # A scarf must stay within the original pose and in the collar band.
        assert sprite.getchannel("A").tobytes() == bare.getchannel("A").tobytes(), unit
        x, y = pos["neck"]
        l, top, r, bottom = ImageChops.difference(sprite.convert("RGB"), bare.convert("RGB")).getbbox()
        assert x - 13 <= l < r <= x + 14 and y - 7 <= top < bottom <= y + 6, (unit, tier, view)


def check_hold(body, view, spec):
    original = load(ROOT.parent / body / "guide" / (view + ".json"))
    points = spec["points"]
    for key in ("head", "crown", "belt", "face"):
        assert points[key] == original["points"][key], (body, key)
    front = layer("bodies/" + body + "/front", view)
    for key in ("tip", "left_glove", "right_glove"):
        x, y = points[key]
        assert front.getpixel((round(x), round(y)))[3], (body, key)
    assert front.getbbox()[0] < points["left_glove"][0] < points["head"][0]
    assert points["head"][0] < points["right_glove"][0] < front.getbbox()[2]


def check_pose(tier, view, sizes):
    guide = guide_path(tier, view)
    spec = load(guide.with_suffix(".json"))
    if view in TIERS[tier].get("kit_guides", ()):
        check_hold(TIERS[tier]["body"], view, spec)
    assert (spec["elevation"], spec["yaw"], spec["scale"]) == (40, KIT["views"].index(view) * 45, 1)
    for name, point in (("head", "head"), ("helmet", "crown")):
        actual = anchors(tier, view)[name]
        assert max(abs(p - q) for p, q in zip(actual, spec["points"][point])) <= 1
    with Image.open(guide.with_suffix(".png")) as target:
        reference = np.asarray(target.getchannel("A")) != 0
    worst, count = 2, 0
    for fields in product(*SLOTS.values()):
        unit = dict(zip(SLOTS, fields), seed=0)
        rendered = {}
        for marks in MARKS:
            unit["marks"] = list(marks)
            parts = list(layers(unit, tier, view))
            sprite = render(unit, tier, view)
            stacked = Image.new("RGBA", SIZE)
            for _, im in parts:
                stacked.paste(im, mask=im)
            assert sprite.tobytes() == stacked.tobytes(), ("stack", unit, tier, view)
            mask = outline(sprite.getchannel("A").tobytes())
            score = (reference & mask).sum() / (reference | mask).sum()
            assert score >= 0.85, (tier, view, unit, score)
            if score < worst:
                worst, example = score, fields + ("+".join(marks) or "none",)
            if not marks:
                check_fit(unit, tier, view, sprite, parts)
            if tier == KIT["start"] and view == "s":
                sizes[unit["face"]].add(check_width(sprite))
            rendered[marks] = sprite.tobytes()
            for mark in marks:
                shorter = tuple(other for other in marks if other != mark)
                assert rendered[shorter] != rendered[marks], ("hidden mark", unit, tier, view)
            count += 1
    print(tier, view, count, f"{worst:.5f}")
    return ",".join((tier, view, str(count), f"{worst:.5f}", *example))


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so that all checks run")
    start = perf_counter()
    check_data()
    sizes = {face: set() for face in KIT["faces"]}
    lines = ["tier,view,sprites,min_iou,face,headgear,neck,camo,marks"]
    for tier, view in product(TIERS, KIT["views"]):
        lines.append(check_pose(tier, view, sizes))
    for name, expected in sheets():
        with Image.open(ROOT / (name + ".png")) as saved:
            assert saved.size == expected.size and saved.tobytes() == expected.tobytes(), name
    print("South face sizes at 2x", sizes)
    (ROOT / "results.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Passed in {perf_counter() - start:.1f} s")


if __name__ == "__main__":
    main()
