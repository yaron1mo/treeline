# Visual standard for units and props (v0)

Written by Claude (CTO), 2026-11-29. Status: **draft v0**. Yaroslav approves it after the PixelLab test.
Every art task links to this file. A delivery that breaks a rule here goes back to the artist. Yaroslav does not see it.
`docs/design/art-brief.md` gives the direction (style, tone, characters). This file gives the technical rules.
Write all text in ASD-STE100 Simplified Technical English.

Values marked **[TEST]** are set after the PixelLab test (`docs/design/visual/pixellab-test/REPORT.md`).

## 1. Tools

| Job | Tool |
| --- | --- |
| New character, views, animations | PixelLab (MCP server `pixellab`), with the style reference of section 3 |
| Pixel fixes (weapon in hands, flash, alignment) | PixelLab pixel editor (`pixelart_workbench`, `edit_image`, `inpaint`) |
| Palette and grid clean-up | PixelLab `reduce_colors`, `correct_pixelart` |
| Concept art only (never final frames) | Any image generator |
| Checks | `tools/art/check_sprites.py` (Claude writes it) |

Do not make final frames with a general image generator. It does not keep the same style between views and frames.

## 2. Camera and views

- The camera elevation is **60? above the ground**. At 90? the camera looks straight down.
- Show much more of the top than the front. All units, vehicles, buildings and props use this view.
- Each unit has 2 drawn views: **straight** (faces the viewer: attackers move down the screen, toward the defenders and the player) and **diagonal** (front-left). The front-right diagonal is the mirror of front-left. The game mirrors it; do not draw it.
- Light comes from the top-left in all views.

## 3. Size, density and style reference

- Style reference: the recruit of PR #8 (`docs/design/visual/pixellab-test/reference/`). Each new unit uses it as the style reference.
- Density: **1.0× of the PR #8 density, cleaned ("A-clean")** (Yaroslav, 2026-11-29). 1.25× was too dense; 1.1× changed the character (smaller helmet).
- Infantry body height: **50 px ±1 px** (1×), width about 35 px. Other units scale from it: see the table in section 4.
- Canvas: **80 × 80 px** for infantry animations, square, transparent. The ground point (between the feet, or the centre of the hull) is at the same canvas pixel in all frames and views.
- Straight and diagonal views of one unit: body height and width within ±5%.

## 4. Unit sizes (relative to the infantry body height = 1.0)

| Class | Height | Examples |
| --- | --- | --- |
| Infantry | 1.0 | recruit, regular, special forces |
| Heavy infantry team | 1.0 (2 bodies) | mortar, anti-tank |
| Small drone | 0.5 | fpv, recon_uav |
| Light vehicle | 1.6 | buggy, pickup |
| Armour | 2.2 | IFV, tank |
| Helicopter | 2.4 | attack helicopter |

The game scale is in `units.csv` (`display_scale`). The art keeps these ratios. **[TEST]** confirms the numbers.

## 5. Palette and outline

- One shared palette: at most 32 colours for a unit set (A-clean uses 31: `design/pixellab-test` branch, `work/A-clean-palette.png`; Claude moves it to `docs/design/visual/palette.hex`). `tools/clean_a.py` makes a set tidy (palette, noise, closed outline). Each unit uses only these colours. Faction colours: attackers dirty olive and brown with pink pig skin; defenders modern multicam greens.
- Outline: 1 px, dark, on the outer edge of the silhouette, in all views and frames.
- Shading: 2–3 tones for each material. No soft gradients. No anti-aliasing to the background.
- Effects (flash, blood, smoke) use the effect colours of the palette.

## 6. Anchor points

Each animation frame has a metadata row in `<unit>/anchors.csv`: `view,anim,frame,ground_x,ground_y,muzzle_x,muzzle_y,head_x,head_y`. The game uses them:
- `muzzle`: the muzzle flash and the bullet start here. The flash is never at the head.
- `head`: the helmet and the head start here when they fly off.
- `ground`: the shadow and the position on the field.

## 7. Animations for each unit

| Animation | Frames | Rules |
| --- | --- | --- |
| idle | 2–4 | Breathing, small movement |
| walk | 6–8 | Loop. Same step length in both views |
| shoot | 3–4 | Weapon at the shoulder, both hands; recoil; flash at the muzzle |
| hit | 2 | Flash white 1 frame, knock back 1–2 px |
| fall (death, normal) | 5–6 | Falls back from the hit side; ends as the corpse frame |
| corpse | 1 | Stays on the field (cap in the game) |
| break-apart (death, blast) | parts | Parts of section 8, no drawn frames: the game throws them |

Special units add their own (crutch hop for the wounded recruit, reload for the mortar, door open for vehicles).

## 8. Parts for break-apart deaths

Each unit has separate part sprites, drawn once in each view: `helmet`, `head`, `torso`, `arm` ×2, `leg` ×2, `weapon`, plus 3–5 meat chunks and 2 blood splats. Vehicles: `turret`, `hull`, `wheel`/`track`, 4–6 pieces of metal.
The game moves the parts with the debris physics (Claude): away from the blast point, in an arc with gravity, with spin, bounce and slide. The parts need only the sprites, not animation frames.

## 8a. Phone readability (Yaroslav, Astra, Claude, 2026-11-30; issue #74)

