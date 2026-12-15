# Rifleman face selection

![Phone comparison at 2×](compare-faces-phone.png)

[Open the 4× sheet](compare-faces.png). The rows show south, southwest and west. The first 2 columns show the old face (`719d72a`) and the rejected face (`3a8d308`).

| Choice | Expression | Details |
| --- | --- | --- |
| [V1](V1/) | Calm and focused | The eyes look straight ahead. |
| [V2](V2/) | Tired and grim | The eyes have dark shadows below them. The chin has light stubble. |
| [V3](V3/) | Determined | The eyes are slightly narrower. The mouth is firm. |

Each folder contains 3 complete views and 3 body layers. The [original layers](../layers/) supply the helmet and the weapon. The hands, ears and kit have no changes. The face is not visible in [northwest](../nw.png) or [north](../n.png). Keep both rear views.

## Checks

All 9 drawings passed. Only the pixels inside the face masks changed. Each image is 80 × 80 px. The outlines match the original outlines. The intersection over union (IoU) with each guide stays at 0.94444 for south, 0.89392 for southwest and 0.87666 for west.

Run these commands from the repository root with Python 3 and Pillow.

```powershell
python -B docs/design/visual/defenders/check.py
python -B docs/design/visual/defenders/rifle_squad/faces/check_faces.py
```

The second check uses a temporary folder. It puts the original equipment layers over each new body. It uses the [defender checks](../../check.py) to compare the result with the complete view and the guide.

## Source

The built-in OpenAI image tool used the [old views](../source/face/input.png) and the [prompt](source/prompt.txt) for the [study](source/m4.png). The output ID was `exec-674bb3b9-2004-4d3d-bb09-f05557546dc8`.

I drew the faces on copies of the body layers with Node.js and pngjs. I used the light skin colours from the [shared palette](../../palette.hex). The study is a reference only. See the [licence record](../../../../../licenses/defenders-stage-1.md).
