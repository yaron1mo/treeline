"""Check the stage 1 sprites. Run with Python 3 and Pillow."""
import json
from pathlib import Path
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parent
UNITS = ("rifle_squad", "marksman", "sniper", "machine_gun")
VIEWS = ("s", "sw", "w", "nw", "n")
PALETTE = {bytes.fromhex(line) for line in
           (ROOT / "palette.hex").read_text().splitlines()}


def load(path):
    with Image.open(path) as im:
        assert im.size == (80, 80) and im.mode == "RGBA", path
        return im.copy()


def pixels(im):
    return {(i % 80, i // 80) for i, a in
            enumerate(im.getchannel("A").getdata()) if a}


def check_art(path):
    im = load(path)
    for count, (r, g, b, a) in im.getcolors(6400):
        assert a in (0, 255), path
        assert not a or bytes((r, g, b)) in PALETTE, path
    remaining = pixels(im)
    assert remaining, path
    todo = [remaining.pop()]
    while todo:
        x, y = todo.pop()
        for u in range(x-1, x+2):
            for v in range(y-1, y+2):
                if (u, v) in remaining:
                    remaining.remove((u, v))
                    todo.append((u, v))
    assert not remaining, (path, "detached pixels", len(remaining))
    return im


def measure(unit, index, view):
    folder = ROOT / unit
    full = check_art(folder / (view+".png"))
    layers = folder / "layers" / view
    body, item, hat = [check_art(layers / (name+".png"))
                       for name in ("body", "weapon", "headgear")]
    assert not pixels(item) & pixels(hat), (unit, view)
    merged = Image.alpha_composite(Image.alpha_composite(body, item), hat)
    assert merged.tobytes() == full.tobytes(), (unit, view)
    assert body.getbbox()[3] == full.getbbox()[3] == 75, (unit, view)
    guide = folder / "guide" / view
    spec = json.loads(guide.with_suffix(".json").read_text())
    assert (spec["elevation"], spec["yaw"], spec["scale"]) == (40, 45*index, 1)
    if view in ("nw", "n"):
        # A large helmet can hide a misplaced tip in the overall IoU score.
        tip_x, tip_y = spec["points"]["tip"]
        visible = pixels(item)
        assert any(abs(x-tip_x) <= 1 and abs(y-tip_y) <= 1
                   for x, y in visible), (unit, view, "tip")
        assert not visible & pixels(body), (unit, view, "body overlap")
        assert item.getbbox()[3] <= spec["points"]["head"][1], (unit, view, "side")
    target = pixels(load(guide.with_suffix(".png")))
    actual = pixels(full)
    common, total = len(target & actual), len(target | actual)
    assert common / total >= 0.85, (unit, view, common, total)
    x, y, right, bottom = full.getbbox()
    return f"{unit},{view},{right-x},{bottom-y},{common},{total},{common/total:.5f}"


def main():
    assert len(PALETTE) == 56
    lines = ["unit,view,width,height,intersection,union,iou"]
    for unit in UNITS:
        check_art(ROOT / unit / "headgear-loose.png")
        lines.extend(measure(unit, i, v) for i, v in enumerate(VIEWS))
    path = ROOT / "results.csv"
    report = "\n".join(lines)+"\n"
    if "--write" in sys.argv:
        path.write_text(report, encoding="utf8", newline="\n")
    else:
        assert report == path.read_text(encoding="utf8"), "Update results.csv"
    count = len(UNITS) * len(VIEWS)
    print(f"{count} poses, {3*count} layers and {len(UNITS)} loose items pass.")
    print("Lowest IoU", min(row.rsplit(",", 1)[1] for row in lines[1:]))


if __name__ == "__main__":
    main()