- **One pose per unit:** the unit always holds its weapon at the ready (stock at the right shoulder, weapon forward and a little down). It walks in this pose. Shooting = the same pose + the muzzle flash from the game. No raise or lower animations.
- **Scale on screen:** infantry 1, mature tree 2, farmhouse 3 (units stay large for readability; trees and buildings get taller).
- **Units under tree canopy:** the canopy stays solid (no fading). Our defenders under canopy show as an outline. An attacker under canopy shows as an outline only while it is spotted (Sim vision). An unspotted attacker is hidden, but the leaves above it shake a little (a hint to send the recon drone or the mortar).
- **Camera:** default zoom = infantry body about 1 cm on the phone. Pinch zoom from the full field to 2x default; the point between the fingers stays fixed. Events outside the view show an edge marker; the camera moves only when the player taps it.
- **Debris:** helmet about 1/3 of the body width, light rim in flight; blast flash shorter than 0.2 s; parts on the ground get lower contrast; live units always draw over debris; the oldest parts fade first.

## 9. Files and names

```
docs/design/visual/units/<unit_id>/
  <view>-<anim>-<nn>.png      1x, transparent (view = straight | diagonal)
  parts/<view>-<part>.png
  anchors.csv
  preview/<view>-<anim>.gif   3x, nearest neighbour, 8 fps, background #6b7a4a
  compare.png                 straight | diagonal, all animations, 3x
  README.md                   tools, calls, cost, known limits
```

`<unit_id>` is the `id` in `units.csv`. Do not use other names.

## 10. Acceptance (in this order)

1. **Automatic check** (`tools/art/check_sprites.py`, also in CI): canvas size, transparency, palette colours only, outline present, size ±5% between views, ground point the same, muzzle and head anchors present, all animations of section 7 present.
2. **Claude review**: frames at 1× and 3×, the compare sheet, a battle capture at phone size.
3. **Design expert review (GPT)**: style and readability against `art-brief.md`.
4. **Yaroslav**: taste only. He gets one compare sheet and the GIFs in Telegram.

A fail at step 1–3 goes back to the artist with a numbered list. Yaroslav does not see it.

## 10a. Art step workflow (Yaroslav, 2026-11-30)

Rounds 1–5 did not converge: each round changed approved parts, and raw results went to Yaroslav. From now on:

1. **Locked base.** Approved files are in `docs/design/visual/approved/` (see its README). A step starts only from them. Nobody changes them. Claude moves a result there only after Yaroslav says yes.
2. **One step per run.** One run changes one thing (for example: fix the left arm). The next thing is a new issue.
3. **Brief to spec.** Yaroslav writes the brief in an issue, in his own words. Astra reads it first; if something is unclear, she asks Claude (CTO) in the issue, and Claude answers from Yaroslav's decisions. Then Astra writes the spec as an issue comment: goal, start files, change, keep, forbidden, output, checks (pass/fail), budget, later steps, assumptions.
4. **Make.** PixelLab draws the step (inpaint or edit from the start files, 3 variants; the operator only gives the prompt, the mask and a rough guide sketch, and cleans at most 10 pixels) from the start files and writes candidates to `docs/design/visual/candidates/issue-<N>/` on the branch `art/issue-<N>`.
5. **Astra gate.** Astra checks what she sees against the spec: `VERDICT: ACCEPT` or `REWORK` with numbered fixes. On REWORK the make step runs 1 more time with these fixes. Maximum: 2 tries.
6. **Delivery.** Only after Astra ACCEPT and the Claude review does Yaroslav get the compare sheet and the GIFs. After 2 REWORKs Claude decides the next step; Yaroslav does not get the images.

Start: Actions → **Art step** → `issue` = the issue number (workflow `.github/workflows/art-step.yml`).

## 11. Art task template

Each art issue has these parts:
1. Unit id and class (section 4).
2. Link to this file and to `art-brief.md`.
3. The character description: 3–5 lines (gear, weapon, one signature detail, the satire joke).
4. The list of animations and parts (sections 7 and 8).
5. "Done when": the acceptance of section 10 passes.

## 10b. New unit pipeline: concept first (Yaroslav, 2026-12-01 22:27)

PixelLab draws well only from a picture (a template). From text alone, or from another unit, it fails (rounds 1–6, #102). Every one of our good results started from an image: Yaroslav's ChatGPT reference (#92), then the approved key frames (diagonal #95, walk #96, death #97). So a new unit goes:

1. **Concept — Terra (ChatGPT).** Must follow `concept-style.md` (45° view, chibi proportions, native size, ≤ 24 colours, the recruit as the input image). 2–3 variants, straight + diagonal, next to the approved recruit for scale. Folder `docs/design/visual/concepts/<unit>/`. Yaroslav can also give his own ChatGPT image.
2. **Yaroslav approves** one concept.
3. **Claude** brings it to the game grid (downscale to the native pixels, canvas, ground point, A-clean palette) → `approved/<unit>/`.
4. **PixelLab works from the approved picture:** clean-up, the diagonal (if the concept has none), walk and death animations (about 1 generation per animation).
5. Review (one attempt) → Yaroslav.

PixelLab does not invent a new unit. It finishes and animates an approved picture.


## 10c. Concept to sprite: Claude first, PixelLab only for what is missing (Yaroslav, 2026-12-06)

#159 showed that a PixelLab redraw of a detailed concept loses the detail at game size. New order after Yaroslav approves a concept:
1. Claude brings the concept to the game grid directly (cut parts, downscale to the unit's scale, palette, outline) and shows it.
2. PixelLab only adds what the concept does not have: other views, animations, a missing part. It does not redraw an approved image.
