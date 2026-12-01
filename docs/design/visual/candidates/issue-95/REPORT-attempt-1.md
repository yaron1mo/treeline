# Issue #95: recruit, front-left ready pose, report for attempt 1

Operator: pixel artist operator (Claude). Date: 2026-12-01. Try 1 of 2 (spec "Art step spec (Astra)").

## Result

Selected variant: **seed 9501**, file `diagonal-ready-01-9501.png`.
Compare sheet for Yaroslav: `compare.png` (straight reference | diagonal start | result, 4x and 1x).
Operator sheet: `compare-attempt-1.png` (start | guide | v1 | v2 | v3, 4x and 1x).

| File | Content |
|---|---|
| `guide-attempt-1.png` | Guide: the approved diagonal start, old stick removed, flat colour blocks for rifle, near sleeve, 2 hands |
| `mask-attempt-1.png` | Mask: white = PixelLab draws, black = keep (380 px) |
| `variant-1-attempt-1-raw.png` | Raw PixelLab output, seed 9501 |
| `variant-2-attempt-1-raw.png` | Raw PixelLab output, seed 9502 |
| `variant-3-attempt-1-raw.png` | Raw PixelLab output, seed 9503 |
| `diagonal-ready-01-9501.png` | Seed 9501 after `reduce-colors`, plus 2 px cleanup (selected) |
| `diagonal-ready-01-9502.png` | Seed 9502 after `reduce-colors` |
| `diagonal-ready-01-9503.png` | Seed 9503 after `reduce-colors` |

## Preparation (operator, no final pixels)

1. Start file: `approved/recruit/a-clean/diagonal-walk-01.png` (80 x 80).
2. Guide: I removed the old brown stick (cleared to transparent). Then I put flat blocks on it:
   - rifle: gunmetal bar `(98,95,95)` with a 1 px dark outline from `(37,45)` to `(23,57)`, a 1 px light line `(136,125,117)`, and a small magazine block. Colours come from `straight-ready-01.png`.
   - near sleeve: olive block from the image-right shoulder `(46,47)` to the elbow `(42,53)`, then to `(32,55)`.
   - hands: pink block `(35..37, 47..49)` on the grip, pink block `(28..30, 54..55)` under the handguard.
3. Mask: old stick pixels + new rifle + sleeve + hands + a box over the chest `(28..38, 44..57)`, then 2 px margin. Trim: rows 0..43 (head, snout, jaw, ear), rows 59..79 (legs, boots) and columns 50..79 (right vest edge) are black.

## PixelLab calls

Balance before: **1621.9** generations. Balance after: **1591.8** generations. Total cost: **30.1** generations (budget for this try: 30.1 of 70).

| # | Tool | Seed | Input | Cost |
|---|---|---|---|---|
| 1 | REST `POST /v2/inpaint-v3` | 9501 | `inpainting_image` = guide, `mask_image` = mask, `no_background` true, `crop_to_mask` true | 10 |
| 2 | REST `POST /v2/inpaint-v3` | 9502 | same | 10 |
| 3 | REST `POST /v2/inpaint-v3` | 9503 | same | 10 |
| 4 | REST `POST /v2/reduce-colors` | - | the 3 raw images together, `palette_image` = `approved/palette-a-clean.png`, `dithering` "none" | 0.1 |

Exact prompt (`description`) of calls 1 to 3, sent unchanged from the spec:

```text
Pixel art, 1 px dark outline, top-left light, helmeted zombie pig recruit facing down-left, slight top-down view, compact gunmetal rifle with visible magazine and grey highlight, stock beside jaw at screen-left shoulder, barrel slopes 40 degrees down-left, right hand on grip, short bent left sleeve crosses chest, pink left hand under handguard, clear silhouette at native size.
```

No other fields were sent (no style image, no strength, no negative description: the spec says these are not in the Pro schema; I checked the OpenAPI schema and this is correct). Prompt enhancer: not used. The calls ran as background jobs; I read the result from `GET /v2/background-jobs/{id}`. `reduce-colors` returned 28 colours.

## Cleanup by operator (2 px, limit 10)

On seed 9501 only: 2 px at `(48,53)` and `(49,53)` were pink `(203,135,124)`. This is the old near hand of the walk frame, at the right vest edge. It reads as an extra hand. I changed them to the vest colours below them: `(138,109,76)` and `(107,83,67)`. No other pixel edits.

