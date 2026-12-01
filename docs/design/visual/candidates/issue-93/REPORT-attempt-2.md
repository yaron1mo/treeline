# Report: issue #93, attempt 2 (pixel artist operator)

## Summary

I did the 5 fixes of the Astra review (attempt 1). I made a new mask and a new guide. Then PixelLab made 3 variants with Pro inpaint (`POST /v2/inpaint-v3`), retry seeds 9304, 9305 and 9306.

- v1 (9304) and v3 (9306): PixelLab copied the guide again. It added only small colour noise. After `reduce-colors`, both are the same as the guide, pixel for pixel.
- v2 (9305): PixelLab drew new shapes. It made a dark top edge, a lit olive band and a dark lower band. But it removed the 2 pouches (no brown pouch faces).

I selected **v1 (seed 9304)** as `straight-ready-01.png`. It passes check 5 and appearance checks 2–4. v2 fails check 5 (no pouches).

**Result: attempt 2 fails appearance check 1.** At 1×, the plate shows only as a small, lighter grey-olive patch under the snout. With the labels covered, I cannot identify it as armour with confidence.

**Important:** the pixels of the selected frame inside the mask are the pixels of my guide (24 pixels, made by script from 5 A-clean colours). PixelLab did not change them after `reduce-colors`. Thus the selected frame does not obey hard rule 1 ("PixelLab is the artist"). The only variant with new PixelLab art is v2, and v2 fails the pouch check. Astra or Yaroslav must decide if this is acceptable.

## Fixes from the review (attempt 1)

| # | Fix | What I did |
|---|---|---|
| 1 | Restore the recruit pixels in the 4 × 2 px brown bar | I removed rows 59–60, x 41–44 from the mask. These 8 pixels are now the approved recruit pixels. |
| 2 | Shape the plate between the rifle and the sleeve, with a short straight lower edge | The plate fills rows 52–58. Row 58 (x 38–39) is a straight lower edge. |
| 3 | A-clean olive highlight at the upper left; darker olive along the lower edge | Highlight `#827666` on (37,52), (38,52), (37,53). Dark olive `#444132` on the lower edge (row 58) and on the right edge (x 41, rows 52–53). |
| 4 | 2 short brown pouch faces across the wider lower plate, 1 dark pixel between them | Rows 54–55 (the plate is 4 px wide there): pouch A x 37–38, dark `#262017` at x 39, pouch B x 40. Brown `#6B5343`. Both stay behind the rifle (x ≤ 36) and the hands. |
| 5 | Check the guide at 1× with the labels covered; at 4×, each pouch has an edge against the plate | I checked the guide before the calls. At 4× each pouch has a visible top edge against the olive plate and the dark split between them. At 1× the change was still small. I continued because the mask cannot be larger without a new spec. |

Note on fix 4: the widest part of the plate below the snout is 4 px (rows 54–55). 2 pouches + 1 dark pixel do not fit as 2 equal pouches. Thus pouch B is only 1 px wide.

## Budget

| Item | Generations |
|---|---:|
| Balance before (`GET /v2/balance`) | 1652.0 |
| 3 × `inpaint-v3` (job `usage.generations` = 10.0 each) | 30 |
| 1 × `reduce-colors` (3 layers) | 0.1 |
| Balance after | 1621.9 |
| **Used in attempt 2** | **30.1** |
| Used in attempts 1 + 2 | 60.2 of 70 |

## Inputs

- Start file: `docs/design/visual/approved/recruit/final/straight-ready-01.png` (80 × 80).
- `mask-attempt-2.png` (80 × 80): white = generate, black = keep. 24 white pixels, all opaque in the start file:
  - rows 52–53: x 37–41;
  - rows 54–55: x 37–40;
  - rows 56–58: x 38–39.
  - Black (kept): the rifle and its outline, both hands, both sleeves and forearms, row 51 under the snout, rows 59–60 (restored brown bar), legs, outline, all transparent pixels.
