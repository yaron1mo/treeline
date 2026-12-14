# Stage 0 summary — Claude Opus 5.5

Model ID: **`claude-opus-5-5`** (Claude Opus 5.5, Claude Code, branch `claude/style-research-opus`, 2026-12-14).
Research only: no image, mesh or model was generated. Paid calls: none. Free info calls only (PixelLab `search_help` and `get_balance`, Meshy `get_balance`, fal `search_models` and `get_pricing`).

## Ranking for our case (main criterion: coherence between views, layers and units)

| Rank | Method | One-line reason |
| --- | --- | --- |
| 1 | **M1** 2D layers, PixelLab | The anchor was made by PixelLab, so the likeness is highest; `rotate_image` keeps the supplied views exact (1 generation per try at 80×80); a script cut + inpaint gives pixel-exact layers. Weak point: no 40° view value (35° is nearest). |
| 2 | **M5** 3D guide + 2D paint | 3D fixes view, camera and size (the M4 dry-run failure); PixelLab repaint with the anchor gives the look; part masks give exact layers; best base for 30 units, walk and deaths. Unknown: does the repaint keep the guide geometry. |
| 3 | **M2** 3D mesh → pixel render | Best structural coherence and cheapest scaling (Dead Cells, Bloodshed), but studios report lost detail and flicker at ~50 px; use it as the M5 base and for 3D-bake deaths. |
| 4 | **M4** image model redraw | Good for new-unit concepts; weak for exact views and layers (our dry run turned the diagonal to front; research and practitioners report drift); needs grid and palette clean-up. |
| 5 | **M3** voxel | Blocky look far from the painted anchor; 40° needs a custom renderer; animation tools dead or immature; keep voxels for vehicles (already sprite-stacked). |

## Facts that every stage-1 agent must know

1. **Licences.** Hunyuan3D open licence does not apply in the EU, UK and South Korea → do not use it. FLUX.1 [dev] outputs are not for commercial use → use Kontext [pro] only. Our Meshy account is on the **free plan**: Meshy owns the outputs and gives them as CC BY 4.0 → OK for a test, not for shipped art. Tripo free plan: Tripo keeps IP. Gemini API in the EEA/UK: paid services only (fal is paid). PixelLab: we own outputs, but **training any model (LoRA) on PixelLab outputs, including the anchor, is forbidden** without written permission (ToS §1.2).
2. **Anchor data.** `straight-ready-01.png` has 911 colours (not quantized); `diagonal-ready-01.png` has 27; A-clean palette has 31. Snap before use.
3. **PixelLab camera:** `low top-down` ≈ 20°, `high top-down` ≈ 35°, no 40°. v3 rotation needs a straight-on south input; a 3/4 input turns all labels by 45°.
4. **PixelLab prices** (generations): `rotate_image` 80×80 = 1; v3 character with an 80×80 reference = 1; `inpaint_image` / `edit_image` / `create_character_state` = 10; Pro character = 10–25. The stage cap of 100 means at most ~6–8 heavy calls.
5. **Objective layer test:** composite(base without helmet + helmet) must equal the original sprite, 0 different pixels.
6. **Walk for 30 units:** ship flat per-unit frames; keep layers as production source and for deaths. Run-time paper doll over 8 frames × 2 views adds much cost and no visible gain at 0.65 cm.

## Rough totals (30 units with walk)

| Method | Money | PixelLab gen | Time |
| --- | --- | --- | --- |
| M1 | $0 extra | 1 000–2 100 | 3–5 weeks |
| M5 | $30–90 | 900–1 500 | 3–4 weeks |
| M2 | $30–90 | 0–200 | 2–3 weeks (lower likeness) |
| M4 | $30–90 | 100–200 | 3–5 weeks |
| M3 | $30–90 | — | 3–5 weeks |

Overall confidence: **medium**. The ranking of M1 first and M3 last is well supported. The order of M5 vs M2 vs M4 depends on stage-1 measurements that no public source gives (AI repaint drift at 80 px, 40° rotation quality).
