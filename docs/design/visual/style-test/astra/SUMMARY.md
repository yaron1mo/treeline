# Recruit · Stage 1

**For a blind first look, open [review.html](review.html)** in a browser. It works offline and contains the pictures. Switch between A and B, take off the gear or play the five falls together. For phone size, set the bar to 20 mm with a ruler. The two static sheets use the same numbering as the viewer. [A](blind-A.png) · [B](blind-B.png)

## Result after the reveal

**I would take M4 into Stage 2.** Its tusk, ears and small white eyes stay readable under the lowest part of the brim. The shoulder and rifle form a clear diagonal. On landing the body lies flat and the pink snout still reads against the green spill. Its main risk is repeatability. This sheet held both angles, but a second unit could drift.

**M5 is my choice for the second slot.** Its knees buckle, the arms drop and the helmet clears the face. The ready diagonal looks cramped around the boots. I would test M4's painted pair against M5's reusable motion with a second recruit build. If there is a third slot, keep M1 as the closest match to the original.

| Method | Result | Extra cost | Time | Self-score / 5 |
| --- | --- | --- | --- | --- |
| [M1](M1/README.md) · 02 | Closest to the anchor. Strong face. Belt changes on the fall. | $0 · 40 PixelLab | 9 min | 4 |
| [M2](M2/README.md) · 05 | The turn and joints work. The rifle and foot overlap in front. | $0 | 10 min | 3 |
| [M3](M3/README.md) · 01 | Good mass and light. The eyes and nostrils compete for the same cubes. | $0 | 4 min | 3 |
| [M4](M4/README.md) · 04 | Best silhouette, clear gaze and good separation of the loose gear. | $0 · 3 built-in images | 5 min | 5 |
| [M5](M5/README.md) · 03 | Best motion. Needs a cleaner foot and far hand in the ready pose. | $0 · 40 PixelLab | 4 min | 4 |

Times are approximate incremental wall times. M1 includes shared drawing and animation tools. M4 supplied the two sheets for M2. M3 and M5 reuse that sculpt. Some generation ran during other work. Including review, export and checks the session took about 39 minutes.

## Source and cost

Agent `gpt-6.3-astra` in Codex. Eight PixelLab Pro `edit_image` batches at 10 generations each used **80 of 100** subscription generations. Each completed job reported its charge. Three OpenAI built-in `image_gen.imagegen` outputs added $0. **Paid generation spend was $0 of $2.** Fal refused the input upload for lack of account credits. No fal job ran. No Meshy calls. Generator prompts, retrievable IDs and source art are in the method folders. PixelLab does not expose a backend checkpoint. The built-in generator exposes neither its model revision nor its seed. Exact repeats start with the saved images. See the [licence note](../../../../licenses/recruit-style-test.md).

## Checks and rebuilding

- Both looks have front and 45° left views, 80 × 80 RGBA. All 20 bodies measure 52 or 54 pixels including gear. The bottom opaque row is 74. Each stack of body, weapon and helmet rebuilds exactly. The uncovered body is connected and has no hole under the helmet.
- Each A death has 24 ticks at 80 ms, including the opening pose and corpse. Both GIF sizes decode to the same 24 source tiles in `beats.png`. The two sizes are 320 × 320 and 160 × 160. The phone preview assumes 100 physical pixels at 391 ppi for a nominal 50 px figure. Browser zoom and the real screen change this. I tested a phone-width viewport, without a physical phone.
- M2 and M5 have 14 closed GLB meshes each. M3 has 14 VOX objects. Joint data is external. The models are made for these two views and the fall. The underside and back still need work for more angles. No game code or approved asset changed.

Run the commands below from this folder. Use Python 3.11, Pillow 9.5, NumPy 1.24, SciPy 1.10, scikit-image 0.22 and trimesh 5.2.5. The scripts use saved local inputs and make no network calls. The comparison text uses installed Consolas or the fallback font. Rebuild on Windows for the same lettering.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
python layers.py
python impact.py M1
python sheet.py
python carve.py
python bake.py
python collapse.py
python blocks.py
python guide.py
python repaint.py
python proof.py
python review.py
```
