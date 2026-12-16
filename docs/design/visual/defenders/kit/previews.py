"""Make the review sheets with integer pixels and a small bitmap alphabet."""
from random import Random

from PIL import Image, ImageDraw

from generator import KIT, RAMPS, ROOT, TIERS, call_sign, layer, render, spawn

INK, LINE, PAPER, GOLD, DIM = "#1c231f", "#343d32", "#fff1cf", "#fac476", "#b4b89d"
TILES = ("#c5c3a9", "#bdbca2")
ROSTER = Random(1231).sample(range(260), 12)
PATHS = [100, 165, 212]
LABELS = ["RIFLEMAN", "MARKSMAN", "SNIPER", "MACHINE GUNNER"]

# One octal digit per row of a 3 x 5 glyph.
FONT = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-./+> ",
                ("25755 65656 34443 65556 74647 74644 34553 55755 72227 "
                 "11152 55655 44447 57755 57775 25552 65644 25573 65655 "
                 "34216 72222 55557 55552 55775 55255 55222 71247 "
                 "75557 26227 71247 71317 55711 74617 34757 71122 75757 75716 "
                 "00700 00002 11244 02720 42124 00000").split(), strict=True))


WIDE = {"M": (17, 27, 21, 17, 17), "W": (17, 17, 21, 21, 10),
        "N": (17, 25, 21, 19, 17), "X": (17, 10, 4, 10, 17)}


def text(im, x, y, value, color=PAPER, center=False):
    if center:
        x -= sum(3 if c in WIDE else 2 for c in value.upper())
    for letter in value.upper():
        width = 5 if letter in WIDE else 3
        for j, bits in enumerate(WIDE.get(letter, FONT[letter])):
            for i in range(width):
                if int(bits) & (1 << (width - 1 - i)):
                    im.putpixel((x + i, y + j), rgb(color))
        x += width + 1


def rgb(hex_color):
    return tuple(bytes.fromhex(hex_color[1:]))


def rect(im, x, y, w, h, color):
    ImageDraw.Draw(im).rectangle((x, y, x + w - 1, y + h - 1), color)


def board(w, h, title, caption):
    im = Image.new("RGB", (w, h), INK)
    text(im, 6, 6, "TREELINE", GOLD)
    text(im, 42, 6, "/ " + title)
    text(im, w - 5 - sum(6 if c in WIDE else 4 for c in caption), 6, caption, DIM)
    return im


def sprite(im, unit, tier, view, cx, top):
    art = render(unit, tier, view)
    im.paste(art, (cx - 40, top - 12), art)


