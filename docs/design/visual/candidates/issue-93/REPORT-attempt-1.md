# Report: issue #93, attempt 1 (pixel artist operator)

## Summary

PixelLab made 3 variants with Pro inpaint (`POST /v2/inpaint-v3`), seeds 9301, 9302 and 9303.
PixelLab did not draw new shapes. It copied the 2 flat colour blocks of the guide and added only small colour noise (1–6 values per channel).
After `reduce-colors` with the A-clean palette, all 3 variants are the same as the guide, pixel for pixel. They have only 2 colours in the mask: olive `#52523F` and brown `#6B5343`.
I selected v1 (seed 9301) as `straight-ready-01.png`, but the 3 results are equal. The candidate **fails** 2 checks: the 2 pouches do not show as 2 shapes, and the plate has no edge, seam or shading. At 1× the change is very small.
I did not use the retry seeds (9304–9306). With the same guide and mask, PixelLab will very probably return the same flat blocks. Astra must change the plan (see "Proposal for Astra").

## Budget

| Item | Generations |
|---|---:|
| Balance before (`GET /v2/balance`) | 1682.1 |
| 3 × `inpaint-v3` (10 each, job `usage.generations` = 10.0) | 30 |
| 1 × `reduce-colors` (3 layers) | 0.1 |
| Balance after | 1652.0 |
| **Used in attempt 1** | **30.1 of 70** |

## Inputs

- Start file and base of the guide: `docs/design/visual/approved/recruit/final/straight-ready-01.png` (80 × 80).
- `mask.png` (80 × 80): white = generate, black = keep. 32 white pixels, all opaque in the start file:
  - rows 52–53: x 37–41; rows 54–55: x 37–40 (the dark vest under the snout, right of the rifle outline);
  - rows 56–58: x 38–39 (the vest between the rifle outline at x 37 and the right forearm at x 40–43);
  - rows 59–60: x 41–44 (the lower vest, under the right forearm and right of the right hand).
  - Black (kept): the rifle and its outline (x ≤ 36, and x 37 on rows 56–58), both hands, both sleeves and the forearm, the dark row 51 under the snout, the legs, all transparent pixels and the outer outline.
- `guide.png` (80 × 80): a copy of the start file. Flat olive `#52523F` on the 24 plate pixels (rows 52–58). Flat brown `#6B5343` on the 8 pouch pixels (rows 59–60, x 41–42 and x 43–44). No outline, no seam, no shading. Both colours are in A-clean.
- `look_reference` (`reference-large.png`): I used it only to check the look by eye. `inpaint-v3` has no field for it.
- `style_reference` (the start file): `inpaint-v3` has no style field. The start file is in `inpainting_image` (the guide), outside the mask.

## PixelLab calls

All calls used REST v2. I sent the field values of the spec unchanged. I changed only the seed and the PNG bytes.

### Calls 1–3: `POST /v2/inpaint-v3`

- `description` (exact text):
  `pixel art, top-down game sprite, 1 px dark outline, 2–3 tone shading, zombie pig soldier, front view facing the viewer, slight top-down tilt, fitted dirty olive plate carrier behind the rifle, flat chest plate lit from the upper left, two short brown magazine pouches close against the lower plate, clear armour shape at small size`
- `inpainting_image`: `guide.png`, size 80 × 80
- `mask_image`: `mask.png`, size 80 × 80
- `crop_to_mask`: true; `no_background`: true
- No other fields (no `context_image`, no `bounding_box`).

| Variant | Seed | Job ID | Cost | Raw file | Final file |
|---|---|---|---:|---|---|
| v1 | 9301 | 3bba30ee-d31d-4eae-8611-e23326bb361c | 10 | `variant-1-attempt-1-raw.png` | `straight-ready-9301.png` (= `straight-ready-01.png`) |
| v2 | 9302 | 76babda8-b7d9-468d-a521-41be055e463a | 10 | `variant-2-attempt-1-raw.png` | `straight-ready-9302.png` |
| v3 | 9303 | a09b3629-b769-4342-94df-11180238ce41 | 10 | `variant-3-attempt-1-raw.png` | `straight-ready-9303.png` |

Raw results, measured:
- Pixels outside the mask that differ from the start file: 0 in all 3 raw results.
- Pixels inside the mask that differ from the guide: 32 of 32 in all 3, but only by small noise. Example, v1 row 52: `51523f 4d4f3e 4e4f3c 50523d 52523d` (guide: `52523f` × 5). Pouch pixels: `685041 655042 695142 675340` (guide: `6b5343`).
- No dark seam, no outline, no light edge, no gap between the 2 pouches in any variant.

