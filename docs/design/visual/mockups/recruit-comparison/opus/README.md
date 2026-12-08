# Recruit — Opus candidate (#222, study for #215)

Isolated review candidate. Not approved art, not for production, no merge into the game.
References (unchanged, read only): `docs/design/visual/approved/recruit/final/straight-ready-01.png` and `diagonal-ready-01.png` on `codex/playable-steppe-patch-integration`.

| File | What |
| --- | --- |
| `model.blend` | Editable model, Blender 4.2 LTS. 41 meshes, armature `Recruit_Rig` (10 bones), action `Idle`, camera, lights. No external files (all textures are procedural node trees). |
| `front.png`, `mid.png`, `diagonal.png` | 80×80 transparent renders of the mesh at 0°, 22.5°, 45° (turn toward the approved diagonal, screen left) |
| `studio.png` | Textured 0° / 45° / back, and clay + wireframe 0° / side / back 3/4 |
| `compare.png` | Reference front, the three renders, reference diagonal, side by side (×3) |
| `build_recruit.py` | Builds the whole model and renders it: `blender -b --factory-startup -P build_recruit.py -- <out>` |
| `pixel_filter.py` | 320 px render → 80 px sprite: `python3 pixel_filter.py <out>/raw <ref_dir> <dir>` |

## Method

- **Procedural modelling in Blender (Python, bmesh).** Every part is a real closed volume: dented helmet dome (cut sphere, flared brim, 4 dents and noise, Solidify, Subdivision), pig head with jowls, bevelled snout with nostrils, eye slits, cupped ear flaps bent by a Simple Deform "Fold" modifier, stooped barrel torso with back hump, collar, belt and 3 pouches, tapered capsule arms and legs, boots, chin strap, an 8-piece carbine.
- **Rig.** Every part is parented to a bone (root, pelvis, spine, head, ear.L/R, arm.L/R with the rifle, leg.L/R). The `Idle` action (24 frames) moves the spine, ears and rifle arm to show that the parts move.
- **Textures.** Object-space procedural camo (noise → constant colour ramp) for helmet, jacket and trousers; wave bands for the puttee wraps. The camo is fixed to the mesh, so it turns with the model. Colours are taken from the approved sprite.
- **Render.** Cycles CPU, orthographic camera at 60° elevation, ortho scale 1.42 for all angles, world origin (ground point between the boots) at pixel (40, 68) by camera shift. Key light from the upper left, a weak fill and a grey sky. The camera and lights do not move; only the armature turns (0°, −22.5°, −45° around Z).
- **Pixel step (deterministic, no hand-placed pixels).** 4×4 alpha-weighted box average of a 320 px render, 50 % alpha cut, nearest colour from the approved recruit palette (colours used 3+ times in the two references), a dark inner line where a flat part-ID render changes part (under the brim, ears, arms, rifle), and a 1 px outline.

## Assumptions about hidden surfaces

- The back is a stooped camo jacket with a hump, belt and no backpack. The back of the helmet has the same camo and one dent.
- The face under the brim: small eye slits, jowls and a chin strap. Ears are pink-red flaps on both sides, root under the brim.
- The rifle is a short carbine with a curved magazine. The right hand is on the pistol grip and the left hand is on the handguard (low ready). The muzzle points forward and down.
- The left boot is half a step forward. Trousers have puttee wraps from the knee down.

## Known limitations

- **Camera disagreement with the references.** The approved sprites read like a lower view (about 35–45°) with a drawn face. At a true 60° view, the wide helmet hides more of the face. The snout shows under the brim, but **the eye slit is hidden at 80 px** (the eye meshes are in the model, objects `Eye.L`/`Eye.R`, but all renders here use the same 60° camera). The legs show less than in the reference.
- **The rifle direction is a compromise.** The two references do not agree as one rigid pose (front: across the body to the lower right; diagonal: nearly horizontal to the left). The model uses one pose: forward and down on the right side.
- The rig is rigid: parts are parented to bones, with no skin weights. Bending the knee or elbow moves whole pieces, so it is good for idle, recoil and ear flop but not for a smooth walk without more work.
- Camo is procedural. To export to Unity, it must be baked to an image texture first (not done: no production migration).
- Trousers come out more olive than the reference brown after the palette snap (the shadow side of the legs maps to the olive entries).
- 10.6k vertices before modifiers. This is fine for a source model, but it is not a game mesh.

## Model identity

`model.blend` is built from scratch by `build_recruit.py`, seed 222, Blender 4.2.3 LTS (official build, SHA-256 checked). No purchased, downloaded or generated assets. The three 80 px PNGs and `studio.png` come only from this file.
