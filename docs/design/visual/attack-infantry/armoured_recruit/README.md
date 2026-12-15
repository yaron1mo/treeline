# Armoured recruit

[South walk](walk/straight.gif) · [Southwest walk](walk/diagonal.gif) · [Loose helmet](headgear-loose.png)

![Old drawing, rejected copy, new drawing and recruit at 4×](compare.png)

The top row shows the south view. The bottom row shows the southwest view. Column 3 shows the new drawings.

## Drawing

Use the [old south view](source/old/straight.png) and the [old southwest view](source/old/diagonal.png) as the base.
Keep the wide cheeks, small eyes, double chin, grey helmet and padded vest.
Use the other units only to check the camera tilt and the turn of the head.

| View | Body width | Old helmet | New helmet | Recruit helmet | New nostrils (x, y) |
| --- | --- | --- | --- | --- | --- |
| South | 50 px | 19 px | 24 px | 24 px | (38, 48) and (42, 48) |
| Southwest | 48 px | 20 px | 25 px | 25 px | (29, 50) and (31, 51) |

The helmet measurement includes all rows from the crown to the bottom of the rim. It gives a visual check of the camera tilt. It cannot give an exact camera angle.

In the southwest view, the snout points down and to the left. The near cheek is wider than the far cheek. Only the tip of the far ear shows.

## Source record

1. I gave the built-in OpenAI image tool the 2 old views in the order above. See the [prompt](source/turn-study.txt) and the [study](source/turn-study.png).
2. I used the study to check the side of the snout. I drew the bare heads and helmets by hand at 1× with the [48 colours](../palette.png). I used no pixels from the study or from other units.
3. I put each head on its old body. I kept the old vest, hands and boots. I hid the top 2 rows of the front handheld layer where it crossed the cheek.
4. I drew the open underside of the loose helmet below the new crown.
5. I used the [old body strips](source/old/walk/layers) and [offsets](walk/offsets.json) for the walk. I checked the head and shoulders with the helmet off.

The study ID is `exec-973edfa5-8b37-41fb-8c68-79dd4cd76f0f`. The tool gives no seed or model version.
I used Node.js, `pngjs` and `gifenc` for the pixel drawings and exports. The PNG layers contain the final pixels. The art and export took approximately 11 min. The extra cost was $0.

The [rejected version](source/rejected-copy/compare.png) stays in [source/rejected-copy](source/rejected-copy/). Its notes and test apply only to that version.

## Walk and checks

Each strip has 8 frames of 80 × 80 px. The cycle takes 1200 ms. Each boot stays down for 210 ms at the start of its step. The head moves 3 px to each side. See the [layer procedure](../STRUCTURE.md#walk-cycles).

Run these commands from the `attack-infantry` folder.

```powershell
python -B check.py
python -B check_walk.py
python -B armoured_recruit/check_head.py
```

The [head check](check_head.py) measures each helmet. It checks the eyes, nostrils, ears, cheek and chin. It checks the skin on the body layer in all 16 frames. Rows 56 to 79 must match the old body strips.

The check also looks for identical 4 × 4 blocks in the poses, bodies and helmets of the 4 units. Each block must have at least 4 colours and 8 visible pixels outside the dark outline colour. The check found 0 matches between this unit and the other 3. Use the [4× comparison](compare.png) for the visual check.
