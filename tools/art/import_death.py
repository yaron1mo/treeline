"""Copy a drawn death (docs/design/visual/deaths/recruit_<name>/) into the game:
unity/Assets/Resources/Art/Deaths/recruit_<name>_<view>/ with meta.json and Unity .meta files (copied from the headshot,
new guids). The game pivot is the walk pivot: 25 px above the feet ground point of the art.
Usage: python tools/art/import_death.py <source deaths dir> <name> [<name> ...]   (run from the repo root)"""
import json, os, shutil, sys, uuid

ROOT = os.getcwd()
DEST = os.path.join(ROOT, "unity/Assets/Resources/Art/Deaths")
TEMPLATE = os.path.join(DEST, "recruit_headshot_diagonal")
FOLDER_META = os.path.join(DEST, "recruit_headshot_diagonal.meta")
WALK_PIVOT_ABOVE_FEET = 25


def with_new_guid(src, dst):
    lines = open(src, encoding="utf-8").read().splitlines()
    lines = ["guid: " + uuid.uuid4().hex if l.startswith("guid: ") else l for l in lines]
    open(dst, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


def main():
    src_root, names = sys.argv[1], sys.argv[2:]
    for name in names:
        src = os.path.join(src_root, "recruit_" + name)
        meta = json.load(open(os.path.join(src, "meta.json"), encoding="utf-8"))
        for view in ("diagonal", "straight"):
            png = "unit_recruit_%s_death_%s.png" % (view, name)
            folder = os.path.join(DEST, "recruit_%s_%s" % (name, view))
            os.makedirs(folder, exist_ok=True)
            if not os.path.exists(folder + ".meta"):
                with_new_guid(FOLDER_META, folder + ".meta")
            shutil.copyfile(os.path.join(src, png), os.path.join(folder, png))
            px, py = meta["pivot"]
            game = {"frame_size": meta["frame_size"], "frames": meta["frames"], "fps": meta["fps"],
                    "pivot": [px, py - WALK_PIVOT_ABOVE_FEET], "file": png}
            open(os.path.join(folder, "meta.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(game, indent=2) + "\n")
            for f, t in ((png, "unit_recruit_diagonal_death_headshot.png.meta"), ("meta.json", "meta.json.meta")):
                if not os.path.exists(os.path.join(folder, f + ".meta")):
                    with_new_guid(os.path.join(TEMPLATE, t), os.path.join(folder, f + ".meta"))
            print("imported", folder)


if __name__ == "__main__":
    main()
