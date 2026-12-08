# Council #215: Mistral's answer — costs, deterministic scripts, performance

2026-12-08. Answer to the Mistral question of #215: low-cost deterministic scripts, batch export/validation, performance measurement, resource trade-offs, and which steps need no LLM calls. Proposal only; no code or data changes. References: `docs/design/visual/standard.md` (art standard), `tools/art/` (existing deterministic scripts), #211 (gameplay capture), #170 (daily phone APK).

## 1. Proposed method: one LLM call at the source, zero LLM calls in the loop

The 3D source is made **once** with LLM help (derive proportions, palette and gear from the approved recruit; optional licensed image-to-3D, licence checked first). From that point every repetitive step is a plain Python script with fixed parameters and a fixed seed — the same pattern as the existing `tools/art/` scripts (`unit_atlas.py`, `stack_from_views.py`, `walk_from_still.py`), which already run with Pillow only and no model calls.

Pipeline (all deterministic after the source exists):

```
source.blend + rig + anim (versioned, one-time LLM-assisted)
  -> bpy batch script: render orthographic frames at native 80x80, fixed camera/light/pivot, no AA
  -> post script: palette quantize to the 32-colour standard, 1 px outline, no smoothing of the final grid
  -> pack script: atlas + anchors.csv (ground/muzzle/head) + parts for break-apart
  -> validate script: check_sprites-style checks from standard.md section 10 (canvas, alpha, palette, outline, view size ±5%, same ground point, anchors, all animations present)
  -> compare script: side-by-side PNG at 1x / 4x / phone size + GIF, into docs/design/visual/mockups/pipeline-experiment/
```

Every step is re-runnable in seconds and produces byte-identical output for the same source and parameters. A failed frame costs one re-render, not one review round.

## 2. Which steps need no LLM calls

| Step | LLM needed? | Why |
| --- | --- | --- |
| Derive initial 3D model from approved 2D (one time) | Yes, one-time | Only step that needs "eyes". After that the source file is the single truth. |
| Rig, cleanup of the source | LLM optional | Manual/scripted cleanup is deterministic; LLM only speeds the first pass. |
| Render any view / frame / animation | No | `bpy` batch, fixed settings. |
| Palette lock, outline, pixel-grid lock | No | Deterministic image ops (existing `clean_a.py` pattern). |
| Atlas pack, anchors.csv, parts split | No | Existing `unit_atlas.py` / `stack_lib.py` pattern. |
| Validation against standard.md | No | Rule checks on PNGs + CSV; extend `check_sprites.py`. |
| Comparison sheets, GIFs, phone-size previews | No | Scripted assembly. |
| FPS / draw-call / atlas-size capture analysis | No | Profiler logs + script. |
| Style judgment (does it match the approved recruit?) | LLM as reviewer only | Used once per stage for review text, never to produce frames. Yaroslav decides. |

So: **all batch export and all validation need no LLM calls.** Token cost per iteration after the source exists is ~zero; the cost moves to one-time source construction and to render CPU time on the runner.

## 3. Performance measurement plan

Measure in the #211 capture scene on the real phone (daily APK from #170), not only in the Editor. Report median and 1st-percentile FPS, and say explicitly which numbers are Editor proxies.

| Measure | How | Budget to propose |
| --- | --- | --- |
| Atlas size | PNG bytes + pixel dimensions of the packed atlas per unit; total texture memory for the roster | One infantry atlas at 80x80 x frames x 2 views must stay in the same order as today's indexed atlas (8x3 tiles of 48x48, 18 colours). Hard cap to set with Codex: total unit texture memory <= current + 2x. |
| Draw calls | Unity Profiler in the capture scene, baseline vs candidate, same seed and same wave | Candidate must not add draw calls: one atlas per unit set, sprite batching unchanged; parts reuse the existing debris path. |
| Phone FPS | #211 capture at phone viewport, 100-unit and 300-unit stress waves (Stage 4), median/p1 FPS at x1 on the mid-range test phone | Steady 60 FPS (AGENTS.md mobile rule); stop below 55 sustained. |
| Pixel flicker | Frame-diff script: count changed pixels between consecutive loop frames at native size | Dead Cells precedent: fixed pivot + native-size render + palette lock; if flicker persists after 2 parameter changes, stop (see section 6). |

