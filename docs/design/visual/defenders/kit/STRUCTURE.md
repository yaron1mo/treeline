# How to extend the infantry kit

## Save one identity

Give each new defender a different nonnegative integer seed. Call `spawn(seed)` once. Save all 6 fields from [the example](identity.json). Save the current tier with the unit record.

| Field | Values | Use |
| --- | --- | --- |
| `seed` | Integer | Select the initial items and calculate the call sign. |
| `face` | young, stubble, older, tired | Keep the human face ID for the life of the defender. |
| `headgear` | open, cover, headset | Keep the helmet shell and its colour. |
| `neck` | none, shemagh, bandana | Use a transparent layer for none. |
| `camo` | olive, sand, woodland | Select a set of [colour ramps](ramps.json). |
| `marks` | 0 to 2 different IDs | Use pack, patch, wrap or tape. The wrap is the tourniquet on the vest. |

The prototype uses a letter and a number for the call sign. Divide the seed by 26. Use the remainder for the letter from A to Z. Use the whole part for the number. Seed 100 gives W-03. The same seed gives the same call sign. The game must allocate unique seeds.

Read the saved IDs when you load a defender. For a prototype file with the old blue uniform, change only `camo` to `woodland`. The third colour set keeps the same position in the list. The order of marks in a save has no effect on the drawing.

## Change the tier

Use `upgrade(unit, tier, target)` in [generator.py](generator.py). It checks the next tier in [kit.json](kit.json). It returns the same identity and the new tier. Use `render(unit, tier, view)` to draw the result.

| Tier | Face | Extra layers | Next tier |
| --- | --- | --- | --- |
| rifleman | Selected face | None | marksman |
| marksman | Skull print and the original eyes | Ear cups and mount | sniper or machine_gunner |
| sniper | Skull | Net at the rim, ear cups and mount | None |
| machine_gunner | Skull | Ear cups and optics on the mount | None |

The same helmet stays below the extra layers. The tape stays above them. In the 2 rear views, the eyes are out of sight. The pack sits to one side of the spine.

## Place a layer

Use an 80 × 80 px transparent PNG for each view. Pixel (0, 0) is at the top left. The x value increases to the right. The y value increases down the image. Keep the lowest sole on row 74.

The [reference anchors](anchors.json) use the rifleman canvas. Each guide JSON file gives the projected points for one body and view. The artist sets the local offsets for the collar, back, arm and vest.

The `kit_guides` list in [kit.json](kit.json) selects the views in `guides/<body>/`. All other views use `../<body>/guide/`. The south guides for the rifleman and marksman keep the original head, crown, face and belt positions.

| Anchor | Guide point | Layers |
| --- | --- | --- |
| head | head | Face, mask, eyes, skull |
| helmet | crown | Helmet, ear cups, mount, optics, net, tape |
| neck | head | Scarf or bandana |
| back | belt | Pack and straps |
| arm | belt | Plain patch |
| vest | belt | Tourniquet |

Subtract the reference guide point from the target guide point. Round each difference once. Add the difference to the reference anchor. Move the layer by this difference. For example, the southwest head moves from (42, 31) to (45, 31) for the sniper.

Stack the body, pack, patch, wrap, neck item, front equipment, face, eyes, helmet, extra layers and tape. In the rear views put the equipment behind the body. The files in [bodies](bodies/) use the target canvas. Do not shift them a second time.

The first colour set in [ramps.json](ramps.json) gives the source colours. Map each colour to the same position in the selected ramp. Apply this change to the body base, helmet, ear cups and net. Keep the skin, bones, equipment in the front layer, scarf and marks on their own layers.

The woodland pattern repeats every 16 × 12 px. It uses brown and green patches on the 3 middle cloth colours. The pattern moves with the layer.

## Add an item

1. Select the slot and anchor. Give the item a permanent ID.
2. Use the [M4 references](source/prompts.txt) and the 5 guides. Draw south, southwest, west, northwest and north. Check the light from the upper left.
3. Put the files in `items/<slot>/<id>/`. Name them `s.png`, `sw.png`, `w.png`, `nw.png` and `n.png`. Use the folder `mark` for a small mark.
4. Use only the [shared palette](../palette.hex). Set alpha to 0 or 255. Keep the art at its anchor. Remove all temporary guide pixels.
5. For a face, copy its eye pixels into `items/eyes/<id>/` for s, sw and w. Include the brows. Keep the cheeks clear of the collar.
6. Add the ID to the slot in `kit.json`. For a mark, set its anchor there. For a new colour set, add the 3 matching ramps to `ramps.json`.
7. Update the catalogue layout in `previews.py`. Add space for a new cell if necessary. Make the sheets and [run the checks](README.md#repeat-the-checks). Inspect both upgrades at 2× and 4×.

## Add a tier

1. Make 5 projections with the [guide pipeline](../guides.py). Save each PNG and JSON pair in `../<body>/guide/`. Use the same camera and canvas.
2. Draw the body and its equipment against the guide. Keep the head separate. Save 5 views in each of `bodies/<body>/base/` and `bodies/<body>/front/`.
3. Add a row to `tiers` in `kit.json`. Set the body folder, face rule, extra layers and permitted next tiers. Add the new ID to the previous tier's `next` list.
4. For a new helmet attachment, draw all 5 views in `items/extra/<id>/`. Set its position in the list of extras. Update the colour rule in `layers()` if the attachment uses camouflage.
5. Extend the labels and sheet dimensions in `previews.py`. Check every item on the new body. Keep the minimum IoU at 0.85. Correct the art if a seam opens or an item covers the eyes.

## Manual work and cost

These estimates apply to one new item for the standing pose after setup. They include the 5 views, the pixel corrections and one check. The initial prototype used shared image calls for several items.

| Work | Estimated time | Image calls |
| --- | ---: | ---: |
| Small mark from existing art | 2 to 5 min | 0 |
| New colour set in the shared palette | 2 to 5 min | 0 |
| Scarf, pack or helmet | 5 to 15 min | 0 to 1 M4 |
| Human face and eye layers | 10 to 20 min | 1 M4 |

The local scripts have no API cost. The image tool gives no price per call. The estimates use no paid fal calls or PixelLab credits. A new pose can increase the time.

The artist selects the source art, draws each view and checks the fit. The scripts select items, apply the colours, align the layers and compare the results with the guides.

## Add animation later

Store an x and y offset for each anchor in each frame. Add that offset after the change of tier and view. Move each rigid item with its anchor. Move the tape and helmet together. Use the arm offset for the patch.

Draw each face once for each new pose and view. Copy its eyes to the matching mask opening. Draw a new scarf fold if the chin or shoulder changes the visible edge. Check every frame for gaps. Keep the identity unchanged throughout the animation.
