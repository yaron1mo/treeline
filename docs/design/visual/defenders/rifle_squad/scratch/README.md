# Rifleman · 3 new concepts

![Comparison at 2×](compare-phone.png)

[Full figures at 4×](compare.png) · [Faces at 1×, 2× and 4×](face-check.png)

I recommend concept 1 for the base defender. The plain helmet leaves the cheeks clear. At 2×, I can see both eyes and the short chin.

## Review

1. Open the [face sheet](face-check.png) at 100% zoom.
2. Compare the 3 faces with marksman B and the sniper in the 2× row.
3. Check the turn from south to southwest and west.
4. Select 1 concept before work starts on the rear views.

The last 2 columns always show the south view. Each large image shows all 3 views of 1 concept.

| Concept | Detail | South | Southwest | West |
| --- | --- | --- | --- | --- |
| [1 · Open](concept-1.png) | High olive helmet, brown vest | [s](concept-1/s.png) | [sw](concept-1/sw.png) | [w](concept-1/w.png) |
| [2 · Scarf](concept-2.png) | Sand and olive helmet, low scarf | [s](concept-2/s.png) | [sw](concept-2/sw.png) | [w](concept-2/w.png) |
| [3 · Headset](concept-3.png) | Dark helmet, headset, short stubble | [s](concept-3/s.png) | [sw](concept-3/sw.png) | [w](concept-3/w.png) |

## Face check

I measured the width between the temples. I measured the height from below the helmet rim to the chin. I excluded the ears and the stubble. The gap is the distance between the inner edges of the dark eyes.

| South view | Width | Height | Eye gap |
| --- | ---: | ---: | ---: |
| 1 | 16 px | 9 px | 6 px |
| 2 | 18 px | 9 px | 4 px |
| 3 | 18 px | 9 px | 6 px |

I checked each face at 1×, 2× and 4×. The front faces look wide at 2×. The collar stays below the chin. The 2× sheet shows the pixel scale. The size on a phone depends on the screen.

## Source and pixel work

The built-in OpenAI image tool made 3 images of 2172 × 724 px each. I used the [3D guides](source/layout.png) for the angle. The [style sheet](source/refs.png) shows marksman B, the sniper, the machine gunner and the recruit. I used no old rifleman art.

Each call used the first part of the [prompt file](source/prompts.txt) and 1 numbered description. See the [source record](../../../../../licenses/rifleman-concepts.md).

I reduced each figure to fit its [guide](../guide/). I used a weighted sample for each pixel. I increased the contrast and applied the [M4 palette](../../palette.hex). I drew the outline, face and small details on the new sprites with Node.js and pngjs. The sprite files contain the final pixel changes for this review.

## Guide check

The camera is 40° above the ground. The figure turns 45° between views. The table gives the overlap of each sprite with its guide. I divided the common area by the total area of the 2 outlines together. I used the saved positions.

| Concept | South | Southwest | West |
| --- | ---: | ---: | ---: |
| 1 | 0.90979 | 0.91503 | 0.89668 |
| 2 | 0.91754 | 0.89129 | 0.90607 |
| 3 | 0.90947 | 0.90021 | 0.89914 |

All 9 sprites pass the minimum of 0.85. Each PNG has 80 × 80 px. Each figure has 1 continuous outline and a transparent background. The lowest sole is on row 74. All colours are in the palette. All 30 full figures and 45 face samples on the sheets match the source pixels.
