# Camera test

**All 15 views pass the outline check.** The lowest IoU is 0.87874 for the diagonal recruit at 50°. The limit is 0.85.

[4× comparison](compare.png) · [2× field comparison](compare-field.png) · [Measurement lines](measurements.png) · [Full results](results.csv) · [Tool instructions](../../../../tools/art/guide/README.md)

![Three camera angles on the field](compare-field.png)

I recommend **40°** for the next field test. It gives the clearest view of the snout, hands and boots. At 50° the tank deck is easier to see. At 60° the helmet hides most of the face. Yaroslav has not selected an angle.

Each row shows 1 elevation above the ground. S means south. SW means southwest. W means west. The turret points in the direction of travel. The recruit keeps the ready pose. The previews centre the visible images for comparison.

## Make the guides

Run this command from the root of the repository.

```powershell
python tools/art/guide/render.py
```

The [renderer](../../../../tools/art/guide/render.py) uses 1 orthographic projection for the 2 units. Yaw changes the direction. It does not change the elevation or scale. The camera has no perspective convergence.

| Unit | Input | Canvas | Scale |
| --- | --- | --- | --- |
| Recruit | [M2 GLB](../style-test/astra/M2/recruit.glb) | 80 × 80 px | 1 px per model unit |
| Old tank | [Temporary OBJ](../../../../tools/art/guide/block.py) | 176 × 176 px | 108 px per 6.5 m |

The rough tank hull measures 6.5 × 3.3 m. The total height is 2.4 m. The front projection extends 3 m past the hull. The old test showed a 90 px front and a 108 px side. Those dimensions require different scales. I kept the 108 px side. The front spans 54 px after sampling.

Each angle folder contains 5 drawings and a `guides` folder. Each guide has a flat PNG, a mask and a JSON file. The JSON file gives the contact point and the other points for that unit.

- The recruit has points for the front boot, the head and the helmet.
- The tank has points for the near track, the centre of the base and the turret pivot.
- The contact point can move up when part of the unit extends past the feet. Use the coordinates in the JSON file.

## Draw the sprites

The built-in OpenAI image tool made 2 transparent sheets. Input 1 gave the shape and the camera for each drawing. Input 2 gave the colours and details. The [sheet tool](../../../../tools/art/guide/sheets.cjs) can make both inputs again.

| Unit | Input 1 | Input 2 | Prompt | Drawing |
| --- | --- | --- | --- | --- |
| Recruit | 6 guides | [Approved recruit](../attack-infantry/recruit/README.md) | [Recruit prompt](source/recruit.txt) | [6 poses](source/recruit.png) |
| Old tank | 9 guides | [Vehicle test](../attack-vehicles/old_tank/README.md) | [Tank prompt](source/old_tank.txt) | [9 poses](source/old_tank.png) |

The recruit output ID is `exec-c83ce06a-c170-4b42-b0c7-c93a1b76fc17`. The tank output ID is `exec-6bf827fa-8968-4d43-aea4-e8f8ce424c3e`.

I sampled the drawings at the guide size. I adjusted the helmet rim and the track height before the final check. I corrected the eyes, snout and tusk with the approved face as a reference. The drawings have small differences in the highlights and wear marks.

The [recruit settings](source/recruit.json) and [tank settings](source/old_tank.json) contain the source rectangles and corrections. All visible pixels use the [48-colour palette](../attack-infantry/palette.png). The drawings get their outlines from the image sheets. The export does not copy the guide mask onto a drawing.

The 2× preview repeats a [field sample](source/field.png) from `frame_012.png`. See the [art record](../../../licenses/camera-test.md). I did not run Unity.

## Check the camera

The [check](../../../../tools/art/guide/check.py) reads the final PNG files in place. It checks the canvas, palette and alpha. IoU is the number of pixels common to both outlines divided by the number in either outline. The check counts all filled pixels. A score below 0.85 fails.

An outline alone cannot show the camera angle. The second check measures 2 vertical distances at the same column in each pair. The [cyan line](measurements.png) shows the upper distance. The red line shows the lower distance. The ratio is the upper distance divided by the lower distance.

- **Tank.** Measure from the far edge to the near edge of the deck. Then measure the visible wall down to the track base. The sample includes the visible load along that line. The script finds the shadow in the guide. It finds the dark track below the red panel in the drawing.
- **Recruit.** The body has no flat deck or wall. Use the visible helmet depth divided by the visible height below the rim. The script projects the helmet mesh separately. It finds the dark line below the crown in the drawing.

These ratios measure the visible surfaces at 1 column. They cannot prove an exact camera angle for a drawing. Compare each drawing with its own guide. Different directions expose different depths. The ratios have no separate pass limit.

| Angle | Unit | View | IoU | Guide ratio | Drawing ratio | Drawing distances (px) |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 40° | Recruit | S | 0.9311 | 0.828 | 0.828 | 24 / 29 |
| 40° | Recruit | SW | 0.9134 | 0.897 | 0.897 | 26 / 29 |
| 40° | Tank | S | 0.9681 | 4.235 | 4.235 | 72 / 17 |
| 40° | Tank | SW | 0.9341 | 3.313 | 3.177 | 54 / 17 |
| 40° | Tank | W | 0.9314 | 2.250 | 2.125 | 34 / 16 |
| 50° | Recruit | S | 0.9312 | 1.044 | 1.000 | 24 / 24 |
| 50° | Recruit | SW | 0.8787 | 1.174 | 1.174 | 27 / 23 |
| 50° | Tank | S | 0.9721 | 6.538 | 6.538 | 85 / 13 |
| 50° | Tank | SW | 0.9371 | 4.692 | 4.846 | 63 / 13 |
| 50° | Tank | W | 0.9221 | 3.000 | 2.857 | 40 / 14 |
| 60° | Recruit | S | 0.9096 | 1.600 | 1.786 | 25 / 14 |
| 60° | Recruit | SW | 0.8935 | 1.625 | 1.529 | 26 / 17 |
| 60° | Tank | S | 0.9716 | 8.364 | 8.364 | 92 / 11 |
| 60° | Tank | SW | 0.9169 | 7.667 | 7.778 | 70 / 9 |
| 60° | Tank | W | 0.9524 | 4.273 | 4.273 | 47 / 11 |

The largest difference in the upper distance is 2 px. The largest difference in the lower distance is 1 px. At 60° a change of 1 px has a large effect on the ratio.

## Time and cost

The test took about 15 min, including the tools, drawings, checks and notes. The extra cost was $0. I used 2 built-in image jobs, 0 PixelLab generations, 0 fal jobs and 0 Meshy jobs.

A second run took 10.8 s with the saved drawings. The guides took 3.6 s. The export took 0.9 s. The check took 2.8 s. The comparisons took 3.5 s. All 71 test files had the same hashes before and after the run.

### Estimate for 1 new angle

These estimates assume an existing model, approved references and reusable movement data. They include 1 correction pass. I did not make or time animations in this test.

| Unit | Work for 1 angle | Drawing and layers | Movement and checks | Total estimate |
| --- | --- | ---: | ---: | ---: |
| Infantry | 2 ready views and 8 walk frames per view | 5–10 min | 10–20 min | 15–30 min |
| Vehicle | 3 views, 4 movement frames per view and 8 turret directions | 10–20 min | 15–30 min | 25–50 min |

A new angle needs new drawings. The renderer changes the guides automatically. An artist must check the face, hidden areas, contact points and separate layers again.
