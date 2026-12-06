# Issue #159 — recruit gore parts, straight view — report, attempt 1

Result: **candidate with faults. Not ready for approval.** 26 parts are on the sheet. Some parts pass. The upper body with rifle, the loose rifle and the destroyed head fail. Try 2 must redo them (see "Next try").

## Files

All files are in `docs/design/visual/candidates/issue-159/`.

| File | Content |
|---|---|
| `guide.png` | 256 × 256 guide. Top strip: approved `straight-ready-01` (x 0) and `a-clean/straight-walk-01` (x 80). Below: 6 × 5 cells of 42 × 35 px (start x 2, y 80), 26 parts in output order, last 4 cells empty. |
| `mask.png` | 256 × 256 mask. White = new surface and cut edge plus 2 px. Black = approved surfaces, top strip, empty cells, cell borders (1 px). |
| `variant-1/2/3-attempt-1-raw.png` | Raw PixelLab outputs, seeds 15901, 15902, 15903. |
| `selected-parts-sheet.png` | Variant 3 without the top strip (256 × 176). |
| `parts-palette.png` | The 21 swatches of the spec. |
| `selected-parts-sheet-palette.png` | PixelLab `reduce-colors` output (21 colours). |
| `straight-<name>.png` | 26 parts, native size, RGBA, cropped to the part plus 1 px. |
| `compare.png` | Spec layout at 1× and 4× (approved recruit, assembled recruit, crown/sole/ground-point marks, 26 labelled parts on a checker, 3 wounds on copies of the approved vest). Below: start \| guide \| v1 \| v2 \| v3 at 1× and 4×. |
| `scripts/` | The scripts for the guide, the calls, the palette call and the export. |

## How I made the guide

1. Helmet, whole head, upper body with rifle, lower body: I copied the approved pixels of `straight-ready-01.png` at 1×. I removed the pixels that the cut changes (ears under the helmet, the body under the head, the head over the body). I put flat colour blocks in their place: helmet olive for the hidden helmet sides, grey-green for the neck and the torn edges, bone colour for the bone stubs. The mask covers only these changed areas plus 2 px.
2. All other parts: rough flat colour blocks only (no shading, no detail). I followed the silhouettes of draft B: jaw arc, neck stump with bone, bent arms with hand and torn shoulder, leg with boot, side-view rifle, 8 chunks in the order of B, 3 splats, rib cage with open gaps, leg bone, 3 holes. The mask covers each block plus 2 px.
3. Colours of the blocks: the spec swatches (outline `#262017`, uniform `#78654A #8A6D4C #5B443A #4E352C`, skin `#F58985 #CB877C #AB584A`, goo `#78816F #555E50`, bone `#D6D1A2`). Rifle blocks: `#625F5F #827666 #383125` (sampled from the approved rifle). Helmet blocks: `#5F5A42 #444132` (sampled from the approved helmet).

I did not draw final pixels. PixelLab drew all pixels inside the mask.

## PixelLab calls

Balance before: **1460.8** generations. Balance after: **1430.7** generations. Cost: **30.1** generations (budget 70, planned maximum 60.2).

| # | Tool | Seed | Input | Cost | Job |
|---|---|---|---|---|---|
| 1 | `POST /v2/inpaint-v3` | 15901 | `inpainting_image` = `guide.png`, `mask_image` = `mask.png`, both 256 × 256 | 10 | 60136980-66a0-4027-b393-14ea251d19ed |
| 2 | `POST /v2/inpaint-v3` | 15902 | same | 10 | 1202d5c9-0d19-4ddc-86b9-3d8120770970 |
| 3 | `POST /v2/inpaint-v3` | 15903 | same | 10 | d01fc3bd-5285-414b-a422-4242ee113411 |
| 4 | `POST /v2/reduce-colors` | — | `images` = `selected-parts-sheet.png`, `palette_image` = `parts-palette.png`, `dithering` = `none` | 0.1 | — |

Other fields of calls 1–3, as in the spec: `no_background: true`, `crop_to_mask: true`. The spec marks `init_image_strength` and `negative_description` as "unsupported". The endpoint has no such fields, so I did not send them. All values of the spec were valid for the endpoint.

Exact `description` of calls 1–3 (unchanged from the spec):

> Pixel art, separate zombie pig recruit parts, 1 px dark outlines, two-tone shading, straight front view, slight top-down tilt. Finish each marked shape in place. Match the recruit above: pink skin, olive cloth, shoulder-held rifle. Show torn grey-green fibres, pale bones, open rib gaps and flat goo splats. Keep each silhouette clear at game size.

## Selection

I compared the 3 variants part by part at 1×, then at 4×, with the Appearance checks.