def roster():
    im = board(264, 253, "RIFLEMEN", "12 CALL SIGNS  /  S")
    for i, seed in enumerate(ROSTER):
        u = spawn(seed)
        x, y = 4 + i % 4 * 64, 16 + i // 4 * 78
        rect(im, x, y, 63, 65, TILES[(i + i // 4) % 2])
        sprite(im, u, "rifleman", "s", x + 31, y - 2)
        rect(im, x, y + 65, 63, 12, LINE)
        text(im, x + 31, y + 69, call_sign(u), PAPER, True)
    return im


def paths():
    im = board(500, 253, "UPGRADE PATHS", "S + SW   /   4X")
    xs = [52, 161, 280, 389]
    for x, label, step in zip(xs, LABELS, ("01", "02", "03A", "03B")):
        rect(im, x, 16, 107, 13, LINE)
        text(im, x + 4, 20, step, GOLD)
        text(im, x + 60, 20, label, PAPER, True)
    text(im, 6, 20, "CALL SIGN", DIM)
    for i, seed in enumerate(PATHS):
        u = spawn(seed)
        y = 30 + i * 73
        rect(im, 4, y, 46, 71, LINE)
        text(im, 9, y + 10, call_sign(u), GOLD)
        for j, key in enumerate(("headgear", "neck", "camo")):
            text(im, 9, y + 27 + j * 10, u[key], PAPER if j == 0 else DIM)
        text(im, 271, y + 33, ">", GOLD)
        for j, (x, tier) in enumerate(zip(xs, TIERS)):
            rect(im, x, y, 107, 71, TILES[i % 2])
            sprite(im, u, tier, "s", x + 31, y + 2)
            sprite(im, u, tier, "sw", x + 81, y + 2)
    return im


def views():
    im = board(348, 28 + 283 * len(PATHS), "INFANTRY", "5 VIEWS   /   4X")
    for j, view in enumerate(KIT["views"]):
        text(im, 82 + 59 * j, 19, view, GOLD, True)
    for i, seed in enumerate(PATHS):
        u = spawn(seed)
        for j, tier in enumerate(TIERS):
            y = 29 + i * 283 + j * 69
            rect(im, 4, y, 47, 68, LINE)
            text(im, 8, y + 20, call_sign(u), GOLD)
            for k, word in enumerate(LABELS[j].split()):
                text(im, 8, y + 34 + k * 8, word)
            for k, view in enumerate(KIT["views"]):
                x = 52 + k * 59
                rect(im, x, y, 58, 68, TILES[(k + j) % 2])
                sprite(im, u, tier, view, x + 29, y + 1)
    return im


def items():
    im = board(300, 372, "KIT", "S   /   4X")
    rows = [
        [("face/" + f, f) for f in KIT["faces"]],
        [("eyes/" + f, f + " EYES") for f in KIT["faces"]],
        [("face/mask", "SKULL PRINT"), ("face/skull", "SKULL"),
         ("extra/mount", "NVG MOUNT"), ("extra/optics", "OPTICS")],
        [("headgear/open", "OPEN"), ("headgear/cover", "CAMO COVER"),
         ("headgear/headset", "HEADSET"), ("extra/audio", "EAR CUPS")],
        [("neck/none", "NONE"), ("neck/shemagh", "SHEMAGH"),
         ("neck/bandana", "BANDANA"), ("extra/net", "NET")],
        [("mark/tape", "HELMET TAPE"), ("mark/patch", "ARM PATCH"),
         ("mark/pack", "PACK STRAPS"), ("mark/wrap", "TOURNIQUET")],
    ]
    for j, row in enumerate(rows):
        for i, (name, label) in enumerate(row):
            x, y = 4 + i * 73, 16 + j * 49
            rect(im, x, y, 72, 36, TILES[(i + j) % 2])
            a = layer("items/" + name, "s")
            if a.getbbox():
                chip = a.crop(a.getbbox())
                im.paste(chip, (x + 36 - chip.width // 2, y + 18 - chip.height // 2), chip)
            rect(im, x, y + 36, 72, 12, LINE)
            text(im, x + 36, y + 40, label, PAPER, True)
    text(im, 6, 316, "CAMO", GOLD)
    for i, key in enumerate(RAMPS["olive"]):
        text(im, 76 + i * 80, 316, key, DIM)
    for j, (name, groups) in enumerate(RAMPS.items()):
        y = 328 + 14 * j
        text(im, 6, y + 3, name)
        for i, colors in enumerate(groups.values()):
            for k, color in enumerate(colors):
                rect(im, 76 + i * 80 + k * 14, y, 14, 11, "#" + color)
    return im


def compare_hold():
    unit = spawn(100)
    im = board(344, 257, "HOLD", call_sign(unit) + "   /   4X")
    columns = (("rifleman", "OLD"), ("rifleman", "NEW"), ("marksman", "OLD"),
               ("marksman", "NEW"), ("sniper", "REFERENCE"))
    with Image.open(ROOT / "source/before.png") as old:
        for i, (tier, label) in enumerate(columns):
            x = 25 + i * 63
            rect(im, x, 16, 62, 22, LINE)
            text(im, x + 31, 20, tier, PAPER, True)
            text(im, x + 31, 29, label, GOLD if label == "NEW" else DIM, True)
            for j, view in enumerate(("s", "sw", "w")):
                y = 39 + j * 72
                if i == 0:
                    rect(im, 4, y, 20, 71, LINE)
                    text(im, 14, y + 33, view, GOLD, True)
                rect(im, x, y, 62, 71, TILES[j % 2])
                if label == "OLD":
                    left, top = 80 * j, 80 * (i // 2)
                    art = old.crop((left, top, left + 80, top + 80))
                    im.paste(art, (x - 6, y - 10), art)
                else:
                    sprite(im, unit, tier, view, x + 34, y + 2)
    return im


def sheets():
    for name, run, scale in (("random-12", roster, 4), ("random-12-phone", roster, 2),
                             ("paths", paths, 4), ("views", views, 4), ("items", items, 4),
                             ("compare-hold", compare_hold, 4)):
        im = run()
        yield name, im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)


if __name__ == "__main__":
    for name, image in sheets():
        image.save(ROOT / (name + ".png"), optimize=True)
