# How to make an infantry attacker

Use the normal [M4 pair](recruit/source/reference.png) as the base. The letter B in the blind test means M4. Do not use the alternate face in the M4 subfolder `B`.

## Files for 1 unit

| File | Contents |
| --- | --- |
| `straight.png` | Full sprite facing south |
| `diagonal.png` | Full sprite facing southwest |
| `layers/<view>/body.png` | Bare head, ears, clothes and hands |
| `layers/<view>/weapon.png` | Visible part of the handheld item |
| `layers/<view>/headgear.png` | Helmet or cap with its attachments |
| `headgear-loose.png` | Separate drawing of the empty helmet or cap |
| `source/` | Inputs, original outputs and prompts |
| `README.md` | Input order, output IDs, cost and time |

Each sprite and layer measures 80 × 80 px. The origin is the upper left corner. Row 0 is the first row. The lowest sole touches row 74. The commander has an aerial above the cap. The aerial stays on the body.

## Procedure

1. **Manual.** Select the kit reference for the new unit.
2. **Manual.** Give the image tool the approved pair first.
3. **Manual.** Add the kit reference as the second input.
4. **Manual.** Adapt the [regular prompt](regular/source/redraw.txt) for the new kit.
5. **Image tool.** Draw both views together on a transparent sheet.
6. **Manual.** Compare both views with the recruit at 2×.
7. **Image tool.** Make the [bare pair](regular/source/bare.txt) from the selected sheet.
8. **Manual.** Mark the limits of each figure on both sheets.
9. **Pixel editor.** Sample the centre of each pixel group at the final size.
10. **Manual.** Align the feet on row 74.
11. **Manual.** Apply the shared palette to both views.
12. **Manual.** Correct the eyes, snout, tusk, gloves and small highlights at 1 px intervals.
13. **Manual.** Copy the visible kit to the 2 upper layers.
14. **Manual.** Keep the fingers on the body layer.
15. **Manual.** Fill the areas behind the kit with pixels from the bare pair.
16. **Manual.** Check the ears, hands and scalp with the 2 upper layers hidden.
17. **Image tool.** Draw the loose item from the front layer with the [loose item prompt](recruit/source/loose.txt).
18. **Manual.** Centre the loose item on a transparent canvas.
19. **Manual.** Save the exact prompts, input order, output IDs and original images.
20. **Manual.** Add the unit to the preview and the check script.
21. **Script.** Check the files as specified below.

The image tool draws the bodies. The pixel work uses samples from those drawings. I used Node.js and `pngjs` for sampling, colour selection, manual pixel corrections and export. The final PNG layers contain the corrections. The source sheets alone cannot reproduce those corrections.

## Sample areas for this set

Coordinates start at the upper left corner of the source sheet. Each entry gives x, y, width and height in px. Use the same area for the bare pair. The final size includes the outline.

| Source | Straight area | Final size | Diagonal area | Final size |
| --- | --- | --- | --- | --- |
| `regular/source/redraw.png` | 181, 271, 441, 652 | 36 × 54 | 949, 272, 427, 651 | 36 × 53 |
| `special_forces/source/redraw.png` | 173, 266, 447, 667 | 36 × 54 | 952, 275, 438, 658 | 36 × 53 |
| `armoured_recruit/source/vest.png` | 86, 45, 748, 830 | 50 × 54 | 994, 54, 720, 829 | 48 × 54 |
| `commander/source/redraw.png` | 165, 211, 425, 724 | 35 × 59 | 964, 248, 405, 690 | 34 × 57 |

The commander sizes in this table apply before the manual extension of the aerial. The recruit uses the original layers at 1×.

## Shared palette

![48 colours](palette.png)

Each square in `palette.png` measures 16 × 16 px. The file has 8 columns and 6 rows. Transparency uses alpha 0. Each visible pixel uses alpha 255.

| Row from the top | Use |
| --- | --- |
| 1 | Near-black outline, shadows, leather and tan cloth |
| 2 | Olive cloth, helmet and warm highlights |
| 3 | Ears, snout, hands and light on the face |
| 4 | Canvas, pouches, bone and pale highlights |
| 5 | Dark metal, armour and grey hair |
| 6 | Brass in columns 1 to 4 and green glass in columns 5 to 8 |

1. Read the centre colour of each square.
2. Select the colours for each material.
3. Match each sample to the nearest colour for that material.
4. Use the same selections for both views.
5. Check the lit surface, shadow and brightest point of each material across the pair.
6. Keep the outer line 1 px wide.
7. Save the PNG without smoothing.

The original recruit already uses many of the same colours in both views. The diagonal helmet has more brown in the shadow. Its brightest reflection also has a different colour. I matched these areas to the straight helmet. I also matched the snout, ear and metal highlights. The check compares both transparency masks with M4.

## Check the result

1. Install Pillow for Python 3.10 or later.
2. Run `python check.py` from this folder.
3. Inspect the [phone preview](lineup-phone.png) at its original size.

The script reads the files without changing them. For each view, it puts the body, weapon and headgear at (0, 0), in that order. It compares all 6400 pixels with the full sprite. It also checks the palette, canvas, transparency and sole position.

The previews use a ground colour of `#938E7A`. This colour occurs only in the previews. The script checks each preview pixel against the correct sprite at 2× or 4×. The result for each comparison is 0 different pixels.

## Time and cost

These estimates divide about 15 min of art work between the 5 units. The image jobs ran together. The estimates exclude the final documentation and commits. A single unit can take longer if the image jobs run in sequence.

| Unit | Estimated time | New sheets for the unit | Extra cost |
| --- | --- | --- | --- |
| `recruit` | 2 min | 0 | $0 |
| `regular` | 3 min | 2 | $0 |
| `special_forces` | 3 min | 2 | $0 |
| `armoured_recruit` | 4 min | 3 | $0 |
| `commander` | 3 min | 2 | $0 |

The 10th sheet contains all 5 loose items. The [recruit record](recruit/README.md) includes its prompt and output ID. The built-in OpenAI image tool gives no seed or model version. I used no PixelLab, fal or Meshy jobs for this set.
