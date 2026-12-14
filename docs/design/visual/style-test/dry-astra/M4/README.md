# M4 dry run: diagonal recruit

## Approach

I used the built-in image generator to redraw the approved diagonal recruit. I asked for the same pig head, helmet, muted colours, dark outline, and a transparent background. I then cropped the generated sprite, removed low-alpha noise, and placed it on an 80 x 80 canvas. The body is 50 px high and its feet meet row 74.

This is one diagonal still only. It does not prove that the style will stay consistent across other views or layers.

## Research

One web search found guidance to use one sprite grid, a limited palette, and nearest-neighbour scaling. This matches the cleanup used here. Source: [How to Keep a Consistent Pixel Art Style](https://spritelab.dev/guides/consistent-pixel-art-style).

## Tools and cost

- Built-in image generation: available in this session; no separate login or per-call dollar price was shown. One generation was used.
- Meshy: connected; free plan. Account and credit checks only; no generation.
- fal: connected; it reports no free models. No generation.
- PixelLab: no connector was available in this session.
- Paid generation calls: 0. No dollars spent.

## Result

- `diagonal.png`: 80 x 80 transparent sprite.
- `compare.png`: approved sprite on the left and redraw on the right, shown at 1x and 4x with nearest-neighbour scaling.

The redraw is a pipeline proof, not a final art approval. The image model made the head and helmet much larger than the approved recruit. The crop and scale meet the canvas rules but cannot correct that proportion drift.

## Time

About 5 minutes from tool checks to files.
