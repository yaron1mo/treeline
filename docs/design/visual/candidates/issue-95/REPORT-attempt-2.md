# Issue #95: recruit, front-left ready pose, report for attempt 2

Operator: pixel artist operator (Claude). Date: 2026-12-01. Try 2 of 2 (spec "Art step spec (Astra)", rework "Art review, attempt 1 (Astra)").

## Result

Selected variant: **seed 9504**, file `diagonal-ready-01-9504.png`.
Compare sheet for Yaroslav: `compare.png` (straight reference | diagonal start | result, 4x and 1x, on `#6b7a4a`).
Operator sheet: `compare-attempt-2.png` (start | guide | v1 | v2 | v3, 4x and 1x).

| File | Content |
|---|---|
| `guide-attempt-2.png` | New guide: the approved diagonal start with flat colour blocks inside the mask only |
| `mask-attempt-2.png` | New mask: white = PixelLab draws, black = keep (338 px) |
| `variant-1-attempt-2-raw.png` | Raw PixelLab output, seed 9504 |
| `variant-2-attempt-2-raw.png` | Raw PixelLab output, seed 9505 |
| `variant-3-attempt-2-raw.png` | Raw PixelLab output, seed 9506 |
| `diagonal-ready-01-9504.png` | Seed 9504 after `reduce-colors` (selected) |
| `diagonal-ready-01-9505.png` | Seed 9505 after `reduce-colors` |
| `diagonal-ready-01-9506.png` | Seed 9506 after `reduce-colors` |

The attempt 1 files stay in the folder without changes. `compare.png` now shows seed 9504.

## Rework points (Astra, attempt 1) and what I did

| # | Rework point | What I did | Result |
|---|---|---|---|
| 1 | Rebuild the guide from the approved diagonal. Restore `(36,43)` to `#7B3F36`. | New guide from `approved/recruit/a-clean/diagonal-walk-01.png`. Outside the mask, the guide is the start file, pixel for pixel. | `(36,43)` = `#7B3F36` in the guide and in all 3 results |
| 2 | Put the old hand pixel `(49,53)` in the mask. Keep every start pixel outside the mask. | The mask goes to column 49 in rows 46 to 56 (old near hand and image-right shoulder). Columns 50 and more stay black. | Pixels changed outside the mask: **0** (raw and final, all 3 seeds). Old pink at `(48,53)` and `(49,53)` is gone (PixelLab repainted it). |
| 3 | A distinct stock end beside the jaw. Keep the muzzle position. | Guide: rifle line from stock end `(37,46)` to muzzle `(21,58)`, a light butt plate pixel and a black end cap. | Seed 9504: grey stock end at `(40..41,45)`, directly below the cheek, right of the jaw pink. Muzzle at `(21,57)`, 1 px from the attempt 1 muzzle. |
| 4 | Near sleeve from the image-right shoulder through one bent elbow, forearm tapers into the hand. | Guide: light khaki sleeve (`a58e78`/`bda692`, dark outline) from shoulder `(45,48)` to elbow `(41,55)`, then forearm to wrist `(31,55)`, thinner. Drawn in front of the chest, below the rifle. | Seed 9504: khaki upper arm from the image-right shoulder down to the elbow is clear. PixelLab did not draw the forearm from the elbow to the left hand: the chest between them is dark vest. Not fixed. |
| 5 | Hand around the grip; magazine with a distinct dark outline. | Guide: pink hand block around the grip below the receiver; grey magazine with a black outline below the receiver. | Seed 9504: pink hand at `(37..40,50..53)` on the grip. The magazine is a grey block (`827666`) with a black edge at `(33..35,53..56)`, 3 x 4 px, below the receiver. Clearer than attempt 1. |
| 6 | Seeds 9504, 9505, 9506; 1x first, then 4x. | Done. See "Variants". | |

## Preparation (operator, no final pixels)

