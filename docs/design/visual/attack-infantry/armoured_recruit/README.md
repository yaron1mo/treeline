# Armoured recruit

[South walk](walk/straight.gif) · [Southwest walk](walk/diagonal.gif) · [Loose helmet](headgear-loose.png) · [All 5 units](../lineup.png)

![Recruit, regular, previous armoured recruit and large armoured recruit at 4×](compare.png)

The top row shows the south view. The bottom row shows the southwest view.
Column 3 shows the [previous size](source/normal-size/). Column 4 shows the new size.
The soles touch the same ground line in each row.

## Size and position

Use the [112 × 112 px canvas](meta.json) for each pose, layer and walk frame.
Count from row 0 at the top. The lowest sole touches **row 104**.
For the other 4 units, the canvas is 80 × 80 px. The sole touches row 74.
To align the units, put the top of each smaller canvas 30 px below the top of the large canvas.
Keep the same pixel size for all units.

| View | Recruit height | Previous width × height | New width × height | Height ratio to recruit | Helmet depth |
| --- | --- | --- | --- | --- | --- |
| South | 54 px | 50 × 54 px | 84 × 79 px | 1.46 | 35 px |
| Southwest | 52 px | 48 × 53 px | 82 × 78 px | 1.50 | 37 px |

The dimensions include the outline. They exclude the transparent margin.
The helmet depth includes the crown and rim. Use its proportion of the total height to check the camera tilt.

## Walk

Each transparent strip has 8 frames in 1 row of 896 × 112 px.
Frame 0 is the ready pose. The cycle takes 1800 ms.
The boot on the right of the image supports the body in frames 0 to 3.
The other boot supports it in frames 4 to 7.
Frames 0 and 4 each last 300 ms. The head moves 4 px to each side.

1. Read the [frame times and offsets](walk/offsets.json).
2. Select the square at x = 112 × the frame number on the [body strip](walk/layers/).
3. Add the handheld layer and the helmet in that order. Use the offsets for the selected view and frame.

See the [layer procedure](../STRUCTURE.md#walk-cycles) for the other units.

## Source record

1. I gave the built-in OpenAI image tool the previous [south](source/normal-size/straight.png) and [southwest](source/normal-size/diagonal.png) views in that order.
2. I used the [prompt](source/size-study.txt) and [study](source/size-study.png) to check the width of the shoulders and the curve of the belly.
3. I drew both poses at 1× with the [48 colours](../palette.png). I kept the small eyes, wide cheeks, double chin, grey helmet and padded vest. I drew the snout and ears in the direction of the turn.
4. I drew the bare heads under the helmets. I added the open underside to the loose helmet.
5. I drew the boots for each step. I moved the vest, arms and head separately. I checked the face with the helmet on and off.

The study ID is `exec-4db8191c-b416-40c6-a724-0804b130309c`. The tool gives no seed or model version.
The game layers contain no pixels from the study. I used Node.js, `pngjs` and `omggif` for the drawings and exports.
The art and export took approximately 13 min. The extra cost was $0.

## Checks

Run these commands from the `attack-infantry` folder.

```powershell
python -B check.py
python -B check_walk.py
python -B armoured_recruit/check_head.py
```

The [unit check](check_head.py) measures the body and helmet. It checks the eyes, nostrils, ears, cheeks, chin and support foot in all 16 frames.
It also checks the 4× comparison. It found 0 identical detailed 4 × 4 blocks with the recruit, regular or special forces.
The [archive](source/normal-size/) contains the previous files. Its commands and relative paths apply to the old folder layout.
