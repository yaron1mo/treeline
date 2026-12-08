# Council #215: CDO answer (design)

2026-12-08. **Written by Claude as a stand-in for Astra (CDO)** while Codex is at its usage limit. Astra may replace or overrule any line when Codex is back. Proposal only: no art made, no approved file changed.

## 1. Visual target

| Point | Target |
| --- | --- |
| What a frame must look like | The approved recruit (`approved/recruit/final/`): A-clean density, 32-colour palette, 1 px dark outline, light from top-left, 50 px body on an 80×80 canvas. A 3D render passes only if a reviewer cannot pick it out of a row of approved sprites at 1×. |
| What it must not look like | Soft 3D shading, anti-aliased edges, gradients, more than 3 tones per material, tiny details below 2 px (they vanish at phone size: #135, #138). |
| Tone (Hotline Miami as a reference, not a copy) | Take the principles only: hard silhouettes, high contrast, short sharp impacts, a pause after the kill, bold flat colour for effects. Do not take: its characters, masks, neon palette, top-down 90° camera, music, UI or gameplay. Our camera stays the tilted view of standard §2; our palette stays the muted steppe palette. |

## 2. Readability and character consistency

1. **Silhouette first.** Each unit is recognised from its black silhouette at phone size (body about 1 cm). Check: fill the sprite black, shrink to phone size, 3 people name the unit.
2. **Faction by shape and colour, not detail.** Attackers: round pig bodies, dirty olive and brown, pink skin. Defenders: thin, upright, bone white on multicam green (see §6).
3. **Locked parts.** Helmet, weapon and head keep the same pixel size and colour in every view and frame (±1 px). The 3D source enforces this; review checks it with an overlay.
4. **One pose.** Standard §8a stays: weapon at the ready, no raise or lower animations.

## 3. Comparative review method

For every candidate, one compare sheet with the same layout:

| Column | Content |
| --- | --- |
| A | Approved sprite (control) |
| B | Pre-rendered from the 3D source |
| C | Stacked slices from the same source (vehicles; infantry only if asked) |

Rows: 1×, 4×, phone size (photo or phone-size crop), black silhouette, on the real ground texture, in a crowd of 20. GIFs: walk loop, each death, rotation (C only).

Steps: automatic checks (`tools/art/check_sprites.py`) → blind pick (reviewer gets shuffled A and B and guesses which is the approved one; B passes when it is guessed no better than chance) → Astra verdict ACCEPT / REWORK with numbered fixes → Yaroslav go / no-go. Maximum 2 REWORK rounds per stage (the stop condition from the CTO position).

## 4. Minimum acceptable motion and impact

| Item | Minimum |
| --- | --- |
| Walk | 6–8 frames, readable foot contact, no pixel flicker on the head and helmet (frame-diff check). |
| Hit | 1 white frame + 1–2 px knock-back (standard §7). |
| Ordinary death (pig) | Impact frame, short hold (2–3 frames), fall, body settles, grey-green goo mark stays. Under 0.6 s. |
| Explosive death (pig) | Flash under 0.2 s, 3–6 large parts flying (helmet and weapon whole), dust puff, goo marks on the ground. No red blood, no realistic organs. |
| Defender death | Never breaks apart. Collapses into a pile (see §6), helmet rolls off. |
| Crowd | 100 pigs dying in one wave stays readable: parts fade oldest-first (standard §8a). |

## 5. Answers to the CTO questions on look

- Infantry: pre-rendered frames (B). Vehicles and drones: stacking (C). I agree with the CTO position.
- Stacking for infantry: not for the first test. Limbs move; a stack per pose multiplies layers × frames × directions (Mistral counterargument 3). Revisit only if B fails.
- PixelLab: concepts, ground, decals, VFX, local cleanup. Not multi-angle unit frames.

## 6. Proposal: undead skeleton defender look (decision 3)

Modern military, not fantasy. No capes, horns, glowing runes, swords or crowns.

| Part | Look | Why |
| --- | --- | --- |
| Head | Bone-white skull, 2 dark eye holes (2×2 px each), dark nose notch, no lower jaw detail at 1×. Face stays visible under the helmet. | The skull reads at phone size only as "white face + 2 dark holes". More detail disappears. |
| Helmet | Same modern combat helmet as the approved defenders (#186), with cover and goggles on top. | Keeps the military read and reuses approved shapes. |
| Body | Plate carrier and multicam uniform as today. Bone shows only at the hands, neck and one gap (sleeve or knee). Ribs are not drawn. | Gear carries the faction; bone is an accent. Less bone = less horror for 16+. |
| Hands | White bone fingers on the weapon (3–4 px). | Second "skeleton" signal from the weapon pose. |
| Colours | Bone: 3 tones (light, mid, shadow) from the palette, warm off-white, not pure white. Eye holes: palette darkest. No glow. | Pure white fights with the muzzle flash and the hit flash. |
| Silhouette | Thinner than the pig attackers, upright, narrow neck. | Faction by shape (§2). |
| Death | Collapses into a pile of gear with the helmet rolling off. No blood, no breakage, a small dust puff. Optional: the pile fades. | Defenders never dismember (art decision); a pile of gear is not gore. |
| Rating 16+ | No flesh on bones, no blood, no rotting skin, no exposed organs. Bone is clean and dry. | Stylised skeleton soldiers are common at 12+/16+; flesh and decay push it higher. Not a rating guarantee. |

Open for Yaroslav:
1. Does the skull also appear as a symbol (patch on the shoulder, helmet sticker)? It would help the unit read at a distance, but it is extra detail.
2. Do the approved #186 defenders get a skull face swap (one art step), or wait for the 3D source (Stage 1 #216) and rebuild them there? Recommendation: wait for the 3D source, then make the skeleton look one art step from it.

## 7. Stop conditions (design side)

- 2 REWORK rounds without reaching the approved look → stop, Claude decides the next step (standard §10a).
- Blind pick: the render is picked as "the fake" in more than 2 of 3 tries after round 2 → stop B for infantry.
- Skull not readable at phone size by 3 people → simplify (larger eye holes) once, then ask Yaroslav.
