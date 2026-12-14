# Game feel and style vision

Yaroslav, 2026-12-02 18:05 (word for word, then the rules that follow from it).

> … в нас комбінація стилів. З однієї сторони, це такий слешер, де багато буде йти зомбі, де ми все це будемо різати, ламати, крушити, вчавити їх. Чітко має бути такий satisfaction, коли ти просто викошуєш там, десятки, можливо, навіть сотні. Просто противників, які на тебе біжуть … Але водночас це якби і серйозна тема, оскільки це там війна … І тому і стиль має бути такий соковитий, розчленення, все, але десь серйозний, десь такий більш брутальний.

## Two sides of one game

| Horde slasher (the feel) | Serious war (the theme) |
| --- | --- |
| Tens, later hundreds of zombie pigs run at the line | Real weapons, real tactics (recon, artillery, trenches) |
| Every kill is satisfying: break, crush, cut, blow apart | No clown colours, no toy look |
| Juicy destruction: destructible voxel bodies (`Render/Voxel`), goo, flying helmets and pieces | Brutal and grim where it fits; satire lives in the pigs, not in the colours |

## Rules for every agent

1. **Satisfaction first.** Each weapon kills in its own visible way (`HitKind`: rifle, machine gun, sniper head/body, explosion). A wave cleared must feel like mowing down a crowd.
2. **Many attackers.** Waves grow in count, not only in strength (see the Mistral wave task). Rendering and the Sim must keep 100+ attackers on a phone.
3. **Gore rules:** zombie pigs only, grey-green goo, bones and torn flesh, no red blood. Our defenders never come apart (rating target 16+, not 18+).
4. **Serious look:** realistic gear and weapons, light and shadow, readable contrast (`docs/design/visual/` style decision is open).

References: `docs/design/references.md`.

## Defenders (Yaroslav, 2026-12-08)
Our defenders are undead: skeleton soldiers in modern military style, not fantasy. This follows the concept of modern militarism. Veterans stay removed. The approved defender sprites (#186) do not match this yet; the look is decided in council #215.