- `guide-attempt-2.png` (80 × 80): a copy of the start file with these colours in the mask (all in A-clean):

  | Row | x 37 | x 38 | x 39 | x 40 | x 41 |
  |---|---|---|---|---|---|
  | 52 | `827666` | `827666` | `52523f` | `52523f` | `444132` |
  | 53 | `827666` | `52523f` | `52523f` | `52523f` | `444132` |
  | 54 | `6b5343` | `6b5343` | `262017` | `6b5343` | – |
  | 55 | `6b5343` | `6b5343` | `262017` | `6b5343` | – |
  | 56 | – | `52523f` | `52523f` | – | – |
  | 57 | – | `52523f` | `52523f` | – | – |
  | 58 | – | `444132` | `444132` | – | – |

- `look_reference` (`reference-large.png`): used only to check the look by eye. `inpaint-v3` has no field for it.
- `style_reference` (the start file): `inpaint-v3` has no style field. The start file is in `inpainting_image` (the guide), outside the mask.

## PixelLab calls

All calls used REST v2. I sent the field values of the spec unchanged. I changed only the seed and the PNG bytes.

### Calls 1–3: `POST /v2/inpaint-v3`

- `description` (exact text):
  `pixel art, top-down game sprite, 1 px dark outline, 2–3 tone shading, zombie pig soldier, front view facing the viewer, slight top-down tilt, fitted dirty olive plate carrier behind the rifle, flat chest plate lit from the upper left, two short brown magazine pouches close against the lower plate, clear armour shape at small size`
- `inpainting_image`: `guide-attempt-2.png`, size 80 × 80
- `mask_image`: `mask-attempt-2.png`, size 80 × 80
- `crop_to_mask`: true; `no_background`: true
- No other fields.

| Variant | Seed | Job ID | Cost | Raw file | Final file |
|---|---|---|---:|---|---|
| v1 | 9304 | 978ec772-a0ab-4be3-8f5c-c75386e88408 | 10 | `variant-1-attempt-2-raw.png` | `straight-ready-9304.png` (= `straight-ready-01.png`) |
| v2 | 9305 | 485d7254-b1ab-4e9f-b83f-b84c459661dd | 10 | `variant-2-attempt-2-raw.png` | `straight-ready-9305.png` |
| v3 | 9306 | 0d5a1643-d241-4d1f-a5cd-1bc495ba2f5f | 10 | `variant-3-attempt-2-raw.png` | `straight-ready-9306.png` |

Raw results, measured:
- Pixels outside the mask that differ from the guide: 0 in all 3.
- v1 and v3: the guide with noise of 1–9 values per channel. Example v1 row 52: `7c7061 7e7262 535041 4a4d3c 413e30` (guide: `827666 827666 52523f 52523f 444132`).
- v2: new shapes. Row 52 dark (`2f281c`…`332c1f`), row 53 lit olive (`736e4a`, `77724c`), row 54 olive, row 55 dark brown, rows 56–58 dark with 1 light pixel. No brown pouch faces.

### Call 4: `POST /v2/reduce-colors`

- `images`: 3 layers in seed order (9304, 9305, 9306). Each layer is 80 × 80, transparent, with only the 24 mask pixels of the raw result.
- `palette_image`: `docs/design/visual/approved/palette-a-clean.png`
- `dithering`: `none`
- Cost: 0.1. Result: `n_colors` = 9.

After the palette call:
- v1 and v3: 0 pixels differ from the guide.
- v2, rows 52–58 (x 37–41):
  `262017 383125 383125 383125 383125` / `52523f 78654a 78654a 78654a 52523f` / `52523f ×4` / `444132 444132 444132 000000` / `444132 262017` / `262017 8a6d4c` / `444132 444132`.

I put each result into a copy of the start file, only inside the mask. All other pixels are the approved pixels.

### Cleanup by hand

0 pixels.

## What PixelLab did well

- It kept every pixel outside the mask (0 changed pixels in all 3 raw results).
- With seed 9305 it drew its own plate shape: a dark top edge, a lit band and a dark lower band. This is the shading that the prompt asks for.
- It added no stray colour, no background and no transparent hole.

## What PixelLab could not do (its limits)