### Call 4: `POST /v2/reduce-colors`

- `images`: 3 layers in seed order (9301, 9302, 9303). Each layer is 80 × 80, transparent, with only the 32 mask pixels of the raw result.
- `palette_image`: `docs/design/visual/approved/palette-a-clean.png`
- `dithering`: `none`
- Cost: 0.1. Result: `n_colors` = 2 (`#52523F`, `#6B5343`).

I put each result into a copy of the start file, only inside the mask. All other pixels are the approved pixels.

### Cleanup by hand

0 pixels.

## What PixelLab did well

- It kept every pixel outside the mask (0 changed pixels in the raw results).
- It kept the colours in the olive and brown family of the guide. It added no stray colour, no background and no transparent hole.

## What PixelLab could not do (its limits)

- With a very small mask (32 pixels, max 5 px wide) filled with flat guide colours, Pro inpaint copies the guide. It does not add the outline, seams, shading or the pouch split that the prompt asks for.
- The noise that it adds is smaller than the distance between A-clean colours. Thus `reduce-colors` removes it all, and the final result is the guide itself. In this attempt PixelLab did not supply new art pixels.
- It cannot use the look reference or the style reference: `inpaint-v3` has no field for them.

## Spec checks (selected v1, seed 9301)

| # | Check | Result | Note |
|---|---|---|---|
| 1 | Same soldier, same position at 1×; only the vest looks different | Pass | 0 pixels changed outside the mask. |
| 2 | Same helmet, ears, snout, cheek at 4× | Pass | Outside the mask. |
| 3 | Stock, muzzle, hands, elbows in the same positions | Pass | Outside the mask. |
| 4 | Helmet tops and boot soles align; same body width and ground point | Pass | Visible pixels: rows 20–73, as in the start file. |
| 5 | Visible front plate and 2 pouch shapes; rifle in front of them | **Fail** | The plate shows as an olive triangle at 4×. The 2 pouches show as 1 brown bar of 4 × 2 px, and it blends with the brown forearm above it. |
| 6 | Dark outer edge closed; no vest colour in the background | Pass | Outline and alpha are not changed. |
| 7 | Both printed counts are 0 | Pass | Changed outside the mask: 0. New vest pixels outside A-clean: 0. |

## Appearance checks (1× first, then 4×)

| # | Question | Answer | Note |
|---|---|---|---|
| 1 | Can you identify the regular by the armour at 1× with the labels covered? | **No** | At 1× the dark vest becomes a slightly lighter olive patch. It is very hard to see. |
| 2 | Does the plate follow the chest? Do the pouches sit against it without a side bulge? | **No** | The plate is a flat block with no edge. The pouches are under the forearm, not against the plate. |
| 3 | Does the soldier hold the rifle naturally, arms unchanged? | Yes | Arms are outside the mask. |
| 4 | Can you recognise the rifle and its ready pose at 1×? Can you follow its edge past the pouches at 4×? | Yes | The rifle and its outline are outside the mask. |

Result: **attempt 1 fails** (check 5, appearance 1 and 2).

## Proposal for Astra

The cause is the plan, not the seed: the flat guide inside a small mask controls the result. Possible changes for attempt 2:
1. Make the guide weaker: put a mid tone with a dark 1 px outline and 1 dark seam line between the 2 pouches into the guide, or leave the original vest pixels in the guide and let the prompt make the change.
2. Make the mask larger: include the dark row 51 under the snout and the lower torso (rows 59–61) so that the plate has a top edge and the pouches have room. Keep the forearm and the hands black.
3. Or put the pouches on the plate (rows 54–58), not under the forearm.

## Files

- `straight-ready-01.png`: the selected frame (v1, seed 9301).
- `straight-ready-9301.png`, `-9302.png`, `-9303.png`: the 3 finals after the palette call.
- `variant-<v>-attempt-1-raw.png`: the 3 raw PixelLab results.
- `guide.png`, `mask.png`: the inputs.
- `compare.png`: Recruit | Regular at 1× and 4×, with the 2 counts.
- `compare-attempt-1.png`: start | guide | v1 | v2 | v3 at 4× (raw), at 1× (raw and after the palette call), and a 12× torso crop.
