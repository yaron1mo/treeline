# Infantry kit

One defender keeps one call sign and one set of items. An upgrade changes the body. The marksman keeps the eyes of the rifleman. Both skeletons use the same skull.

[Compare the old and new poses at 4×](compare-hold.png). The last column shows the sniper. The first row shows the new diagonal in the south view. The southwest and west views keep their original poses.

[Follow 3 defenders through both upgrades at 4×](paths.png) · [Compare all 5 views](views.png) · [See the items and colour ramps](items.png)

![12 riflemen at 2×](random-12-phone.png)

[Open the same 12 riflemen at 4×](random-12.png). Use 100% zoom for the pixel check. The size on a phone depends on the screen.

## What to check

1. Find **W-03** in the [upgrade sheet](paths.png). Follow the yellow tape, the helmet cover and the checked scarf across the first row.
2. Compare **J-06** with **E-08**. J-06 keeps the red bandana. E-08 keeps the dark helmet, woodland uniform, pack and arm patch.
3. Compare column 03A with 03B. Both start at the marksman in column 02. Each pair shows south on the left and southwest on the right.
4. Open [all views](views.png). Read each row from south to north. Only the muzzle shows above the helmet in the 2 rear views.

The riflemen use 12 different seeds. The sample uses Python 3.11 and a random draw with seed 1231 from 0 to 259. I selected a draw that includes all 4 faces. The 3 examples in the upgrade sheet show all helmet, neck and camouflage options.

## Make a sprite

Use Python 3.11 and Pillow. Install NumPy for the checks. Run these commands from the repository root. The example writes to a new folder in the system temporary directory.

```powershell
$kit = "docs/design/visual/defenders/kit"
$out = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
python -B "$kit/generator.py" --seed 100 --save "$out/unit.json" --out "$out/rifleman.png"
python -B "$kit/generator.py" --identity "$out/unit.json" --tier marksman --view sw --out "$out/marksman.png" --layers
python -B "$kit/generator.py" --identity "$out/unit.json" --tier sniper --view s --out "$out/sniper.png"
python -B "$kit/generator.py" --identity "$out/unit.json" --tier machine_gunner --view s --out "$out/gunner.png"
```

The first command for the generator makes [this identity](identity.json). The call sign is W-03. The other commands use the same file. Use a new output name for each export with `--layers`. The generator puts the layers in a folder with the suffix `.layers`. Stack the files in number order at (0, 0).

Use the [structure guide](STRUCTURE.md) for the item names, anchors, upgrade rules and work estimates.

## Repeat the checks

```powershell
python -B "$kit/previews.py"
python -B "$kit/verify.py"
```

The first script makes the 6 sheets. The second script checks the sheets and writes [results.csv](results.csv). Each row gives the lowest overlap for one body and view. It also gives one set of items with that result.

| Check | Result on 16 December 2026 |
| --- | --- |
| Legal sets | 4 faces × 3 helmets × 3 neck options × 3 colour sets × 11 mark sets = 1,188 |
| Complete sprites | 1,188 sets × 4 bodies × 5 views = 23,760 passes |
| Layer order | The pixel values from a separate paste test agree with the complete sprites. |
| Fit | All outlines are continuous. No scarf changes the outer edge. Each helmet touches the head. |
| Face size at 2× | Young, older and tired faces are 32 × 18 px. The face with stubble is 36 × 18 px. |
| Eyes | All visible eye pixels agree with the human face in south, southwest and west views. |
| Colours | All opaque pixels and all 3 ramps use the [56 shared colours](../palette.hex). |
| South poses | The minimum overlap is 0.91588 for the rifleman and 0.92885 for the marksman. |
| Minimum overlap | 0.86721 for the southwest sniper with the headset and pack. The limit is 0.85. |

The overlap is the intersection over union (IoU). Divide the common pixel count by the pixel count in either outline. Use the complete pose with its equipment. Use the original guide at its saved position. A body layer alone has no head.

The face check uses the skin at both temples on the eye row. It measures the height on the centre line from below the rim to the chin. The 4 faces are 16 or 18 px wide and 9 px high at 1×.

## South poses

The [new guides](guides/) use the original 40° camera and the same anchors. Each guide gives the position of the 2 gloves and the tip. To make the guides again, install NumPy, Pillow and trimesh. Run `python -B "$kit/hold.py"` before the checks.

The built-in OpenAI image tool made [1 M4 study](source/hold.png) from the [original poses](source/hold-input.png) and the [3D guides](source/hold-guide.png). See the [prompt](source/hold-prompt.txt). I used the study for the sleeves, vest, gloves and rifle. The face and item layers have no changes.

The [comparison](compare-hold.png) uses [W-03 before the change](source/before.png) from commit `9d28399`. The generator makes the new poses and the sniper from the same seed.

## Original art sources and cost

- I separated the [3 rifleman concepts](../rifle_squad/scratch/README.md) into items. Concept 1 supplied the front body and open helmet. Concept 2 supplied the cover and scarf detail. Concept 3 supplied the headset and stubble.
- I used the [approved layers](../README.md) for the other bodies, the rear poses, the mask, the skull and the extra equipment. The helmet rims give clearance for the skull. The rear equipment layers keep the original pixels.
- I used the saved 40° projections from the [3D guide pipeline](../guides.py). The generator reads the guide points. The check reads the guide outlines.
- The built-in OpenAI image tool made [2 face studies on one sheet](source/faces.png) and [one sheet of equipment](source/gear.png). See the [M4 prompts](source/prompts.txt) and the [source record](../../../../licenses/defender-kit.md). The tool gave no model version or seed.
- I reduced the new art to the pixel scale. I selected the colours, cut the layers and corrected the pixels at the seams. The final PNG files contain these changes. The generator uses the saved layers.
- The art, scripts, review sheets and tests took about 17 minutes, from 03:48 to 04:05 UTC. The 2 M4 calls took about 61 seconds in total. The tool gave no price. PixelLab used 0 calls. The cost for fal was $0. I did not use Meshy.

This prototype covers the standing pose. It has no Unity changes. At 2× the helmet, scarf and uniform are easier to see than the eye detail. A front view shows only the straps of the pack.
