# Unit style test: methods × models (Claude CTO, 2026-12-14)

Goal: find how we make ALL units in one style, from layers, at scale. Rules: `docs/design/vision.md`.
Anchor (Yaroslav likes it): the approved recruit (`docs/design/visual/approved/recruit/final/`) — look, animation, density. It may get more detail.
Status: **plan**. Stage 1 starts after Yaroslav sets the cost limit.

## 1. The same task for every candidate

"Recruit base body" from the approved recruit:
1. Views: straight, diagonal (front-left), side (left), back. Canvas 80×80, body 50 px, feet at the same point.
2. Layers: body / head (pig) / helmet / weapon, as separate images that fit together in every view.
3. Stage 2 only: walk, 8 frames, in all views.

## 2. Methods

| # | Method | How | Strong point | Risk |
| --- | --- | --- | --- | --- |
| M1 | 2D layers, pixel AI | PixelLab: inpaint/edit layers and views from the approved recruit | Closest to the anchor look | Views drift; layer fit per frame is manual |
| M2 | 3D mesh → pixel render | Image-to-3D from the recruit (Meshy; Hunyuan3D, Trellis, Tripo via fal) → rig + walk (Meshy auto-rig or Mixamo) → Unity pixel camera at the recruit angle, palette, 1 px outline; each part rendered as its own layer | Perfect consistency, any view, layers and deaths from one model | Can look "3D", not drawn |
| M3 | Voxel | Voxel model at 1 voxel ≈ 1 px (from M2 mesh or built by hand in MagicaVoxel style) → render views | Crisp pixel look, easy to break apart | Small details vanish at phone size (seen in #135/#138) |
| M4 | Image model redraw | GPT image (Astra) and Gemini / Flux (fal) draw view sheets and layer sheets from the recruit → Claude cleans to the grid and palette | Fast, rich detail | Style drift between views and frames |
| M5 | Hybrid: 3D guide + 2D paint | M2 render as the shape guide → PixelLab or an image model repaints it in the recruit style | 3D consistency + drawn look | Two steps, more cost |

## 3. Models

| Role | Candidates |
| --- | --- |
| Agent that runs the method (scripts, prompts, clean-up) | Claude (Opus), Astra (GPT-6.3-Astra) |
| 3D generator | Meshy, Hunyuan3D, Trellis, Tripo (fal) |
| Image generator | PixelLab, GPT image, Gemini image, Flux (fal) |

Not every pair: each method uses its own generators; each method is run by both agents only where the agent work matters (M2, M5).

## 4. Stages and cost

1. **Stage 1 — one still:** the diagonal view + the helmet layer, per method × generator. About 12 candidates. Cheapest test; it shows the look.
2. **Stage 2 — the 2–3 best:** all 4 views + layers + walk.
3. **Stage 3 — the winner:** regular and special forces as layer swaps; check in the game (8-direction catalog).

Cost: subscriptions first (PixelLab, ChatGPT, Claude). Pay-per-use (Meshy, fal) only in stage 1 limits set by Yaroslav. Each run logs the cost.

## 5. How we compare

One sheet per stage: approved recruit | candidates, at 1×, 4× and phone size (0.65 cm). Names hidden (blind pick) first, then shown. Score 1–5:
likeness to the recruit · same style across views · layers fit · readable on the phone · tone (vision.md) · cost · time · ease to scale.
