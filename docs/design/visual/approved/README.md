# Approved art (locked)

Rule (Yaroslav, 2026-11-30): each art step starts ONLY from files in this folder.
Do not change these files. Do not make a new character from text. A new step makes candidates in
`docs/design/visual/candidates/issue-<N>/`. Claude moves a candidate here only after Yaroslav says yes.

## recruit

**APPROVED KEY FRAME (Yaroslav, 2026-12-01 02:08): `recruit/final/straight-ready-01.png`** (#92 attempt 2, v2, PixelLab Pro seed 9205, from Yaroslav's reference). The straight view of the recruit in the ready pose: rifle toward the viewer and a little down, stock at the right shoulder, both hands. It is the style, rifle and hands reference for all foot units (regular, special forces, …). Optional cleanup (at most 10 px, Astra's list in #92): 2 cheek pixels near the stock.

**APPROVED DEATH (Yaroslav, 2026-12-01 14:10): `recruit/final/death/`** — fall 5 frames + corpse, straight (#97 seed 9706) and diagonal (#97 seed 9701). Yaroslav: "Мені виглядає це просто шикарно". The recruit base set is complete for production (key frames, mirror, walk, death). Fall-forward and blast break-apart (parts + physics) come later.

**APPROVED WALK (Yaroslav, 2026-12-01 13:26): `recruit/final/walk/`** — straight 8 frames (#96 seed 9604) and diagonal 8 frames (#96 seed 9606), PixelLab `animate-pixminimax`. Yaroslav: "він ходить абсолютно нормально". Astra's technical notes (planted boot moves 1–2 px) are known faults, not blockers.

**APPROVED DIAGONAL (Yaroslav, 2026-12-01 12:19): `recruit/final/diagonal-ready-01.png`** (#95 attempt 2, v1, PixelLab Pro seed 9504; front-left). The front-right view is its mirror (`diagonal-right-ready-01-mirror.png`, preview only; the game mirrors it). Known fault, fix later: the forward hand shows no wrist.

| Files | Approved for | Known faults (fix in a next step, do not copy) |
| --- | --- | --- |
| `recruit/a-clean/straight-walk-*.png`, `diagonal-walk-*.png` | Character (face, helmet, ears, gear), density A-clean (1.0x), palette, body 50 px, canvas 80 x 80, ground point | The rifle is not in the ready pose. Do not use it as the pose reference |
| `recruit/ready-south/south-walk-*.png` (round 4) | Ready pose in the straight (south) view: stock at the right shoulder, both hands on the rifle, the rifle forward and a little down. Walk in this pose | Left arm is a thin stick. Rifle metal is too dark at 1x. 34 colours (11 not in the A-clean palette) |
| `recruit/pro-rifle/straight-rifle-wip.png` (#81 run 3, PixelLab inpaint-v3 Pro, seed 2086, A-clean palette) | Yaroslav, 2026-11-30: the RIFLE drawing is good (shape, magazine, metal). Use it as the rifle reference | NOT approved: the right arm sticks out; the rifle points at the ground (must point toward the viewer and a little down) |
| `recruit/pro-rifle/straight-rifle-wip2.png` (#82 attempt 2, v3 seed 3182) | Yaroslav, 2026-11-30 21:37: closest to the target; the arm is clearly drawn. Start file for the next step | Muzzle must turn 15–30° more toward the viewer (to the image left); arm needs a small fix like `straight-arm-ref.png` |
| `recruit/pro-rifle/straight-arm-ref.png` (#82 attempt 2, v2 seed 2182) | Arm reference only | Not a start file |
| `recruit/yaroslav-ref/straight-ref-80.png` (from `reference-large.png`, given by Yaroslav 2026-12-01; downscaled by Claude: 1 source pixel = 18.2 px, 36 × 54 sprite on the 80 × 80 canvas, ground row 74) | Yaroslav's target pose: rifle toward the viewer, the muzzle under the screen-left edge of the snout, both hands, about 15–20° down. Start file for #91 | The buttstock at the right shoulder (screen left) is not straight with the receiver |
| `palette-a-clean.png` | The shared palette (31 colours) | - |

Diagonal (Yaroslav, 2026-11-30): the ready-pose diagonal starts from `recruit/a-clean/diagonal-walk-01.png`.

Not approved (do not use as start files): round 5 (`ready2/`), round 6 (`ready3/`), all shoot frames, the round 4 south-west view
(it faces west, not front-left).

## regular, special_forces (Yaroslav 2026-12-01 13:28 and 13:34)

**CURRENT VERSION:** Terra's full sets in PR #54 (branch `codex/issue-44`: `unity/Assets/Resources/Art/Units/regular_*`, `special_forces_*`; previews in `docs/design/visual/units/<unit>/`), all views and animations. Yaroslav likes how they hold the rifle. A PixelLab polish (#98, at most 20 generations) is optional.


`regular/terra-ref/`, `special_forces/terra-ref/` — first walk frame of Terra's sprites (PR #54, branch `codex/issue-44`). Use them ONLY for what makes the unit different (helmet, gear, colour). Style, density, rifle, hands and pose come from the approved recruit (`recruit/final/`).
- regular: smooth plain olive helmet (no camo patches), multicam uniform, slimmer gear.
- special_forces: dark tactical helmet with night-vision goggles (green lenses), dark gear, heavier build.

## armoured_recruit (fat armoured pig)

**APPROVED CONCEPT (Yaroslav, 2026-12-01 22:52): Terra's "stronger zombie" variant A** (#107): `armoured_recruit/concept/straight-concept.png`, `diagonal-concept.png` (96 × 96, about 1.4× the recruit's height and 1.8× its width). Concept image from the OpenAI image generator (Terra): not yet pixel-clean (about 2 700 colours). Next: PixelLab cleans it to the grid and the attacker palette and animates the walk from it.

**APPROVED CONCEPT v2 (Yaroslav, 2026-12-02 05:00): `armoured_recruit/v2/straight.png`, `diagonal.png`** (#112, PR #113; 96 × 96, recruit style, 12 colours). Claude made them a little lighter (value ×1.15, outline kept), as Yaroslav asked. This replaces the first concept as the start file for PixelLab (clean-up, walk, death).

## commander (pig commander)

**APPROVED CONCEPT (Yaroslav, 2026-12-02 05:00): `commander/straight.png`, `diagonal.png`** (#112 "radio" variant, PR #113; 80 × 80, 23 colours): helmet, radio backpack with a tall antenna and a small flag, no weapon. Claude made it a little lighter (value ×1.15, outline kept). The flag is a plain cloth with no symbols. Start file for PixelLab (clean-up, walk, death).

## vehicles (pig style)

**APPROVED CONCEPT (Yaroslav, 2026-12-03): level B** (snout, ears, curly tail) for all attacker vehicles: `docs/design/visual/concepts/vehicles_v1/*_b_*.png` (#125, PR #126). Source for the voxel vehicle models (#142).

## recruit gore parts (2D deaths)

**APPROVED (Yaroslav, 2026-12-06 22:01): `recruit/gore/`** — variant B of Terra's concept (#151, PR #152), brought to the game grid by Claude (#159: box downscale ×0.135, helmet = the recruit's 30 px, A-clean palette + goo + bone colours). 26 parts: helmet, head-in-helmet, head-destroyed-jaw, neck-stump, upper-body-rifle, lower-body, arm ×2, leg, rifle, 8 chunks, 3 goo splats, ribs, leg-bone, 3 wound overlays. Sheets: `sheet-1x.png`, `sheet-4x.png`.
- Yaroslav: the body parts are reused for **regular** and **special forces**; only the head/helmet parts change (from their own sprites). The **fat armoured pig** and the **commander** get their own pass later.
- Known: hands and the skin under the helmet are B's grey-green; the loose rifle is B's AK, not the approved rifle (to fix).

**APPROVED (Yaroslav, 2026-12-07 16:03): `vehicles/old_tank/`** — old tank, pig level B, brought to the game grid by Claude from the approved concept (128 × 128, hull 110 px, A-clean palette + rust colours; #165, PixelLab attempt failed). Aircraft concepts (#164, PR #167) approved the same day: `concepts/aircraft_v1/`.
