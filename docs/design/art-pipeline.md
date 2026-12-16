# Graphics pipeline (proposal, Claude CTO, 2026-12-14)

Status: **proposal**. Yaroslav approves after the test of section 4. Rules come from `docs/design/vision.md`.

## 1. Split: the live unit and the death are two different jobs

| Job | Method | Why |
| --- | --- | --- |
| Live unit (walk, shoot) | 2D pixel sprite, 2 views + mirror (approved recruit style) | Already works and is approved. Cheap for 100+ units |
| Death (10+ kinds) | Test two methods (section 3), then use the winner or both | Deaths are the key feature; they need real physics and variety |
| Vehicles | Sprite stacking (decided 2026-12-08) | — |
| Ground, trees, decals, effects | PixelLab and scripts | — |

## 2. Why the 3D models so far are bad

1. An AI model wrote Blender code that builds the body from simple shapes (#216, #222, #223). This cannot give the quality of an artist's mesh.
2. The 60° camera shows mostly the helmet; the face disappears. The approved recruit reads like about 40°. All renders must use one camera tilt that matches the approved sprite.

## 3. Two methods for deaths (test both on the same death)

**A. 3D bake (offline).** Make a real mesh from the approved recruit picture with an image-to-3D tool (free first: Hunyuan3D-2 open model; Tripo or Meshy free tiers; paid only with Yaroslav's approval) → clean in Blender → rig (Mixamo or Rigify, free) → break apart with Cell Fracture + rigid bodies, burn with a shader → render at the game camera → palette + 1 px outline script → sprite sheet. In the game it is a normal 2D animation: cheap on the phone, any number of variants.

**B. 2D in the game (runtime).** Cut the sprite into the approved gore parts (`approved/recruit/gore/`) → our debris physics throws them (arc, spin, bounce) → a burn shader on the sprite (char → ember → ash, part by part) → goo and scorch decals stay on the ground. Fire on a crowd = the same shader on each unit: cheap.

Expected result: B for fire, crowds and variety; A for the signature deaths. The test decides.

## 4. First test (one step)

Same death on the recruit in both methods: **FPV hit (parts apart)** and **fire (legs stay, body burns)**. Output: GIFs at phone size, side by side, with the live sprite before the death. Yaroslav picks.

## 5. Death set (approved by Yaroslav, 2026-12-16)

This set replaces the old proposal below. The death depends on the weapon, the hit place and the distance to the blast centre.

| Group | Weapons | Variants |
| --- | --- | --- |
| A. Sniper | sniper rifle | A1 head: helmet and head fly off, body falls (done: `recruit_headshot`, method B). A2 body: the bullet tears off an arm or a part of the body. |
| B. Bullet | rifleman, marksman, machine gunner | 3–4 natural falls, no parts fly apart: for example falls back, falls forward on the face, drops to the knees and falls to the side. One head variant: same as A1 for now (Yaroslav likes it), a milder one is optional. No "machine gun burst" death: the machine gun has an attack speed, each shot is one hit. |
| C. Blast, far | shrapnel at the edge of the blast | Shrapnel tears off an arm or a leg. The body is thrown away from the blast centre. It crawls and dies. |
| D. Blast, near | blast wave | The wave throws the body far, away from the blast centre. One body part tears off. Also: thrown and rolls; falls burnt, with smoke. |
| E. Blast, centre | shell, mine, drop | Torn apart: parts fly up and rain down. Or burnt in one moment to a black char figure (like Plants vs. Zombies). Mine: legs gone, upper body thrown forward. Drop from a drone: flattened, helmet bounces away. |
| F. FPV | FPV drone | F1 body hit: legs go one way, body the other. F2 head or chest hit: the upper body is gone, the legs stand for a moment. F3 after the blast, the body catches fire and burns (the FPV has no incendiary warhead; the fire comes from the blast). |

Rules for the set:
- Every torn part is drawn: torn edges, bone, goo. No clean cuts.
- Blast deaths always move away from the blast centre.
- The Render layer picks one variant at random in a group, so a crowd does not die the same way.
- Sim sends the cause with each death: weapon group, hit place (head or body), distance and direction from the blast centre (issue #158).

## 5a. The first 10 deaths (old proposal, replaced 2026-12-16)

| # | Cause | Death |
| --- | --- | --- |
| 1 | Rifle, body | Falls back from the hit side, corpse stays |
| 2 | Machine gun burst | Jerks under hits, drops to the knees, falls |
| 3 | Sniper, head | Helmet and head fly off, body stands a moment, falls |
| 4 | FPV drone | Breaks into parts: legs one way, body the other |
| 5 | Mortar / artillery | Thrown up, comes apart in the air, parts rain down |
| 6 | Mine | Legs gone, upper body thrown forward |
| 7 | Bomber drone drop | Hit from above: flattened, helmet bounces away |
| 8 | Fire, full | Runs burning, falls, burns to bones and ash |
| 9 | Fire, part (black humour) | Legs stay standing, the body burns away |
| 10 | Crushed by a vehicle | Flat under the track, goo on the ground |

No red blood: grey-green goo, bones, char. Defenders never come apart (section 3 of the vision).

## 6. Rules for every art step

- Start only from approved files. One step = one change. Free tools first.
- Every result is checked at phone size (infantry 0.6–0.75 cm) before Yaroslav sees it.
- Render, palette, outline, sheets and checks are scripts, not AI calls per frame.
