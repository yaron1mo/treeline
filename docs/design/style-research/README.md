# Stage 0 research: shared result (2026-12-14)

Two models researched M1–M5 independently: Claude Opus 5.5 (`claude-opus-5-5`, raw: `raw/claude-opus-5.5/`) and Astra (`gpt-6.3-astra`, raw: `raw/astra-gpt-6.3/`). No images were made; no paid calls.
Claude (CTO) only compared the files. **The two models agree on the main points, so no debate round was needed.** The small differences are listed for Yaroslav.

## Ranking

| Method | Opus | Astra | Shared conclusion |
| --- | --- | --- | --- |
| M1 2D layers, PixelLab | 1 | 1 | **Best start.** The anchor was made by PixelLab, so likeness is highest. Layers: cut + inpaint, then check that base + helmet = the original, 0 different pixels |
| M5 3D guide + 2D paint | 2 | 2 | **Best challenger.** 3D fixes view, camera and size; the 2D repaint gives the look. Unknown: does the repaint keep the 3D shape |
| M2 3D mesh → pixel render | 3 | 3 | Most coherent and cheapest to scale (Dead Cells), but small details are lost at about 50 px. Good base for M5 and for 3D death bakes |
| M4 image model redraw | 4 | 5 | Good for concepts; weak for exact views and layers (dry run turned the diagonal to the front) |
| M3 voxel | 5 | 4 | Blocky look far from the painted anchor at 40°. Keep voxels for vehicles |

**Where they differ (for Yaroslav):** only the order of M3 and M4 (both at the bottom). No decision is needed now: both stay in the test.

## Facts every stage-1 agent must use

1. **Licences (Opus):** Hunyuan3D open licence does not apply in the EU, UK and South Korea → do not use it. FLUX.1 [dev] outputs are not for commercial use → use Kontext [pro]. Meshy free plan: outputs are CC BY 4.0 and Meshy owns them → OK for a test, not for shipped art. Tripo free plan: Tripo keeps the IP. PixelLab: we own the outputs, but training a model (LoRA) on PixelLab outputs is forbidden.
2. **Anchor data (both):** `diagonal-ready-01.png` has 27 colours; `straight-ready-01.png` has 911 (not quantised) → snap before use. The diagonal feet are at rows 64–67: shift the copy down to row 74, do not change the original.
3. **PixelLab camera (Opus):** "low top-down" ≈ 20°, "high top-down" ≈ 35°; there is no 40°. Use 35°.
4. **PixelLab cost (Opus):** rotate or v3 character at 80×80 = 1 generation; inpaint / edit = 10; Pro character = 10–25.
5. **Layer test (both):** composite(base without helmet + helmet) = the original, 0 different pixels. Check the bare head separately (no holes).
6. **Scale (Opus):** ship flat frames per unit; keep layers as the production source and for deaths.
7. **Estimates for 30 units with walk:** M1 $0 extra (1 000–2 100 PixelLab generations); M2/M5 $30–90; 2–5 weeks. Details in the raw files.