## Variants (Appearance checks at 1x first)

| Seed | 1x look | Decision |
|---|---|---|
| 9501 | Same pig. Grey rifle with magazine at the image-left shoulder, aims down-left. Both hands pink on the rifle. Vest camo stays. | **Selected** |
| 9502 | Rifle is clear, but PixelLab cut the torso: a transparent hole in the vest, the far leg is gone, the boot floats. | Reject |
| 9503 | Body stays, but the vest becomes a flat brown block; the rifle is less clear (barrel and magazine merge with the vest). | Reject (second best) |

## Measures on seed 9501 (source pixels)

- Stock end: about `(34,45)`, directly below the jaw. Muzzle: about `(21,58)`.
- Angle: dx 13, dy 13 = **45°** below the horizontal.
- Length stock end to muzzle: **18.4 px**.
- Snout tip: about `(31,40)`. The muzzle is below and to the left of it.
- Bounding box: x 21..55, rows 15..66 (start: x 22..55, rows 15..66). Helmet top row 15, lowest boot row 66: same as the start.
- Pixels changed outside the mask: 2. `(49,53)` is my cleanup. `(36,43)` (jaw outline, `(123,63,54)` to black) is a `reduce-colors` change: this colour is not in the palette file.
- Visible colours: 27 (limit 31).

## Spec checks, seed 9501

Appearance checks:

| # | 1x | 4x | Note |
|---|---|---|---|
| 1 | PASS | PASS | Head is outside the mask; helmet, ear, snout are the start pixels (1 jaw pixel changed by palette) |
| 2 | PASS | PASS | Stock end is beside the jaw; the pig faces down-left |
| 3 | PASS | PASS | Grey rifle with magazine, one clear shape against pink hands and vest |
| 4 | PASS (weak) | PASS (weak) | No lump, no long thin forearm. The near sleeve is dark and short; it is not easy to see where it starts at the image-right shoulder. Yaroslav must look |

Technical checks:

| # | Result | Note |
|---|---|---|
| 1 | PASS | Head outside the mask |
| 2 | PASS | Rows 15 and 66 same; boots outside the mask |
| 3 | PASS | Vest right edge, legs and boots outside the mask are the same; chest inside the mask is new camo of the same type |
| 4 | PASS | Stock at `(34,45)` touches the image-left shoulder below the jaw |
| 5 | PASS (weak) | Right hand at `(37..40,49..52)` on the grip behind the magazine; left hand at `(27..29,54..56)` under the handguard. The left arm is a dark band across the chest; the link to the image-right shoulder is not clear |
| 6 | PASS | 45°, muzzle below and left of the snout tip |
| 7 | PASS | 18.4 px (18..26) |
| 8 | PASS | Magazine, grey metal, light grey line, dark outline. The old brown stick is gone |

Forbidden list: no new character from text, no rotate tool, no forbidden start files, no hip or centre hold, no flat or down barrel, no brown stick, no box, no sleeve lump, no extra hand (after cleanup), no muzzle flash. PASS.

## What PixelLab did well

- It followed the guide bar: angle and length are almost the same as the guide line.
- It drew a real rifle shape (receiver, magazine, barrel, light line) from a flat bar, in the style of the straight reference.
- With a tight mask it kept the head and the legs fully.
- It matched the camo and outline style of the start.

## What PixelLab could not do (limits)

- It does not always keep the body inside the mask: seed 9502 cut a hole in the torso and removed the far leg. Seed 9503 lost the camo detail. Only 1 of 3 seeds is good.
- It does not remove pixels of the old pose that are inside the mask when they match the body colours: the old pink near hand stayed (cleanup was necessary).
- It does not draw a clear near arm from the guide block: the sleeve is a dark band, not a clear bent arm.
- `inpaint-v3` has no style image field, so the straight reference was given only through the guide colours.
- `reduce-colors` with the palette changed 1 outline pixel of the jaw, because that colour is not in the palette file.

## Later steps

1. After Yaroslav approves: Claude moves the full sprite down 7 px to ground row 73.
2. Diagonal ready walk (6 to 8 frames), straight ready walk, death frames (see spec).
