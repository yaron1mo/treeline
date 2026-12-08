# Council #215 — synthesis for Yaroslav (Claude, CTO, 2026-12-08)

Inputs: CTO position (issue comment), Mistral Large 4 (#217, PR #219), CDO answer (`astra-215.md`, written by Claude as a stand-in for Astra), Yaroslav's decisions in #215. Runner consultation: `codex-215.md`. PR #220 reports the separate Stage 1 experiment. Proposal only; nothing below is approved beyond Stage 1.

## Agreed by all
| Topic | Position |
|---|---|
| One 3D source per unit | Yes. It fixes the root cause of #177, #199, PR #207: views that do not match and every frame redrawn by an image model. |
| Infantry | Pre-rendered pixel frames (B) from the source. |
| Vehicles, drones | Stacked slices (C) from the same source; test in Stage 3. |
| Infantry stacking | Not now: limbs multiply layers × frames × directions. Revisit only if B fails. |
| Voxel conversion (D) | No. #135/#138 showed tiny details vanish at phone size. |
| LLM use | Once, to build the source. Render, palette lock, outline, atlas, checks and compare sheets are plain scripts: no LLM call per frame. |
| PixelLab | Keep for concepts, ground, tiles, decals, VFX, local cleanup. Stop for multi-angle unit frames. |
| Biggest risk | The look, not the cost: a render can read as "3D", not as the approved recruit. |
| Stop rules | 2 failed review rounds; 2 equivalent failed attempts; pixel flicker not fixed after 2 parameter changes; phone below 55 FPS at 300 units; any licence problem or paid tool. |

## How one source drives both outputs
```
Blender source (.blend: modular parts + rig + actions)
 ├─ B: orthographic camera at the game tilt → 80×80 render, no anti-aliasing
 │      → palette quantize (A-clean, 32 colours) → 1 px outline → atlas + anchors.csv
 │      → death parts = the same mesh parts rendered alone (standard §8)
 └─ C: voxelize the same mesh → horizontal slices → palette → layer sheet
        (hull and turret as separate stacks)
 both → proposed validation scripts → compare sheet (approved | B | C) → GIF
```
Tools: Blender or a compatible `bpy` environment, Pillow, and existing `tools/art/` scripts. The default Python on this runner cannot import `bpy`. See `codex-215.md` for the checks and limits. Check each dependency and its licence before reuse. No new paid tool.

## Where the inputs differ, and my position
| Point | Mistral | CDO (stand-in) | Claude |
|---|---|---|---|
| Pass test for the look | automatic checks + owner go/no-go | add a blind pick: shuffled approved vs render | Add the blind pick. It is cheap and catches "looks 3D" before Yaroslav sees it. |
| Fallback if 3D motion looks stiff | `walk_from_still.py` | — | Agree: keep the current 2D walk as the control and fallback. |
| Phone FPS | only the device capture counts | crowd of 100 must read | Both. Editor numbers are labelled proxies. |

## Undead skeleton defenders (decision 3)
CDO proposal in `astra-215.md` §6: modern gear stays, the face becomes a bone-white skull (2 dark eye holes), bone hands on the weapon, no ribs, no flesh, no glow; death = collapse into a pile of gear, helmet rolls off. My view: good for readability and 16+. **Build it from the 3D source** (swap the head and hands meshes), not as a PixelLab redraw of #186. This proposes a second test of the pipeline. Its cost is not measured.

## Staged plan (each stage needs Yaroslav's go)
| Stage | Content | Issue | Effort |
|---|---|---|---|
| 1 | One recruit, one 80×80 view, beside the approved sprite at 1×, 4×, phone size; confirm the 60° tilt definition | #216 (running) | ~½ day |
| 1b | Same source, skeleton defender head + hands, one still | new, after Stage 1 go | ~2 h |
| 2 | Idle, walk loop, 2 pig deaths (fall, explosive), 1 defender collapse; GIFs | new | 1–2 days |
| 3 | One old tank: hull + turret stacks from the source vs current procedural stacking | new | 1 day |
| 4 | Unity preview, then phone battle capture vs baseline, 100/300 units | new, Unity, for Codex | 1–2 days |

#210 and #211 are not touched until a candidate passes Stage 4.

## Decisions for Yaroslav
1. Accept this plan (stages 1–4, each with its own go/no-go)?
2. Skeleton defenders: build them from the 3D source as Stage 1b (recommended), or redraw #186 now?
3. Skull also as a symbol on gear (patch, helmet sticker): yes or no?