1. Start file: `approved/recruit/a-clean/diagonal-walk-01.png` (80 x 80).
2. Guide (flat colour blocks, a script draws them; the script and the colours come from `straight-ready-01.png` and the start file):
   - I removed the old brown stick (columns 15 to 32, rows 45 to 57) and put a flat vest column and outline at columns 31 and 32.
   - Rifle: black outline bar, gunmetal `625f5f` fill, light `887c74` line on the top edge, thinner dark barrel, from `(37,46)` to `(21,58)`. Magazine: grey block with black outline below the receiver.
   - Right hand: pink `cb877c` / `b85c4c` block around the grip.
   - Near sleeve: light khaki bent arm, shoulder `(45,48)` → elbow `(41,55)` → wrist `(31,55)`.
   - Left hand: pink block under the handguard at about `(27..29,54..56)`.
   - Old near hand `(48,53)`, `(49,53)`: vest colours.
3. Mask: all changed guide pixels + the chest and stick area (columns 20 to 48, rows 45 to 57), 2 px margin. Trim: rows 0 to 44 black (head, jaw, snout, ear), rows 59 and more black, rows 57 and 58 black from column 33 (legs), columns 50 and more black (right vest edge), rows 0 to 45 black from column 44. Mask size: 338 px.
4. The guide is the start file outside the mask (I checked: 0 different pixels).

## PixelLab calls

Balance before: **1591.8** generations. Balance after: **1561.7** generations. Cost of attempt 2: **30.1** generations. Total for both tries: 60.2 of the 70 budget (the spec maximum is 60.2).

| # | Tool | Seed | Input | Cost |
|---|---|---|---|---|
| 1 | REST `POST /v2/inpaint-v3` | 9504 | `inpainting_image` = `guide-attempt-2.png`, `mask_image` = `mask-attempt-2.png`, `no_background` true, `crop_to_mask` true | 10 |
| 2 | REST `POST /v2/inpaint-v3` | 9505 | same | 10 |
| 3 | REST `POST /v2/inpaint-v3` | 9506 | same | 10 |
| 4 | REST `POST /v2/reduce-colors` | - | the 3 raw images together, `palette_image` = `approved/palette-a-clean.png`, `dithering` "none" | 0.1 |

Exact prompt (`description`) of calls 1 to 3, sent unchanged from the spec:

```text
Pixel art, 1 px dark outline, top-left light, helmeted zombie pig recruit facing down-left, slight top-down view, compact gunmetal rifle with visible magazine and grey highlight, stock beside jaw at screen-left shoulder, barrel slopes 40 degrees down-left, right hand on grip, short bent left sleeve crosses chest, pink left hand under handguard, clear silhouette at native size.
```

No other fields were sent. The Pro schema has no style image, strength, negative description or prompt enhancer field (as the spec says). The calls ran as background jobs; I read the result from `GET /v2/background-jobs/{id}` (field `last_response.image`). `reduce-colors` returned 27 colours.

## Cleanup by operator

**0 px.** No pixel edits. The final files are the `reduce-colors` output. The pixels outside the mask are already the start pixels; no restore was necessary.

## Variants (Appearance checks at 1x first)

| Seed | 1x look | 4x look | Decision |
|---|---|---|---|
| 9504 | Same pig. Grey rifle from below the cheek to the lower-left, two pink hands on it. Khaki near arm at the image-right shoulder. | Stock end visible below the cheek. Magazine 3 x 4 px with black edge. No visible forearm between the elbow and the left hand. | **Selected** |
| 9505 | Same pig. Rifle is clear, magazine is the clearest of the 3. | Stock end merges again with the dark jaw edge. A large pink hand in the chest centre; the left hand under the handguard is only 2 px. Rifle is flatter (about 33°). | Reject (second best) |
| 9506 | Same pig, but the rifle is olive-brown, not grey. | Rifle merges with the vest; no clear magazine. | Reject |

## Measures on seed 9504 (source pixels)