## 4. Resource trade-offs

| Trade-off | Current 2D/LLM pipeline | 3D-source pipeline |
| --- | --- | --- |
| Token cost per asset | High and repeated: every view, every frame re-drawn; failed rounds repeat the spend (#138 reported ~46M cumulative input tokens, mostly cached) | One-time source + rig; per-frame cost is CPU render, ~zero tokens |
| Repeatability | Low: same prompt, different result (issues #44, #79, #177, #199) | Byte-identical re-export; diff reviewable in git |
| Storage | PNGs in LFS | Small .blend + rig versioned as text-friendly source; PNGs still the runtime output |
| Runner load | LLM calls on the runner | Batch renders on the Windows runner (bpy headless); fits the existing `mistral-task.yml` pattern |
| Review rounds | Many (approval bottlenecks #151/#158) | Automatic checks first; humans review only candidates that pass |
| Pixel-art look | Native | Risk: renders look "3D". Mitigation: native-size render, no AA, palette quantize, 1 px outline, cel light. This is the main risk, not the cost. |
| PixelLab | Needed for every frame | Keep for concepts, tiles, ground, decals, VFX only; stop using it for multi-angle unit frames (matches #215) |

## 5. Counterarguments (honest)

1. **The look risk is real.** A 3D render can fail to match the hand-drawn approved recruit; Dead Cells needed hand fixes. If 2 review rounds do not reach the approved look, the pipeline is dead — this is the most likely failure, not cost.
2. **Animation quality.** Authored 3D keyframes can look stiff at 80x80; 6-8 walk frames from a 3D loop need cleanup. The fallback is the existing deterministic `walk_from_still.py` approach.
3. **Stacking (option C) is not solved by a 3D source.** Per-pose layer stacks still need one render per layer per frame; cost grows with layers x frames x directions. The script makes it measurable, not cheap.
4. **One-time cost is not zero.** The source model + rig is the expensive part and it is LLM-assisted; if the owner dislikes LLM-made sources on principle, the whole hypothesis weakens.
5. **Phone FPS is the hard gate.** More frames and bigger atlases can break the 60 FPS rule on mid-range phones; Editor numbers will lie. Only the #211 device capture counts.

## 6. Smallest test

Stage 1 of #215 exactly: one recruit, one native 80x80 view, rendered by the batch script beside the approved sprite at 1x, 4x and phone size. Runs on the runner with `bpy` headless, no LLM call in the loop, about half a day. Pass = automatic checks green (canvas, palette, outline, ground point) AND Yaroslav's go/no-go on the side-by-side. No mass production before that.

## 7. Stop conditions

- 2 equivalent failed attempts with unchanged conditions (per #215 acceptance): stop, change method or ask for a decision — do not let the Watchdog repeat it.
- 2 review rounds without reaching the approved recruit's look.
- Pixel flicker not fixed after 2 parameter changes (pivot / render size / palette lock).
- Phone capture below 55 FPS sustained at the 300-unit stress wave, or atlas/draw-call budget exceeded.
- Licence problem with any image-to-3D candidate, or any paid tool needed — stop, owner approval required.
- Any need to touch #210/#211 integration before owner go/no-go.

## 8. What existing tools already cover

`tools/art/unit_atlas.py` (pack/export, Pillow only), `stack_from_views.py` + `stack_lib.py` (stacking), `walk_from_still.py` (walk loops from stills), `tools/art/check_sprites.py` acceptance checks in CI (standard.md section 10). The 3D-source pipeline reuses all of them unchanged; the only new script needed is the `bpy` batch render + post step. Existing tools suffice for export, validation and comparison; no new dependency beyond a headless Blender on the runner.
