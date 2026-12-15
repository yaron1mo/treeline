"""Check the nine faces with the original layers and guides."""
from pathlib import Path
from shutil import copyfile
import sys
from tempfile import TemporaryDirectory

FACES = Path(__file__).resolve().parent
BASE = FACES.parent
sys.path.insert(0, str(BASE.parent))
import check

# First row, then the first and last face pixel in each row.
MASKS = {
    "s": (44, [(32, 47)] * 5 + [(33, 46), (34, 45), (35, 44)]),
    "sw": (41, [(29, 32), (28, 38), (28, 39), (28, 39), (28, 38),
                (28, 37), (29, 37), (29, 36), (29, 35)]),
    "w": (45, [(31, 36), (31, 37), (30, 38), (31, 38), (31, 37),
               (31, 37), (32, 36)]),
}


def changes(path, variant, mask):
    before = check.load(BASE / path)
    after = check.load(variant / path)
    assert check.pixels(before) == check.pixels(after), path
    diff = {(x, y) for y in range(80) for x in range(80)
            if before.getpixel((x, y)) != after.getpixel((x, y))}
    assert diff <= mask, (path, diff - mask)
    return diff


def main():
    with TemporaryDirectory() as temp:
        work = Path(temp)
        (work / "guide").mkdir()
        for index, view in enumerate(check.VIEWS[:3]):
            top, spans = MASKS[view]
            mask = {(x, y) for y, (a, b) in enumerate(spans, top)
                    for x in range(a, b + 1)}
            layers = Path("layers") / view
            (work / layers).mkdir(parents=True)
            for path in (layers / "weapon.png", layers / "headgear.png",
                         Path("guide") / f"{view}.png", Path("guide") / f"{view}.json"):
                copyfile(BASE / path, work / path)
            seen = set()
            for name in ("V1", "V2", "V3"):
                pose = Path(f"{view}.png")
                body = layers / "body.png"
                for path in (pose, body):
                    copyfile(FACES / name / path, work / path)
                diff = changes(body, work, mask)
                assert diff == changes(pose, work, mask), (name, view)
                seen.add(check.load(work / pose).tobytes())
                result = check.measure(work, index, view)
                print(name, view, len(diff), "pixels changed, IoU", result.split(",")[-1])
            assert len(seen) == 3, (view, "duplicate face")


if __name__ == "__main__":
    main()