| Variant | Good | Bad |
|---|---|---|
| v1 (15901) | Grey rifle reads as a gun. No bright red. | Upper body is a pink flesh mass (not the same soldier). Helmet has a hairy fringe. Chunk-01 and chunk-04 are pink torn flesh. |
| v2 (15902) | Rifle is the clearest (AK-type). Many small parts stay like the guide. | Upper body is pink with **red blood**. Rifle has brown wood (like B's rifle, forbidden). Wound-02 is empty. |
| v3 (15903) | Best helmet (clean rim, torn grey-green edge). Upper body stays olive cloth. Lower body and arms show bones and torn edges (closest to B). | Rifle reads as a shotgun. Red in splat-02, splat-03 and leg bone. Wounds 02–03 are pink/brown blobs. |

**Selected: v3.** It passes Appearance checks 1 (helmet, rib cage) and 5 (damage of B) better than v1 and v2, and its body is not pink. The palette call removed the bright red of v3 (the palette has no red). A dark skin-shadow colour (`#7B3F36`) stays in the core of the leg bone.

Hand cleanup: **0 px**. I did not change pixels by hand or by script. The export only crops each cell.

## What PixelLab did well

1. It kept all black-mask areas the same: the top strip and the approved helmet crown and face are unchanged.
2. It finished the helmet sides and rim well. The loose helmet reads as a helmet at 1×.
3. It added bone stubs and torn edges to the arms, the leg and the lower body. These read as damage at 4×.
4. It kept the assembled crown on row 20 and the soles on row 73.

## What PixelLab could not do (limits)

1. **Small cells on a large canvas.** On a 256 × 256 sheet with 26 small cells, PixelLab changes the small cells only a little (v2 left most of them as flat blocks) or changes them in a random direction (v3 turned chunk-01 into a fur pile).
2. **Thin lines become objects.** The torn line at the bottom of the upper body became a long horizontal stick in all 3 variants. This stick breaks the assembled recruit.
3. **No negative field.** inpaint-v3 has no negative description. Without it, PixelLab added red blood (v2, v3) and pink torn flesh (v1), although the prompt asks for grey-green.
4. **Weapon identity.** PixelLab did not keep the approved rifle. It drew an AK with wood (v2) or a shotgun (v3). The flat rifle blocks did not hold the shape.
5. **Colour count.** Raw outputs have 3 400–3 900 colours. The palette call is necessary.
6. **Jaw.** No variant drew a clear jaw with a neck. v3 drew an open pink mouth with teeth.

## Checks (on `compare.png`)

| # | Check | Result | Note |
|---|---|---|---|
| 1 | 26 named parts, 2 arms, 1 leg, 1 rifle | PASS | |
| 2 | 8 chunks follow B left to right; 3 splats and 3 wounds separate | FAIL | Splats and wounds are separate. Chunk-01 (B: goo flesh) is now olive fur; chunk-08 is pink-brown. |
| 3 | Head has snout and ears; destroyed head shows jaw and neck; stump has no jaw | FAIL | Head: pass. Stump: no jaw, pass, but reads as a fur pile. Destroyed head: open mouth, no clear neck. |
| 4 | Crown and soles on the same rows; same ground point | PASS | Both recruits: rows 20–73, ground point x 40. |
| 5 | Helmet fits the head; upper and lower body meet without gap or second belt | FAIL | Helmet: 37 px wide, fits. A horizontal stick crosses the waist. |
| 6 | Skin = recruit pink; uniform = A-clean; goo and bone distinct | PASS | All parts use the 21 spec swatches only. |
| 7 | 1 px dark edge at 4×; no red or yellow fringe | FAIL | No semi-transparent pixels, no yellow fringe. Splats and wounds 02–03 have no dark edge. Leg bone has a red-brown core. |
| 8 | Wounds on the vest without tile background or copied cloth | PASS | Wounds are transparent overlays. But wounds 02–03 do not read as holes. |

### Appearance checks (1× first, then 4×)

| # | Check | 1× | 4× | Note |
|---|---|---|---|---|
| 1 | Helmet, jaw, rib cage, leg bone recognisable | FAIL | FAIL | Helmet, rib cage, leg bone: pass. Jaw: fail. |
| 2 | Assembled recruit = same soldier; shoulders natural; sleeve to hand without bulge | FAIL | FAIL | Face and helmet: same. The stick at the waist and lumpy shoulders break it. |
| 3 | Ready pose reads; stock at right shoulder; barrel forward and slightly down | FAIL | FAIL | The held rifle is not clear. The stick reads as a second weapon. |
| 4 | Loose rifle = same weapon (stock, receiver, magazine, muzzle) | FAIL | FAIL | Reads as a shotgun; no magazine. |
| 5 | B's damage survives; torn edges break the silhouette; fibres attach; rib gaps open | FAIL | PASS | At 4×: bones on lower body, arms, leg; rib gaps open. At 1× the fibres are too small to see. |

## Next try (try 2, seeds 15904–15906)

1. Protect the parts that passed: helmet, head, arms, leg, lower body, rib cage, chunks 02–07, splats, wound-01.
2. Upper body: remove the torn line at the waist from the guide. Keep the approved rifle and hands black in the mask. Mask only the neck and the shoulders.
3. Loose rifle: copy the approved rifle colours and draw a clearer magazine block, or ask Astra to use an edit-from-reference call with the approved frame.
4. Destroyed head, neck stump, chunk-01, chunk-08, wounds 02–03, leg bone: redraw the guide blocks larger and clearer.
5. Astra: red blood comes back without a negative field. Please decide if a REST `inpaint` (non-Pro, has `negative_description`) is acceptable for try 2.