- In a very small mask (24 pixels, max 5 px wide), Pro inpaint copies the guide in 2 of 3 seeds. Its noise is smaller than the distance between A-clean colours, thus `reduce-colors` gives back the guide. Then the art comes from the guide, not from PixelLab.
- When it does draw (seed 9305), it does not keep the pouches of the guide. It cannot add 2 pouch shapes and a plate in a 4 px wide area.
- It cannot use the look reference or the style reference: `inpaint-v3` has no field for them.
- No PixelLab result makes the armour clear at 1×. The cause is the size of the visible vest (24 pixels between the rifle, the snout and the forearm), not the seed.

## Spec checks (selected v1, seed 9304)

| # | Check | Result | Note |
|---|---|---|---|
| 1 | Same soldier, same position at 1×; only the vest looks different | Pass | 0 pixels changed outside the mask. |
| 2 | Same helmet, ears, snout, cheek at 4× | Pass | Outside the mask. |
| 3 | Stock, muzzle, hands, elbows in the same positions | Pass | Outside the mask. |
| 4 | Helmet tops and boot soles align; same body width and ground point | Pass | Visible pixels: rows 20–73, as in the start file. |
| 5 | Visible front plate and 2 pouch shapes; rifle in front of them | Pass | At 4×: plate with a highlight and a lower edge; 2 pouches with a dark split. Pouch B is 1 px wide. |
| 6 | Dark outer edge closed; no vest colour in the background | Pass | Outline and alpha are not changed. |
| 7 | Both printed counts are 0 | Pass | Changed outside the mask: 0. New vest pixels outside A-clean: 0. |
| Keep 6 | Colours, light and outer edge | Pass | Top-left highlight and darker lower edge are present. |
| Hard rule 1 | PixelLab supplies the new art pixels | **Fail** | v1 = guide after `reduce-colors`. |

## Appearance checks (1× first, then 4×)

| # | Question | v1 (9304) | v2 (9305) | v3 (9306) | Note |
|---|---|---|---|---|---|
| 1 | Can you identify the regular by the armour at 1× with the labels covered? | **No** | **No** | **No** | v1/v3: a small lighter patch under the snout. v2: a thin lit band. Neither reads as armour at 1×. |
| 2 | Does the plate follow the chest? Do the pouches sit against it without a side bulge? | Yes | **No** | Yes | v2 has no pouches. v1/v3: pouches inside the plate, no bulge; the brown is close to the forearm brown at the sides. |
| 3 | Does the soldier hold the rifle naturally, arms unchanged? | Yes | Yes | Yes | Arms are outside the mask. |
| 4 | Can you recognise the rifle and its ready pose at 1×? Can you follow its edge past the pouches at 4×? | Yes | Yes | Yes | The rifle and its outline are outside the mask. |

Result: **attempt 2 fails** (appearance check 1 for all 3 variants; hard rule 1 for the selected v1).

## Proposal for Astra

1. The visible vest is too small for a clear change at 1×. Make the mask larger: add row 51 under the snout, and the lower torso below the forearm (rows 59–61, the restored brown bar area). Keep the arms, hands and rifle black.
2. Or accept a larger silhouette change: let the plate show a little at the sides of the torso (a 1 px olive edge outside the forearms), with a new spec.
3. Give PixelLab a weaker guide (only the plate outline, or the original vest) so it draws its own shading, as it did with seed 9305.

## Files

- `straight-ready-01.png`: the selected frame (attempt 2, v1, seed 9304).
- `straight-ready-9304.png`, `-9305.png`, `-9306.png`: the 3 finals after the palette call.
- `variant-<v>-attempt-2-raw.png`: the 3 raw PixelLab results.
- `guide-attempt-2.png`, `mask-attempt-2.png`: the inputs of attempt 2.
- `compare.png`: Recruit | Regular at 1× and 4×, with the 2 counts.
- `compare-attempt-2.png`: start | guide | v1 | v2 | v3 at 4× (raw), at 1× (raw and after the palette call), and a 12× torso crop.
- Attempt 1 files (`guide.png`, `mask.png`, `straight-ready-930[1-3].png`, `variant-*-attempt-1-raw.png`, `compare-attempt-1.png`, `REPORT-attempt-1.md`) are not changed.
