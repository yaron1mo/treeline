# Stage 1, method M1 (2D layers, pixel AI) — Claude Opus 5.5

**Agent:** Claude Opus 5.5, model ID `claude-opus-5-5` (Claude Code), branch `claude/style-test-s1-opus`, 2026-12-14.
**Generators (all PixelLab, Pixel Heart AB):** `edit_image_pro_flash`, `inpaint_image_pro_flash`, `create_image_pro_flash` (PixelLab "Pro Flash" model), `edit_image` (PixelLab Pro edit), `animate_image_pixminimax` (PixMiniMax, "Powered by MiniMax H3" per PixelLab's tool reference). PixelLab does not give a more exact model version through its API.
**Scripts:** Python 3.11, Pillow 9.5, NumPy, SciPy (`scripts/`).
**Cost:** 97 PixelLab generations (limit 100), $0 (no Meshy or fal). Every call: `calls.md`. Full prompts and the script order: `prompts.md`.
**Why only M1:** the stage-0 result ranks M1 first, and the time is 4 hours. I spent the full budget on one method to get the best result. M2–M5 were not tried in this run.

## What to look at first

1. `compare.png` — anchor | A | B, both views, at 1×, 4× and phone size; the death strip under it.
2. `death/diagonal-headshot-4x.gif` and `death/diagonal-headshot-phone.gif`.

## 1. Look

| File | What |
| --- | --- |
| `look/straight-ready.png`, `look/diagonal-ready.png` | **(A) required:** the approved recruit with more detail: helmet band and dents, jacket seams and pouches, rifle metal highlights, a sharper face |
| `lookB/straight-ready.png`, `lookB/diagonal-ready.png` | **(B) optional:** same character, "just pulled out of a trough": blank white eyes, angry brow, grey-green dirty skin, mud on the clothes |

Both start from the approved anchor files (`approved/recruit/final/straight-ready-01.png`, `diagonal-ready-01.png`). No text-only drawing.

**Palette (rule 5):** 40 colours, made once from both A views together (`look/palette.png`), so the two views use the same colours. It keeps the anchor's olive camo, warm worn browns and dusty pink skin: this is the steppe tone of the anchor, and the main criterion is coherence with it. The death adds 12 goo and bone colours from the approved gore set (`look/palette-death.png`; grey-green goo, bone white, no red). Look B is not snapped, so its white eyes stay white (56 colours in the diagonal).

## 2. Views and fixed rules

| Rule | Status |
| --- | --- |
| Canvas 80×80, feet at row 74, transparent | Yes, both views and B. Body height: straight 55 px, diagonal 53 px (the anchor: 54 and 52). The approved straight anchor stands on row 73; all straight files were moved down 1 px (`scripts/shift_straight.py`) |
| Camera ≈ 40°, as the anchor | Same as the anchor: every view is an edit of the anchor, so the camera does not change |
| Straight = faces the viewer; diagonal = turned 45° to the viewer's left | Yes (same as the anchor) |
| Ready pose (rifle at the shoulder, forward and a little down, both hands) | Yes. In the straight view the rifle now has a light metal edge; it is the anchor's rifle, on the same diagonal line |
| 1 px dark outline, light from the top-left | Yes |

## 3. Structure (layers)

Files in `look/`: body without helmet, body without helmet and rifle, helmet, rifle (both views), and a loose helmet with 2 sides (upright and inside). **Layer test: body + rifle + helmet = the full sprite, 0 different pixels in both views.** How this makes new views, units and animations, and the cost for 30 units: `STRUCTURE.md`.

## 4. Death: sniper bullet to the head, diagonal view

`death/frames/diagonal-headshot-00…21.png` (22 frames, 15 fps, ≈1.5 s), `death/diagonal-corpse.png`, `death/diagonal-headshot-4x.gif`, `-phone.gif`, `-1x.gif`, `death/diagonal-headshot-strip-4x.png`.

| Frames | What happens |
| --- | --- |
| 0 | Ready pose (held 0.4 s in the GIF) |
| 1–2 | Hit with a hit-stop: the top of the head bursts (bone, grey-green goo), the helmet pops off, a spray of goo and bone chunks goes back and up (away from the shooter) |
| 3–11 | The heavy body snaps back and falls on its back; the rifle drops from the hands, falls with weight and lies in front of the legs; the helmet tumbles up and to the left on a real arc, shows its inside |
| 10–15 | The helmet lands, bounces twice, turns over and lies upside down (lining and straps up), rocking |
| 12–21 | Corpse; the chunks and drops lie where they fell; a goo pool grows from the head; the last frame is the corpse (held 1.2 s in the GIF) |

How: the body motion is from PixelLab's motion model (from the broken-head body layer); one batched PixelLab edit keeps the broken head on all fall frames; `scripts/death.py` moves the loose layers (helmet, rifle, chunks) with gravity, bounce, friction and tumble, and draws them in depth order. The script draws no body part. Random seed 1234: the same output each run.

## 5. Problems and honest notes

1. **Loose rifle:** the PixelLab content filter refused all 3 calls to clean the loose rifle (no charge). The loose rifle is the cut rifle layer; the script fills ~20 hand pixels with the nearest rifle colour. At 1× and phone size this does not show; at 4× the rifle is a little rough.
2. The body in the fall frames is a little less detailed than the standing look (the motion model redraws it). After the palette snap the colours match.
3. Masks for the layers are hand-read from a grid zoom (5 minutes per view).
4. Phone size: the unit body (≈50 px) is shown at 0.65 cm. On a PC screen of about 96 dpi that is ≈25 px, so the phone previews are at 0.5× (Lanczos). On a real phone, use the 1× GIF at the game's scale.
5. The PixelLab account is shared with other agents; see the note in `calls.md`.

## Folders

`src/` inputs and masks · `gen/` all raw PixelLab outputs (used and not used) · `look/`, `lookB/` results and layers · `death/` the death · `scripts/` all scripts.
