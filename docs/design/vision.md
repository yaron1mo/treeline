# Treeline vision (single source)

Owner: Yaroslav. Written by Claude (CTO) from the vision session of 2026-12-14.
**This file is the top rule for the look, the tone and the product.** If an older file (`art-brief.md`, `visual/standard.md`, council notes, issues) says something different, this file wins.

## 1. Idea and theme

The game is a reference to modern military culture: patches (chevrons), skulls, skeletons, black humour mixed with irony, satire and the despair of a war that does not end.

- **Attackers: zombie pigs.** They show the "pig-dog" image of the invader. Crowds come every day. They do not stop and they do not end.
- **Defenders: soldiers who become undead.** There are few people. Old soldiers stay on the field for a long time. The longer a defender fights, the more it looks like a skeleton: "they do not die".
- **No country, flag, symbol or real name in the game.** The game is a satire; the player reads the context alone. (Store rule: Apple 1.1.2.)
- **Place:** steppe, fields, tree lines (the "treeline").

## 2. Defender look by upgrade level

| Upgrade level | Look |
| --- | --- |
| Base (first levels) | Human soldier in modern gear |
| Middle | Signs of the undead start: grey skin, bone shows on the face and hands |
| Top | Skeleton soldier in full modern gear |

The gear stays modern and accurate at all levels. The change is in the body and the face. Patches and skulls on the gear are part of the culture.
**There are no "veterans" in the game.** The old veteran mechanic (experience, discount, wounded instead of killed) is removed (2026-12-14).

## 3. Tone

- **Half satire and irony, half real problems and real losses.**
- **Rating 16+, not 18+.** Push the brutality up to the 16+ limit, but not over it. No red blood. No realistic anatomy of humans. Our defenders never come apart.
- Deaths look real, not like a cartoon: real physics, parts fly apart. The detail goes into the destruction, not into blood.
- Black humour is allowed inside a death (for example: the legs stay standing, the body burns).
- Later idea, not now: PTSD and drugs as a story topic.

## 4. Deaths are the key feature

1. **Start with 10 different death animations.** The death depends on the weapon, the hit place and the shell type.
2. Examples: an FPV hit breaks the pig into parts (legs one way, body the other way); a heavy vehicle crushes it; fire burns the body or a part of it; a sniper hit to the head.
3. **Burning a crowd is one of the main moments of the game.**
4. The music pushes the player forward during the killing (Hotline Miami: brutal action + driving music).

## 5. Unit size on the phone

Units are too small now. Test the infantry body at **0.6, 0.65 and 0.75 cm** on the phone screen (not 1 cm). Levers: a smaller field, larger units, or both. Make a test build and compare before a decision.

## 6. Product and references

| Reference | Take | Do not take |
| --- | --- | --- |
| Hotline Miami | Style and charm, strong silhouettes, brutal hits with driving music, a summary of military culture | Red blood, the 18+ level |
| Plants vs. Zombies | A story game with a fixed end goal; a short session (5–10 min, a few waves, visual pleasure) | — |
| Air Defense TDS ([App Store](https://apps.apple.com/app/id6746738957)) | Weekly challenges: the player starts without bonuses; a win gives % bonuses that help in the challenges and in the main game | Endless scaling (boring) |

Business target: reach at least 70% of the success of Air Defense TDS.

## 7. Graphics approach (open, to test)

- Drawing every death frame by hand in 2D can cost too much. This is not proven yet.
- The idea "one 3D model → views and animations" is still open. The 3D models made so far are bad and Yaroslav does not like them. Test better tools (proper meshes, Blender, specialised 3D tools) before a decision.
- Plan and tests: `docs/design/art-pipeline.md` (Claude).
