# Rifleman

The rifleman is a young adult. He has a firm jaw, low eyebrows and a closed mouth. He looks straight ahead. He has a plain olive helmet with tan tape. Both hands have skin.

The depth from the crown to the rim is 24 px in the south view. It is 25 px in the southwest view. These measurements match the approved recruit. The 5 older files with the prefixes `rifle_squad_` and `sheet-` are outside this set.

[All views](../lineup-views.png) · [Body layers](../bodies.png) · [Loose headgear](headgear-loose.png)

## Views

| View | Layers | Guide | Size in px | IoU |
| --- | --- | --- | --- | ---: |
| [s](s.png) | [Body and kit](layers/s/) | [Image](guide/s.png) and [points](guide/s.json) | 32 × 55 | 0.94444 |
| [sw](sw.png) | [Body and kit](layers/sw/) | [Image](guide/sw.png) and [points](guide/sw.json) | 35 × 57 | 0.89392 |
| [w](w.png) | [Body and kit](layers/w/) | [Image](guide/w.png) and [points](guide/w.json) | 38 × 55 | 0.87666 |
| [nw](nw.png) | [Body and kit](layers/nw/) | [Image](guide/nw.png) and [points](guide/nw.json) | 34 × 55 | 0.93301 |
| [n](n.png) | [Body and kit](layers/n/) | [Image](guide/n.png) and [points](guide/n.json) | 32 × 56 | 0.91201 |

## Face

Compare the [5 views](../compare-rifleman.png). The [input](source/face/input.png) shows the first 3 views before the change. I used the [new study](source/face/m4.png) to draw the eyes, nose, jaw and mouth on the body layer. I changed the colour of the ears and hands to match the skin. The helmet and the outline did not change.

The [prompt](source/face/prompt.txt) gave output `exec-fa6f241f-913f-4ed6-aeb9-15b5f3cb4b0f`.

## Rear views

See the [comparison](../compare-back.png) and the [new guides and drawings](../README.md#rear-views). The body hides the hands. Only the muzzle shows above the helmet.

## First drawings

The first input was the [approved recruit pair](../../attack-infantry/recruit/source/reference.png). The second input was the [guide layout](source/layout.png).

The built-in OpenAI image tool made the [M4 sheet](source/m4.png) with this [prompt](source/prompt.txt). The output ID is `exec-1d9be0c1-b906-4c92-a16f-e6e64d4ac530`.

I sampled the sheet at the final size. I corrected the details one pixel at a time. I used the [bare heads](../source/heads.png) to complete the body layer.

The [procedure](../README.md) gives the checks and the palette. The 6 designs took approximately 22 min together through the last pixel correction. This time includes work on the guides. The extra cost was $0.
