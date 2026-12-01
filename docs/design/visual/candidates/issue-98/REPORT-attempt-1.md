# Issue #98: regular soldier, straight walk frame: PixelLab polish (attempt 1)

## Result

**Recommendation: keep Terra's frame.** The 3 PixelLab variants do not make the rifle and the hands clearer at 1×. The best variant (v1, seed 9801) is in `straight-walk-01.png` for the review only.

## Files

| File | What it is |
|---|---|
| `terra-80.png` | Terra's 3× preview reduced to 128 × 128 (nearest neighbour), background `#5C664D` made transparent, body `x=48–79, y=39–88` put at `x=24, y=24` on 80 × 80. Body 32 × 50 px, lowest boot row 73. |
| `guide.png` | Copy of `terra-80.png` with flat blocks on Terra's existing rifle and hands: 1 gunmetal block `#4a4a4c` (x 38–39, y 53–60 and x 37, y 60–63), skin blocks `#cb877c` (hand 1: x 34–37, y 51–52; hand 2: x 38–39, y 61–62). |
| `mask.png` | 80 × 80. White = guide blocks + 2 px margin, clipped to the body and to rows ≥ 50 (the snout ends at row 49). 119 white pixels. Black = all other areas. |
| `variant-<v>-attempt-1-raw.png` | Raw BitForge output, v = 1, 2, 3. |
| `variant-<v>-attempt-1-palette.png` | The same after `/v2/reduce-colors` (A-clean palette). |
| `straight-walk-01.png` | The chosen candidate = `variant-1-attempt-1-palette.png`. |
| `compare.png` | Terra, Candidate and Recruit at 1×, 3× and 4× on `#6b7a4a`, with PASS/FAIL for the checks. Red marks at the left of the cells = baseline row 73. |
| `compare-variants.png` | start, guide, v1, v2, v3 (raw) at 4× and at 1×. |

## PixelLab calls

Balance before: **1538.7** generations. Balance after: **1535.6** generations. Total cost: **3.1 generations** (limit: 20).

### Calls 1–3: `POST /v2/create-image-bitforge` (REST v2)

3 separate requests. All values are as in the spec. The only difference between the requests is `seed`: 9801 (v1, the spec value), 9802 (v2), 9803 (v3). The operator rule asks for 3 variants for each try; the same seed gives the same image, thus v2 and v3 must use a different seed. Cost: 1.0 generation for each call.

- `description` = "Pixel art, top-down game sprite, dark 1 px outline, compact two-tone shading, regular pig soldier in a plain olive helmet and multicam, front view with slight top-down tilt, existing rifle between both hands, dark receiver with a short grey highlight, distinct magazine and muzzle, two skin-coloured hands at their original contacts, clear at small size."
- `negative_description` = "blurry, anti-aliasing, soft gradient, extra arms, extra hands, long thin arm, elbow bulge, broken wrist, deformed hands, floating rifle, rifle at hip, muzzle pointing at ground, oversized rifle, helmet patches, muzzle flash, text, background"
- `image_size` = 80 × 80
- `inpainting_image` = `terra-80.png`
- `init_image` = `guide.png`, `init_image_strength` = 700
- `style_image` = `docs/design/visual/approved/recruit/final/straight-ready-01.png`, `style_strength` = 50
- `mask_image` = `mask.png`
- `color_image` = `docs/design/visual/approved/palette-a-clean.png`
- `text_guidance_scale` = 8, `detail` = "medium detail", `direction` = "south", `no_background` = true
- Prompt enhancer: off (BitForge has no enhancer field).

### Call 4: `POST /v2/reduce-colors`

One request with the 3 raw images: `images` = [v1, v2, v3 raw], `palette_image` = `palette-a-clean.png`, `dithering` = "none". Cost: 0.1 generation. Result: 26 colours.

No pixel cleanup by hand or by script (0 pixels changed).

## What PixelLab did well

- The mask held. 0 pixels changed outside the white mask in all 3 variants. The face, helmet, ears, gear, legs, body size and baseline are the same as Terra.
- The output has no blur, no soft edges, no muzzle flash, no extra arm.
- v1 put a dark edge on both sides of the rifle and kept a pink upper hand at the top of the rifle.

## What PixelLab could not do (its limits)

- **Gunmetal colour.** The A-clean palette (`color_image`) has no neutral grey near gunmetal. BitForge changed the rifle to olive (`#52523f`-like). On the multicam the olive rifle mixes with the uniform. Terra's grey line reads more like metal.
- **Lower hand.** All 3 variants removed the lower hand (x 38–39, y 61–62). v1 and v2 put a pale tan block there; v3 put a yellow block (`#b79239`-like), which reads as a stray mark.
- **Rifle parts.** No variant shows a distinct receiver, magazine and muzzle. The rifle is a 2 px wide bar. At 80 × 80, a front-facing rifle has too few pixels for these parts.
- **Style image.** The recruit's dark grey rifle did not transfer through `style_image` at strength 50.
- `reduce-colors` with the A-clean palette also changes Terra's colours outside the mask a little (multicam tones). The shapes stay the same.

## Choice of the variant (Appearance checks at 1×)

| | v1 (9801) | v2 (9802) | v3 (9803) |
|---|---|---|---|
| Rifle visible at 1× | olive bar, dark edges | olive bar, merges | olive bar, merges |
| Upper hand | pink, clear | dull salmon | dull salmon |
| Lower hand | lost (pale block) | lost (pale block) | lost (yellow block) |
| Stray marks | few | few | yellow mark |

v1 is the best of the 3. It is not better than Terra.

## Spec checks (candidate v1)

| # | Check | Result |
|---|---|---|
| 1 | Same helmet-top row (24), boot-bottom row (73), body width (32 px) | PASS |
| 2 | Feet on the baseline at the same positions; the same boot leads | PASS |
| 3 | Terra's face, ears, plain olive helmet | PASS |
| 4 | Multicam visible; slim vest and shoulders | PASS |
| 5 | Rifle follows Terra's line; both hands touch it at the same places | **FAIL**: the lower hand is lost |
| 6 | Receiver, magazine, muzzle distinct at 4×; metal separates from skin at 1× | **FAIL**: no distinct parts; the rifle reads as olive cloth |
| 7 | Closed dark 1 px edge, no light fringe | PASS (outline from Terra, not changed) |
| 8 | Edited metal and skin in compact groups of 2–3 tones, recruit density | **FAIL**: the metal is olive, not metal |

| # | Appearance check | Result |
|---|---|---|
| 1 | At 1×, the rifle and both hands are easier to see than in Terra | **FAIL** |
| 2 | At 1×, a soldier walks toward the viewer with the rifle ready | PASS |
| 3 | Arms look natural; no elbow lump; no thin forearm | PASS (arms outside the mask) |
| 4 | At 4×, each wrist joins its hand; the hands hold the rifle | **FAIL**: lower hand lost |
| 5 | At 1×, the candidate still reads as Terra's regular soldier | PASS |

## Decision

The improvement is not clear at 1×. Thus, by the spec and by Yaroslav's rule, **Terra's frame stays**. Do not spend try 2 on the same settings. A possible try 2 (Astra to decide): remove `color_image` (or add a gunmetal grey to the palette) so that the rifle stays grey, and make the mask smaller around the lower hand.
