# Unit style test: methods × models (v2, Yaroslav, 2026-12-14)

Goal: find how we make ALL units in one style, from layers, at scale. Rules: `docs/design/vision.md`.
Problem: in 3–4 weeks we have no coherent pixel art even for the base units (recruit, regular, special forces).
**Main criterion: coherence of style** — between views, between layers, and between units.
Anchor (Yaroslav likes it): the approved recruit (`docs/design/visual/approved/recruit/final/`) — look, animation, density. More detail is welcome; a different style is not.

## 0. This is a competition between models

The AI models compete: same task, same rules, same budget, same time. Yaroslav judges the results blind (names hidden). The winner (method + model) makes the unit art.
Contestants: Claude Opus 5.5 (Claude Code) and Astra GPT-6.3 (Codex). Others may join later on the same brief.
A dry run with small models (GPT-6-Luna, Claude Haiku) checked the pipeline on 2026-12-14 (tools, logins, output, push). Its images do not compete.

## 1. Methods

| # | Method | Short description |
| --- | --- | --- |
| M1 | 2D layers, pixel AI | PixelLab inpaint/edit of layers and views from the approved recruit |
| M2 | 3D mesh → pixel render | Image-to-3D from the recruit → rig → render at the game camera, palette, 1 px outline; each part is a layer |
| M3 | Voxel | Voxel model at about 1 voxel = 1 px → render the views |
| M4 | Image model redraw | An image model draws view and layer sheets from the recruit → clean-up to the grid and palette |
| M5 | Hybrid: 3D guide + 2D paint | A 3D render gives the shape; PixelLab or an image model repaints it in the recruit style |

## 2. Stages

### Stage 0 — research (before any generation)
1. Claude Opus 5.5 and Astra GPT-6.3 each research EVERY method M1–M5 **independently**: how professionals do it (articles, talks, open-source projects, tools), the best approach for our quality, risks, cost and time estimate. With links.
2. Compare: if the two conclusions for a method agree, we record them. If not: debate. Each model answers the arguments of the other (maximum 2 rounds). Then one shared conclusion, or 2 options with pros and cons for Yaroslav.
3. Output: one file per method, `docs/design/style-research/M<N>.md`: summary, recommended approach, tools, risks, where the models did not agree. Raw answers: `docs/design/style-research/raw/<model>/M<N>.md`.
4. The agents of stage 1 use these files as the base. They do not repeat the research.

### Stage 1 — recruit, 2 views + helmet layer
Per method × model: the recruit in **2 views: diagonal (front-left) and side (left)**, plus the **helmet as a separate layer** for both views. Two views show drift between views at once (the dry run of M4 gave an almost front pose instead of the diagonal).

### Stage 2 — second unit from the same base
The 2–3 best results of stage 1 add the **regular** from the same base (layer swap: smooth olive helmet, slimmer gear). "Same style between units" is a separate score.

### Stage 3 — winner
All views, walk animation, special forces; check in the game (8-direction catalog).

## 3. Fixed technical rules

1. **Canvas and size:** 80×80 px, body about 50 px, feet at row 74, transparent background. Same pixel size in all views.
2. **Camera:** the same as the anchor, about 40° above the ground (see `art-pipeline.md` §2). **For 3D methods (M2, M3, M5) set the camera to about 40°.** 60° shows only the helmet (#216, #222, #223).
3. **Views:** diagonal = body turned 45° to the viewer's left, as `diagonal-ready-01.png`. Side = body faces left (90°). Light from the top-left. 1 px dark outline.
4. **Pose:** the ready pose of the anchor (rifle at the shoulder, forward and a little down, both hands).
5. **Palette:** not fixed (Yaroslav, 2026-12-14). Each agent chooses the palette that it thinks fits the tone and the vision (`vision.md`: serious war + satire, steppe, more colour than now). Write the palette and the reason in the README.
6. **A result that breaks rules 1–4 does not count** (wrong view, size or pose), even if it looks good.
7. For 3D and voxel methods also deliver the model (file + screenshot): it shows how easy other views and animations are.

## 4. Rules for every agent

1. Research first (stage 0 files), then choose the best approach for final quality.
2. You choose the tools. Free tools first. Paid: only Meshy and fal, $10 total per stage ($5 per agent). PixelLab: at most 100 generations per agent per stage (subscription). Log every paid call and its cost.
3. Do not do it yourself if a tool does it better. Never build a body from simple shapes in code (#216, #222, #223). If a method cannot reach the anchor quality, explain why and skip it.
4. Do not change approved files or game code. **Result branches start from `main`**, not from a feature branch, so they hold no extra Unity code.
5. Output: `docs/design/visual/style-test/<agent>/<method>/` with the view and layer PNGs, `compare.png` (anchor | result, 1× and 4×, and phone size 0.65 cm), `README.md`.
6. **Each README names the exact model ID** of the agent and of every generator (for #225 this was never found).
7. Time limit per agent and stage: **4 hours**. If there is no new file or commit for 45 minutes, the run is stopped and what exists is scored.
8. Save prompts, seeds and scripts, so the winner can repeat the result for 30 more units.

## 5. How we compare (Yaroslav, 2026-12-14)

1. **Yaroslav judges, with Claude.** First pass: Yaroslav looks at each result and says yes or no by taste. If he does not like the picture, no score saves it. No pre-filter by another model.
2. Second pass, only for the results he likes: a detailed look with the criteria: coherence between views · between layers · between units · likeness to the anchor · readable on the phone (0.65 cm) · tone · cost · time · ease to scale.
3. One sheet per stage: anchor | results, at 1×, 4× and phone size. Names hidden first, then shown.

## 6. Debate rules (stage 0)

The two models organise the debate themselves: each reads the other's raw files and answers the arguments (maximum 2 rounds). Claude (CTO) only moves the files between them and does not judge. Where they agree, the shared file records it. **Where they do not agree, Yaroslav decides** from the 2 options with pros and cons.

## 7. Defaults (CTO, no objection from Yaroslav)

1. The side view has no approved anchor: it is judged against the same agent's diagonal (same size, detail, palette).
2. A result whose tool licence does not allow a commercial mobile game (or blocks some regions) does not count.