- Stock end: `(41,45)` (top-right grey rifle pixel, below the cheek). Muzzle: `(21,57)`.
- Line stock end → muzzle: dx 20, dy 12 = **31°** below the horizontal (limit 30–50: pass, near the lower limit). The barrel part alone (`(27,52)` → `(21,57)`) is about 40°.
- Length stock end to muzzle: **23.3 px** (limit 18–26).
- Snout tip: about `(31,40)`. The muzzle is below and to the left of it.
- Bounding box: x 20..55, rows 15..66 (start: x 22..55, rows 15..66). Only the barrel goes 2 px farther left.
- Pixels changed outside the mask: **0**. `(36,43)` = `#7B3F36`.
- Visible colours: 27 (limit 31). Background transparent, 80 x 80.

## Spec checks, seed 9504

Appearance checks:

| # | 1x | 4x | Note |
|---|---|---|---|
| 1 | PASS | PASS | Head is outside the mask; helmet, ear, snout are the start pixels |
| 2 | PASS | PASS (weak) | The pig faces down-left with the rifle up at the shoulder. The stock end is grey below the cheek, but it is small (2 to 3 px) |
| 3 | PASS | PASS | Grey rifle with dark edge reads as a compact rifle against the pink hands and the khaki/olive vest. Magazine below the receiver with a black edge |
| 4 | FAIL (weak) | FAIL | Khaki upper arm from the image-right shoulder to the elbow, no lump. The forearm from the elbow to the left hand is not visible; the left hand looks attached only to the rifle |

Technical checks:

| # | Result | Note |
|---|---|---|
| 1 | PASS | Helmet rim, snout tip, hanging ear: same pixels |
| 2 | PASS | Helmet top row 15, lowest sole row 66; boots and gap outside the mask, same pixels |
| 3 | PASS | 0 pixels changed outside the mask |
| 4 | PASS (weak) | Stock end at `(40..41,45)` touches the shoulder below the cheek; small but grey and distinct from the jaw edge |
| 5 | FAIL | Right hand `(37..40,50..53)` on the grip: pass. Left hand `(26..29,54..56)` under the handguard: pass. The left arm connects to the image-right shoulder, but no forearm reaches the left hand: fail |
| 6 | PASS | 31° (near the lower limit); muzzle below and left of the snout tip |
| 7 | PASS | 23.3 px |
| 8 | PASS | Grey metal, light line, dark edge, magazine with black edge; old brown stick gone |

Keep checks: 1 to 5 PASS (0 pixels outside the mask changed; size, rows and ground point same; 27 approved colours; transparent).

Forbidden list: no new character from text, no rotate tool, no forbidden start files, no hip or centre hold, no flat or down barrel, no brown or pink stick, no box, no sleeve lump, no extra hand, no muzzle flash: PASS. Floating hand: the left hand has no visible forearm (see Appearance 4): FAIL (weak).

My summary: seed 9504 fixes rework points 1, 2, 3, 5 and 6. Point 4 (a continuous forearm from the elbow to the left hand) is not fixed. Failed checks: Appearance 4, Check 5 (forearm part), Forbidden 5 (floating hand, weak). This was the last try (2 of 2). If Astra fails Appearance 4 again, the failed check goes back to Claude, as the spec says.

## What PixelLab did well

- With the new tight mask, it changed 0 pixels outside the mask. The `reduce-colors` output also kept `(36,43)` this time.
- It followed the guide line: the rifle position, angle and length are near the guide.
- It drew a real rifle shape (stock, receiver, magazine, barrel, light line) from flat blocks, in the gunmetal colours of the straight reference.
- It removed the old pink near hand when the mask included it.
- It drew the light khaki upper arm at the image-right shoulder from the guide block.

## What PixelLab could not do (limits)

- It does not keep a thin forearm across a dark, busy chest: it mixes the forearm with the vest camo. A guide block alone does not make a clear limb at this size.
- In 2 of 3 seeds (9505, 9506) the stock end or the whole rifle merged with the dark jaw edge or the vest.
- Results change much between seeds: 9506 made the rifle olive-brown; 9505 moved the stock end back into the dark jaw edge and made the left hand 2 px.
- `inpaint-v3` (Pro) has no style image or strength field, so the straight reference can only go in through the guide colours.

## Later steps

1. After Yaroslav approves: Claude moves the full sprite down 7 px to ground row 73.
2. Diagonal ready walk (6 to 8 frames), straight ready walk, death frames (see spec).
