# Death animations: where the work is (2026-12-16)

Start file for the death work. Read `docs/design/vision.md` (tone, 10 deaths) and `docs/context/decisions.md` first.

## Decisions that apply

- Deaths are the key feature. Heavy, physical, real (Hotline Miami weight). 16+, no red blood: grey-green goo.
- The approved style is M4 (image-model redraw by Astra GPT-6.3, then scripts: pixel grid, shared 48-colour palette, layers, checks). See `docs/design/unit-style-test.md`.
- Yaroslav picked entry **B** (Astra M4) for the sniper headshot in the blind test. He also liked **C** (Opus M1, PixelLab).
- Camera target 50°. The demo infantry stays at its current tilt for now.
- Pixel quality first: integer scale, one pixel grid (scale test in progress: A/B/C).

## In the game now (branch `claude/vision-2026-12-14`)

| What | Where |
| --- | --- |
| Sniper headshot, recruit, straight + diagonal (24 frames, 160 px, 12.5 fps, transparent) | `unity/Assets/Resources/Art/Deaths/recruit_headshot_<view>/` |
| Loader | `UnitSpriteAtlas.Death(name)` (`meta.json`: frame_size, fps, pivot, file) |
| Playback | `BattlefieldUnitLayer.BeginFall` / `UpdateFallPose`: `Visual.Baked`, used when a sniper hits a recruit in the head |
| Other deaths (older, code-driven) | same file: `ApprovedFall`, `MachineGunFall`, `Explosive`, `DeathVariant`, `ThrowPart` debris, goo decals |
| Check scene | `Assets/Scenes/DeathPreview.unity`, `DeathPreviewTools.Capture` (frames to `build/death-preview-frames/`) |

Note: strips wider than 2048 px need `maxTextureSize: 4096` in the `.meta`.

## Art sources

| What | Branch | Path |
| --- | --- | --- |
| Headshot game export (sheets, meta, preview GIFs, README with the beat list) | `codex/attack-infantry-b` | `docs/design/visual/deaths/recruit_headshot/` |
| Stage-1 headshot, all Astra methods (M4 = B) + `impact.py` (staging: helmet 3D arc, rifle, chunks, stain) | `codex/style-test-s1-astra` (also in `codex/attack-infantry-b`) | `docs/design/visual/style-test/astra/` |
| Stage-1 headshot, Opus M1 (= C) | `claude/style-test-s1-opus` | `docs/design/visual/style-test/claude-opus-5.5/M1/death/` |
| Attack infantry: layers (body / weapon / headgear) and loose headgear per unit, walk sheets | `codex/attack-infantry-b` | `docs/design/visual/attack-infantry/<unit>/` |
| Vehicles at 50°: loose parts for destruction (hatch, wheels, junk) | `codex/attack-infantry-b` | `docs/design/visual/attack-vehicles-50/<id>/layers/` |
| Defenders + customisation (items kept through upgrades; deaths must keep them) | `codex/defenders` | `docs/design/visual/defenders/`, `defenders/kit/` |
| 3D guide pipeline (camera, masks, anchors) | `codex/attack-infantry-b` | `tools/art/guide/` |
| Rejected physics prototype (do not repeat: ruler cut, snout stays on the body) | `claude/vision-2026-12-14` | `docs/design/visual/mockups/physics-units/`, `tools/art/physics_units.py` |

## Open

- The other 9 deaths (by weapon, hit place, shell), burning crowd, deaths for regular / special forces / armoured recruit / commander, defender deaths.
- Death strips per view: straight and diagonal now; side if needed.
- Customised defenders: a death must keep the unit's items (helmet, scarf).
