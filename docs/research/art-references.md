# Treeline art references

Location: `docs/research/art-references.md` (moved from the claude.ai project doc `claude/art-references.md` on 2026-12-15; the repo copy is the source of truth).

Purpose: log external references on game art and detail. Yaroslav sends links (mostly Instagram reels). Claude (R&D role, from 2026-12-08) records what the reference shows and what Treeline takes from it. Astra and Terra read this file before visual tasks.

Status values: `take` (use it), `test` (try it first), `skip` (do not use), `backlog` (saved for later, not reviewed).

Note (2026-12-14): `claude/graphics-audit-2026-12-14.md` proposes a pipeline freeze until the demo ships. If Yaroslav accepts it, new ideas in this file go to `backlog`, not `test`.

## Founder wishlist (Yaroslav's explicit "I want this")

| # | Date | Feature | Entry |
|---|---|---|---|
| W-1 | 2026-12-14 | Fire that spreads by itself through trees: trees burn pixel by pixel, char, break and fall; one tree can set a whole tree line on fire | R-015 (see also R-016 wind) |

## Log

### R-001 — 2026-12-07 — SpriteForge (Claude draws pixel sprites)

Tags: #pixel-art #palette #ai-tools #paid

- Source: https://www.instagram.com/reel/DfUurtvD7Jd/ (author: spriteforgetech). Tool site: https://www.spriteforge.tech
- What it shows: a solo developer needs 1561 sprites for an RPG. Diffusion AI gives "pixel art" with up to 64 colours in one pixel block. His tool makes Claude write each sprite as text: a short palette (1 letter per colour) and a grid (1 letter per pixel) at the final size. Code then converts the text to PNG.
- Cost: paid per sprite (free starter credit).

| Idea | Status | Note for Treeline |
|---|---|---|
| Fixed palette for the whole game (16–32 colours) | take | Possible fix for the "pixel mush" feedback. Astra defines the palette. |
| Palette check script on every PixelLab sprite | take | Free. Lists each colour outside the palette. Gives Astra an objective review gate. |
| Downscale with nearest-neighbor only | take | Bicubic adds in-between colours and makes the sprite look blurred. |
| Palette swap for variants (damage, winter, night) | test | One sprite gives many variants with no new drawing. |
| Claude draws small static sprites as a text grid (icons, UI, items) | test | Runs on the current subscription. Not for animated units: PixelLab stays the main tool. |
| Buy the SpriteForge service | skip | Yaroslav buys no new services (2026-12-03). |

### R-002 — 2026-12-08 — pixelfx (code-drawn pixel effects, open source)

Tags: #vfx #explosions #open-source #pipeline

- Source: https://www.instagram.com/reel/DgTtfWuB5-a/ (author: patch_gg). Demo: https://patch.gg/patch/pixel-effects. Repo: https://github.com/patch-gg/pixelfx. Gallery: https://patch-gg.github.io/pixelfx/ . Full list: `docs/CATALOG.md` in the repo.
- What it shows: 244 pixel effects (repo v0.3.1), all made by code. Particles snap to whole pixels. Colours come from a short palette. Particles disappear in a pattern (dither), not with alpha fade.
- Licence: MIT for code and art. Keep `NOTICE.md` with effects that adapt Hugo Duprez's work.
- Format: plain JavaScript, no dependencies. Each effect: `src/fx/<category>/<name>.js`. Options: `palette`, `seed`, `flip`, `angle`, and on some effects `size`.
- Unity path: `node tools/render.mjs <id> --sheet` gives a transparent PNG sprite sheet plus Aseprite-style JSON.
- Extra: the repo has a Claude Code skill (`skills/pixelfx`) that makes new effects in the same style.
- Cost: free.
- Duplicate source (2026-12-15): https://www.instagram.com/reel/DfPWqLBR03K/ (author: sarim_dev1r, "AI content"). Same 244 effects, PNG sheets + JSON, free, no AI API key. Its note: character effects (slashes, buffs) must be adapted to your own sprite. No new idea; this confirms R-002.

#### R-002 decision (R&D + CTO + CDO standard, 2026-12-08)

This decision replaces the first R&D shortlist of 2026-12-08.

How it was made:
- R&D (Claude) made the shortlist.
- CTO (Claude) reviewed it against the repo: `Battle.cs`, `unity/Assets`, `docs/design/visual/standard.md`, PixelLab `vfx_workbench`, and the pixelfx source.
- CDO: Astra was not reachable from this session (her channel is a GitHub issue with `agent:codex`; this session cannot open issues). The CDO position is a review against her written standards: `docs/design/visual/standard.md`, `art-brief.md`, `vision.md`, `concept-style.md`, and the approved art. Astra must confirm the open questions below. Notion task for Astra: "CDO: answer 5 open VFX questions (pixelfx, R-002)".

##### 1. Main conclusions

1. pixelfx is a source for generic one-shot effects at a fixed point (blasts, dirt, impacts, EW pulse). It is not a full VFX system for Treeline.
2. pixelfx is drawn for a side view. Treeline has a top-down camera. Effects with a baked flight path or bouncing casings do not fit.
3. Raw pixelfx sheets are too big. `small-explosion` as exported is 163 frames of 300×240 px, about 47 MB. Each Treeline effect must be cut, scaled with the effect's own `size` option, and exported at 12 fps.
4. Cartoon effects do not fit the tone. Satire comes from pig grossness, not from cartoon shapes (`art-brief.md` §1). Gag accents are allowed only if they are made of pig matter (CDO-standard judgement; Astra confirms).
5. Blocker: the sim must send combat events (Fire, Hit, Kill, VehicleDestroyed, DroneJammed, Intercept, Blast, each with position and direction) before VFX work. Update 2026-12-08 evening: death events now exist on the integration branch (#158, Codex). The other event types are still open.

##### 2. Tool split (one import path, three sources)

| Source | Use it for |
|---|---|
| pixelfx | Generic one-shots at a point: blasts, dirt, impacts, EMP, small fire loops |
| PixelLab `vfx_workbench` (free for subscribers) | Effects tied to Treeline sprites: Shahed-type engine trail, EW station idle |
| Unity code and shaders | Frequent or directional effects: tracers, muzzle flash placement, sparks, smoke trails, break-apart parts, decals, hit flash, screen shake, weather, transitions |

All sources end as PNG + JSON. All go through one importer and one palette check.

##### 3. Effect list

| Treeline use | pixelfx id | Decision | Change |
|---|---|---|---|
| Mortar hit, FPV hit | `explosions/small-explosion` | take, P1 | `size` about 0.5, flash under 0.2 s, total about 1.5 s |
| Shell or mine in a field | `explosions/dirt-explosion` | take, P1 | Same limits |
| Bomber drone drop | `explosions/grenade` | take, P1 | Blast frames only |
| Shahed-type strike, heavy artillery | `explosions/big-explosion` | take, P1 | Cut 7.2 s to about 2.5 s. Smoke must not hide the horde |
| Tank shot | `projectiles/cannonball` | take, P1 | Muzzle blast only, no ball |
| Rifle and machine gun fire | `projectiles/muzzle-smg`, `muzzle-pistol` | take, P1 | Flash frames only, from the `muzzle` anchor. No casings |
| RPG | `projectiles/rocket` | take, P1 | Head and jet only. Trail in code |
| Miss, dust | `impacts/bullet-impact` | take, P1 | |
| Hit on armour | `impacts/hit-spark` | take, P1 | |
| EW pulse | `scifi/emp-blast` | take, P1 | No magenta. Drone-footage colours. Cut the tick-up |
| Signal flare (night maps) | `projectiles/flare` | take, P2 | Red from the palette |
| Burning unit | `status/burning` | take, P2 | After an incendiary damage type exists |
| Smoke screen | `explosions/smoke-bomb` | take, P3 | No smoke unit in the data yet |
| Ricochet | `impacts/ricochet` | take, P3 | |
| Recon mark | `scifi/scanner` | take, P3 | |
| Trench prop | `fire/campfire` | take, P3 | |
| Drone hit by EW | `lightning/zap-hit` | take, P3 | |
| Nuclear ending | `explosions/nuke` | open | Astra decides the tone |
| Veteran death | `spawn/soul-rise` | open | Reference only, for a shader. Astra decides yes or no and colours |
| Pig death by fire | `spawn/dissolve-burn` | reference | Make as a shader on our sprite. Pigs only |
| Drone glitch | `scifi/glitch` | reference | Make as a shader |
| Bullet in flight | `projectiles/bullet-tracer` | skip | Code |
| ATGM, drone dive | `projectiles/homing-missile` | skip | Side-view arc is baked in |
| Unit takes damage | `impacts/hit-flash` | skip | 1-frame white flash shader |
| Heavy landing | `impacts/ground-slam` | skip | Same job as `dirt-explosion` |
| Vehicle destroyed | `explosions/barrel-explosion` | skip | Explosion + physics parts + wreck smoke |
| Weather | `weather/*` | skip | Unity particles. Sheets are about 80 MB each |
| UI effects | `ui/*` | skip | UI code |
| Screen transitions | `transitions/*` | skip | Shaders. Drone-feed look is still a good idea |
| Crows | `critters/bird` | skip | Side view |
| Wall torch | `fire/torch` | skip | Medieval. Not modern gear |
| Cartoon effects | `spawn/poof`, `status/stunned`, `explosions/cartoon-pow` | skip | Tone |
| Blood | `status/bleeding` | skip | Grey-green goo only, no red blood (`vision.md`) |

##### 4. Effects to make (not in pixelfx)

- Air defence air-burst and flak puffs.
- Drone jammed and falling.
- Vehicle wreck smoke loop.
- Lasting scorch and crater decal.
- Goo puff on a pig hit.
- Vehicle part pieces for the break-apart physics.

##### 5. Rules for all Treeline VFX

1. Use only palette colours. Alpha is 0 or 255. The palette check fails any other pixel.
2. Turn off the pixelfx additive `light` layer, or bake it into palette colours.
3. Use the same pixel density and the same PPU as the units. Do not shrink pixel art after export.
4. Keep an explosion at about 100 px or less (2× the 50 px infantry). A blast flash lasts less than 0.2 s.
5. Live units always draw over effects and debris.
6. Light comes from the top-left.
7. Export at 12 fps. Crop each frame to its visible pixels. One sheet is 2 MB or less.
8. Unity import: Point filter, no compression, no mipmaps, Tight mesh, one VFX SpriteAtlas.

##### 6. Open questions for Astra (CDO)

1. Effect colour ramps (fire, smoke, spark, EW, goo) inside the 32-colour limit. Can the defenders' oranges join A-clean?
2. Additive glow: ban it, or allow it as a documented exception?
3. Explosion size cap and the longest time that smoke can stay.
4. `soul-rise` for veteran deaths: yes or no, and which colours?
5. Nuke ending tone. Goo-gag accents on pig deaths: yes or no?

##### 7. First test (pass or fail)

Effects: `small-explosion`, `dirt-explosion`, `grenade` (blast only), `bullet-impact`, `emp-blast`.

Steps:
1. Terra exports the 5 effects on Yaroslav's PC with the limits above.
2. Terra imports them into a test scene in Unity.
3. Terra runs the scene on a mid-range Android phone.
4. Astra reviews them next to the 50 px recruit at default zoom.

Pass when all are true:
- Each explosion is 100 px or less. It reads in 1.5 s or less.
- Each sheet is 2 MB or less. The 5 sheets together are 8 MB or less.
- Every pixel is in `palette.hex`, with alpha 0 or 255.
- 20 explosions at the same time hold 60 fps, with 3 batches or fewer for VFX.
- Astra accepts them.

##### 8. Order of work

1. CTO: sim event queue in `Battle.cs` (death events already done in #158).
2. Astra: answer the 5 open questions.
3. Terra: first test (section 7).
4. CTO: Unity importer and palette check for VFX sheets.
5. Then the P2 and P3 effects, and the effects to make (section 4).

### R-003 — 2026-12-08 — Model choice for art tasks (Sonnet vs Opus)

Tags: #ai-models #sonnet #opus #stacking #test

- Sources: https://www.instagram.com/reel/DgDTU0vulQs/ (vib3coded: Sonnet 5.5 vs Astra 6.2, floating islands), https://www.instagram.com/reel/Dgsq6huhuUH/ (marketingmark__: "Sonnet beats Opus", no proof), https://www.instagram.com/reel/Dgp21oRhWGr/ (tinkerwise: 4 Claude models, same prompt "voxel tower defence that plays itself", 1 run each with self-screenshots; Haiku 5.5 14 min $0.61, Sonnet 5.5 20 min $2.45, Opus 5.5 29 min $5.60, Fable 5.2 44 min $12.12).
- Pattern in the reels: Sonnet gives strong visuals faster and cheaper. Weakness of the evidence: 1 run per model, judged by a short video only, accounts that sell prompts.

#### Treeline test 1 (2026-12-08, in chat)

- Task (same text for both): make the `old_tank` sprite stack more 3D and detailed at game size, in a copy of `tools/art/stack_lib.py`; self-review of renders allowed; deliver compare.png, new-360.gif, NOTES.md.
- Files (Claude workspace, not in the repo): `/home/claude/modeltest/sonnet/out/`, `/home/claude/modeltest/opus/out/`, side-by-side `tank-sonnet-vs-opus.png`.

| | Sonnet 5.5 | Opus 5.5 |
|---|---|---|
| Time | about 4 min | about 7.5 min |
| Tokens | about 105k | about 131k |
| Agent steps | 27 | 43 |
| Best point | Pig face reads well from the front; brighter tank | Most 3D: wheels with gaps, dark sides, cast shadows |
| Weak point | Less volume; camo in flat patches | Pig face lost at 50°; too many small parts on top |

Both added light from the top-left, ambient occlusion, sandbags, logs and an antenna. Both kept the old model as `old_tank_v1`. Both reported that the pig face reads worse than in v1.

Conclusion (1 run, not final): the quality gap is small; Opus used about 1.8× the time and 1.25× the tokens. Working rule to test further: Sonnet makes the first version of art tasks; Opus refines where quality matters, and does sim, balance and reviews. Next: merge Opus volume with Sonnet pig face, if Yaroslav agrees.

### R-004 — 2026-12-08 — Town Brush (pixel landscape, map reference)

Tags: #maps #forest-belts #palette #reference

- Source: https://www.instagram.com/reel/DfvyT1QIFIQ/ (author: townbrush). Cozy landscape game for iPhone and Steam: the player paints the land with a finger.
- Yaroslav: "a pleasant pixel", but it is 3D.
- What it shows (2 frames checked): a river town with tilted front-facing houses, and golden fields cut by lines of dark cypress-type trees. The fields with tree lines look very close to the Treeline "Forest belts" map.
- Likely technique (R&D assumption, not confirmed): a 3D scene rendered at low resolution, then a palette limit and nearest-neighbor upscale.

| Idea | Status | Note for Treeline |
|---|---|---|
| Strong value contrast: dark tree belts on light fields | take | Map rule. The player reads the terrain at a glance. Units must still stand out from both. |
| Few large flat colour areas, texture only at edges | take | Fix for "pixel mush" on maps: less noise inside a field. |
| Warm, limited map palette (ochre field, dark green, grey-blue water) | test | Astra checks it against the muted military base in `art-brief.md` §3. |
| Cloud shadows moving over fields | test | Cheap mood effect in Unity (one moving shadow texture). |
| Tilted front-facing buildings | take | Already a Treeline rule (2026-11-28). This is a good visual example. |
| 3D render with a pixel post-process | skip | Treeline stays 2D (decision 2026-12-06). Keep only as a reference. |

### R-005 — 2026-12-08 — Sprite stacking moon lander (detail gap)

Tags: #stacking #vehicles #voxel

- Source: https://www.instagram.com/reel/DgOE-fJJ6Bp/ (author: patch_gg). Demo: patch.gg/rehan/moon-stack (not opened: web tool limit on 2026-12-08).
- What it shows: a lander, an astronaut, a flag and a rover. Each is a stack of flat 1 px slices that turn together. The author says only "slice a model into flat drawings". Whether the source is a voxel model, a 3D mesh or hand-drawn slices is not stated.
- Yaroslav's question: why can our AI not make the same detail?

#### Gap analysis (R&D, 2026-12-08)

Treeline already has sprite stacking (`docs/design/visual/stacking/`, `tools/art/stack_lib.py`, 11 attackers, 2026-12-07). The method is the same. The difference is in 4 points:

| # | Gap | Treeline on 2026-12-07 | Reel | Fix |
|---|---|---|---|---|
| 1 | Source model | Claude wrote the model in code from boxes and ellipsoids (`stack_lib.py`). | A detailed model (thin parts, small details on each slice). | Build slices from drawn art. Done 2026-12-08: `tools/art/stack_from_views.py` builds slices from 4 drawn orthographic views; Terra draws the views (#199). |
| 2 | Shading | `stack_lib.py`: brightness changes only with height. | Faces toward the light are bright, sides are darker, shadows in gaps. | `stack_from_views.py` has a light option. Test 1 in R-003 shows per-face light and ambient occlusion in `stack_lib.py`. |
| 3 | Screen size | A tank is about 50–60 px at game zoom, 18 slices. | The lander fills a large part of a phone screen. | Accept the limit: at about 1 cm a unit shows only a silhouette and 2–3 signature details (`art-brief.md` §1). |
| 4 | Silhouette details | Few small parts. | Many thin parts that read in motion. | Terra adds 2–3 thin parts per vehicle in the drawn views (antenna, tools, logs, sandbags). |

Conclusion: the AI is not the limit. The limit was the source model. Decision (Yaroslav, 2026-12-08, CHANGELOG): all vehicles use sprite stacking with detail from drawn art.

Terms: a stack of 1 px slices is a voxel model as data. The voxel approach dropped on 2026-12-06 was voxels as the look and the death mechanic of infantry. Stacking keeps a 2D pixel look in the game.

Open (R&D proposal, waiting for Yaroslav): a test of one pig recruit as a stack (body, head, legs, rifle as parts, with a walk cycle) next to the current 2D recruit at game zoom. Risks: walk animation for a stack, and the 2D death system in #158.

### R-006 — 2026-12-08 — "Wizard game in one day" prompt chain (workflow reference)

Tags: #workflow #prompts #physics #review

- Source: https://www.instagram.com/p/DfxdhxUEaDD/ (author: godofprompt, 9 slides). A first-person wizard game in the browser (Three.js, all in code, no model or texture files): 7 spells, about 1800 pieces that break apart.
- What it shows: a chain of 7 prompts: plan, world, first spell, physics, other spells, a critic pass, sell to a studio.
- Treeline does not take the 3D look or the sales part. Treeline takes the work method.

| Idea | Status | Note for Treeline |
|---|---|---|
| Make 1 effect perfect first, then copy its look to the others | take | Matches the R-002 first test: the first explosion sets the look for all VFX. |
| One feature per message; "keep everything else the same" | take | Rule for Codex and Mistral specs: one change per task, the rest frozen. |
| Critic pass: screenshot → "list the 5 things that look most fake, worst first; fix only those 5" → 2–3 rounds | take | Add to Astra's review gate. A fixed, ranked list is easier to act on than a general comment. |
| Physics caps: pieces sleep when they stop; cap how many pieces move at once | take | For the break-apart deaths (#158) and vehicle parts. #158 already fades old debris when the field is full. |
| Sound made in code (no sound files) | backlog | Sound comes last in Treeline. Possible free source of placeholder SFX. |
| "Tell me the 3 things that still feel weak and how you would fix them" at the end of each task | take | Add to the end of agent task specs. |
| 3D in Three.js, selling demos to studios | skip | Not Treeline. |

### R-007 — 2026-12-09 — DOOM fire algorithm (cheap pixel fire)

Tags: #vfx #fire #algorithm #wind

- Source: https://www.instagram.com/reel/De9YLnUz-lR/ (author: sam.err0r). The fire effect from the PlayStation port of DOOM: a palette of 37 colours (black → red → orange → yellow → white) and a few lines of code.
- How it works (known algorithm): a grid of palette indices. The bottom row is the hottest index. Each frame, each pixel copies the pixel below it, minus 0 or 1, with a small random sideways shift. Fire rises, cools and flickers.
- Why it fits Treeline: it is palette-indexed by design (R-001 rule), has no alpha fade (R-002 rule 1), and is very cheap on a phone (a small texture updated on the CPU or in a shader).

| Idea | Status | Note for Treeline |
|---|---|---|
| Wreck fire loop on destroyed vehicles | test | Replaces a sprite-sheet loop. Small grid (for example 16×24 px) per wreck. |
| Burning tree line, burning field after a strike | test | Same code, wider grid. Good for Forest belts and steppe maps. See R-015. |
| Fire ramp of 5–8 palette colours, not 37 | take | Astra picks the fire ramp inside the 32-colour palette (R-002 question 1). |
| Wind: shift the random sideways offset in one direction | test | One number gives fire that leans with the wind. See R-016. |

Owner proposal: CTO (render code), Astra (fire ramp). Test: one burning wreck at game zoom, 20 wrecks at 60 fps on a mid-range Android phone.

### R-008 — 2026-12-09 — Concept → AI multi-view → 3D model (Terra Below Zero)

Tags: #ai-tools #3d #stacking #maps #elevation

- Source: https://www.instagram.com/reel/DgiK6xjiOCp/ (author: neonyxgames, solo dev, game "Terra Below Zero", Russian-language devlog). Labelled "AI content".
- What it shows: an enemy that no one drew by hand. Pipeline: one concept image from ChatGPT → ComfyUI generates the views from all sides → a 3D model is built from these views. Mountain terrain comes from real elevation data (Norwegian Polar Institute DTM50, CC BY 4.0).

| Idea | Status | Note for Treeline |
|---|---|---|
| Generate the 4 orthographic views from 1 concept with AI | test | Direct input for `stack_from_views.py` (#199). Today Terra draws all 4 views by hand. AI views from 1 approved concept could save most of that work. Then a pixel clean-up pass to the palette. |
| ComfyUI (free, open source) on Yaroslav's PC | test | Not verified: needs a suitable local GPU. Yaroslav checks his GPU first. Uses no paid service. |
| Real elevation data for maps | backlog | Treeline maps use real eastern Ukraine terrain (2026-11-25). Check open elevation data with a licence like CC BY. |
| Full 3D model as the game asset | skip | Treeline stays 2D. Use 3D only as a source for slices. |

### R-009 — 2026-12-09 — Meshy (image to 3D, paid service)

Tags: #ai-tools #3d #paid #stacking

- Source: Meshy ad (https://www.meshy.ai/lp/cinematic-scene, page did not open). Facts from https://docs.meshy.ai/webapp/pricing and https://help.meshy.ai .
- Free plan: 100 credits per month. Image to 3D costs about 20 credits (about 5 models per month). Free output licence: CC BY 4.0 (commercial use with attribution). Help centre: free accounts download only 10 Meshy 5 models per month; Meshy 6 models cannot be downloaded on the free plan. Pro: $20 per month.

| Idea | Status | Note for Treeline |
|---|---|---|
| Concept → Meshy 5 model → voxelize → slices for stacking | test | Free plan only. 1 vehicle. Compare with `stack_from_views.py` (Terra's 4 views). Credit Meshy in the game credits. |
| Pro plan | skip | Yaroslav buys no new services (2026-12-03). |

### R-010 — 2026-12-13 — Forma (small open-source 3D engine for AI agents)

Tags: #ai-tools #3d #open-source #mcp

- Source: https://www.instagram.com/reel/DgxYP4bPuvM/ (author: zhilnikov_it). The reel does not name the project. R&D search: most likely Forma (GitHub `wrong-nebula/forma`), a pure-Rust 3D modelling engine with a CLI and an MCP server, about 1.2–1.8 MB, made to replace headless Blender for agents. Reported: about 77× faster cold start than Blender, and fewer tokens. Not verified by R&D. Licence not checked.

| Idea | Status | Note for Treeline |
|---|---|---|
| Claude models vehicles as 3D meshes in Forma, then voxelizes and slices them for stacking | backlog | A middle way between code boxes (`stack_lib.py`) and hand-drawn views. Check the licence and the voxel export first. |

### R-011 — 2026-12-13 — MiniMax M3.1 Flash (cheap model, ad)

Tags: #ai-models #agents #cheap

- Source: https://www.instagram.com/reel/DfZaFqbIhwd/ (author: aleko.so, comments call it an ad). Claims: about 80× cheaper than GPT-6 Astra, number 1 on OpenRouter as "Space Bunny", open weights, free daily credits in MiniMax Code.

| Idea | Status | Note for Treeline |
|---|---|---|
| Free extra agent for routine tasks (Mistral often drops) | backlog | Claims not verified. Only if it runs on free credits, with no API billing. |

### R-012 — 2026-12-13 — "GPT Astra 6.3 makes ..." (no content)

Tags: #ai-models #skip

- Source: https://www.instagram.com/reel/Dg26hX8xLxc/ (author: russgamzatov). No caption, no method.
- Status: skip. Only fact of note: an Astra 6.3 version is mentioned. Check if Codex can use it.

### R-013 — 2026-12-13 — AI agents project map (no caption)

Tags: #agents #skip

- Source: https://www.instagram.com/reel/DgSDZirBgDc/ (author: valya_denisov). No caption. Comments discuss whether the agent reads every file at session start and whether Claude makes its own project map.
- Status: skip. Treeline already has `AGENTS.md` and `CLAUDE.md` as the project map.

### R-014 — 2026-12-14 — Sprite Normals and Pixel Snapper (Sprite Fusion, open source)

Tags: #lighting #normal-maps #open-source #pixel-grid

- Source: https://www.instagram.com/reel/Det3bCRPqpP/ (author: sprite.fusion). Repo: https://github.com/Hugo-Dz/spritefusion-sprite-normals (checked 2026-12-14: exists, MIT licence, Hugo Duprez — the same author as part of pixelfx).
- Sprite Normals: a Rust CLI and WASM library. It makes normal maps for pixel sprites and animations (up to 256 frames). It keeps the native pixel resolution and transparency. Normal PNGs need sRGB off in the engine.
- With normal maps, Unity URP 2D lights can light the sprites: a blast flash or a signal flare lights nearby units from the correct side.
- Comment risks: the shading looks soft next to crisp pixels; one comment says the idea copies a tool from the game Moonfell (not checked).
- Same author: Pixel Snapper (https://www.spritefusion.com/pixel-snapper), "snap pixels to a perfect grid", made to fix messy AI pixel art.

| Idea | Status | Note for Treeline |
|---|---|---|
| Normal maps + 2D lights: flashes and flares light units at night | backlog | Adds a second light system next to the fixed top-left light. Only after the render fix (graphics audit G1) and the golden scene. |
| Pixel Snapper on AI output (PixelLab, `concept_to_sprite.py`, Terra concepts) | test | Free, MIT. Can help the "pixel mush" if the cause is off-grid AI pixels. Check the licence of Pixel Snapper first. The main cause in the audit is the Unity render setup (G1), not the sprites. |

### R-015 — 2026-12-14 — Spreading fire that burns trees down (FOUNDER WISH W-1)

Tags: #fire #trees #forest-belts #wishlist #gameplay

- Source: https://www.instagram.com/reel/DgbikL6J3sN/ (author: mindstream.games, indie pixel roguelike for Steam). Caption: fire spreads by itself; light one tree and the whole hillside burns.
- Yaroslav (2026-12-14): "I want exactly this fire in our game: trees melt and fall." Explicit founder wish.
- What it shows (2 frames checked): a side view at night. A tree catches fire, the flame grows, dark smoke rises, the tree burns down to a stump. Comments compare it to Noita.
- Likely technique (R&D, known method, not confirmed for this game): a pixel material simulation ("falling sand", as in Noita). Each pixel of a tree has a material (wood, leaves). A burning pixel heats its neighbours; leaves burn fast, wood slowly; burnt pixels become char or ash; pixels that lose support fall. Fire and smoke can use the DOOM fire method (R-007).

#### Why it fits Treeline (strong)

- The game is named Treeline. Tree lines (forest belts) are the main cover on the maps (Forest belts map, R-004).
- Gameplay link: a burning tree line removes cover. Attackers already adapt their paths to terrain and kill zones. So fire changes the battle, not only the look.
- Possible sources of fire: incendiary munitions, Shahed-type strikes, burning wrecks, a defender ability. Possible counters: wind, rain on weather maps, firebreaks.
- Tone: burning trees fit 16+ with no gore.

#### Risks

1. Performance on phones: a full per-pixel world (Noita) is too heavy. Limit the simulation to tree sprites that burn now, at the unit pixel scale, and sleep cells that do not change.
2. Camera: the reel is a side view; Treeline is top-down at 60°. Trees must burn from the crown down and collapse toward the ground in our view.
3. Freeze: the graphics audit asks for no new pipeline before the demo. This is a game feature, not an art pipeline, but it needs the render fix (G1) first.
4. Balance: spreading fire can wipe a whole map. It needs limits (spread chance, wind, burnout time).

| Idea | Status | Note for Treeline |
|---|---|---|
| Per-pixel tree burn: leaves → fire → char → fall; trunk burns slower, falls in one piece or breaks | take (wish) | Founder wish W-1. Owner proposal: Claude (CTO) for the sim and render code, Astra for the fire and char colours. |
| Fire spreads tree to tree by distance and wind | take (wish) | Gameplay design needed: spread chance, wind, rain. |
| Burnt tree line = cover lost; attackers re-route | test | Link to the path and cover system. Design with the game-design agent. |
| Smoke columns that hide units for a short time | test | Must not hide the horde for long (R-002 rule 4 logic). |

#### First prototype (proposal, waiting for Yaroslav)

1. One tree line of 10 trees at the unit pixel scale, top-down at 60°, in a web prototype or Unity test scene.
2. One spark sets one tree on fire. Fire spreads to the others with wind.
3. Trees burn pixel by pixel, char, and fall.
4. Pass: it looks like the reel at phone size, and 3 burning tree lines hold 60 fps on a mid-range Android phone.

### R-016 — 2026-12-14 — Traveling wave: wind in pixel trees (SpriteCook)

Tags: #wind #trees #forest-belts #animation

- Source: https://www.instagram.com/reel/Dfu7YW5PP9P/ (author: spritecook.ai, an AI art tool; the reel is an ad, but the method is fully described). Split script and Godot code: SpriteCook blog (not opened).
- Method (from the caption):
  1. Cut the leaves of a tree into clumps (16 on one oak). The trunk does not move. A darker copy of the canopy sits behind the clumps, so no holes show.
  2. Move each clump 1 px in a small loop: up, right, down, back.
  3. Start each clump a little later the further downwind it is. This delay makes the traveling wave.
  4. A gust makes the loop wider and pushes the clumps downwind.
- Cost: almost zero. No new art: the script cuts existing tree sprites. 1 px moves keep the pixel grid clean (fits graphics audit rule 1).

| Idea | Status | Note for Treeline |
|---|---|---|
| Wind wave in tree lines and bushes | take | Makes Forest belts maps feel alive. Cheap on a phone (a few sprites move 1 px). Do after the render fix (G1), because 1 px moves need a pixel-perfect camera. |
| One shared wind value (direction + strength) for the map | take | Same wind drives the tree wave, the fire lean (R-007) and the fire spread (R-015, W-1). The player sees where the fire will go. |
| Leaf clumps as the burn units for W-1 | test | The clumps from step 1 can also be the parts that catch fire, char and fall in R-015. One split serves 2 features. |
| SpriteCook (paid AI art tool) | skip | Yaroslav buys no new services. Take only the method. |

### R-017 — 2026-12-15 — xQc builds a game with AI agents live (news story)

Tags: #workflow #animation #ai-models #prompts

- Source: https://www.instagram.com/reel/Dg8ekvyhPGX/ (author: rootcausefyi, labelled "AI content"). Story of 2026-12-13: streamer xQc builds games with many AI agents (about $8,768 tracked AI spend). Facts not verified by R&D.
- 2 points of interest:
  1. "Vocabulary is the bottleneck": he could not describe what he wanted, so he wanted a tool that turns his rough words into good prompts.
  2. Video as the spec: he filmed himself doing a roll and gave the video to GPT-6.3 Astra Ultra; a knight in Unreal Engine got the same roll animation 8 minutes later.

| Idea | Status | Note for Treeline |
|---|---|---|
| Rough words → good spec | take (already in place) | Treeline already does this: Yaroslav gives the idea, Astra or Claude writes the spec. Keep it. |
| Film a motion (phone video) as the reference for a unit animation | backlog | For example a pig death fall or a soldier crawl. Give the video to Astra or PixelLab as reference. Test only after the pipeline freeze ends. |
| Many agents in parallel, high API spend | skip | Treeline runs on subscriptions with daily caps, no API billing. |

### R-018 — 2026-12-16 — "Goblins with a fruit fly brain" (joke devlog)

Tags: #ai #attackers #balance #gameplay #fire

- Source: https://www.instagram.com/reel/Dg-IOoZxojE/ (author: goblinwaregames, Steam game). Caption: "No this isn't real." The video jokes that the dev gave his goblins "the consciousness of a fruit fly" from public brain data (a fruit fly connectome of about 139,000 neurons; such data is public, for example FlyWire), so they stop walking into a flamethrower.
- Yaroslav's question (2026-12-16): can Treeline use a fly brain to test balance and to make smart bots?
- R&D answer: no. A fly connectome is the wiring of a fly's senses and muscles. It has no link to "where is the kill zone" or "which defender to place". To use it, someone must map game inputs to fly neurons and fly neurons to game actions by hand; that work is harder than writing the bot. It is also far too heavy for hundreds of pigs on a phone.

| Idea | Status | Note for Treeline |
|---|---|---|
| Fruit fly brain for unit AI | skip | Gimmick. No gain over simple rules, high cost. |
| Attackers that avoid fire and kill zones | take (in place) | Treeline attackers already learn the kill zones with a delay. Add burning ground (W-1, R-015) to the same danger map. |
| Bot players that play many battles to test balance | take | The right tool: scripted defender bots + many fast sim runs (Sim has no Unity, so it can run in batch). Later: a simple search (random or evolutionary) for the strongest defender placement, to find broken units. Ties to the balance work in the Sheet. |

### R-019 — 2026-12-17 — FounderOS (desktop "business OS" for agents)

Tags: #agents #workflow #dashboard #open-source #paid

- Source: https://github.com/Bennettxai/FounderOS (link from a ChatGPT answer). Checked 2026-12-17: last commit 2026-12-16 by Bennett Spooner. Licence Apache 2.0.
- What it is: a personal fork of BusinessOS (https://github.com/Miosa-osa/BusinessOS). An Electron desktop app where a business owner runs the company with agents: draggable module windows, a local terminal, a shared knowledge "brain" (Optimal Engine), Content Lab, MIOSA cloud computers. The README itself says the fork "has no hosted remote, and nothing here is pushed", so this public copy looks like a personal build.
- Stack: Go backend, PostgreSQL, Redis, SvelteKit, Electron, Docker. Live AI needs `ANTHROPIC_API_KEY` or an OpenAI-compatible gateway (API billing); default models Sonnet 5.5, Haiku 5.5, Opus 5.5. Other paid hooks: MIOSA computers, Stripe, Apify. In this build most of it runs on fakes.

| Idea | Status | Note for Treeline |
|---|---|---|
| Use FounderOS as the Treeline control desk | skip | Heavy stack, needs API billing (Treeline runs on subscriptions only), made for running a company, not a game repo. |
| "One screen for owner + agents" idea | backlog | Same idea as the simple "Treeline pult" (2026-12-16, Yaroslav: not now): 1 page with "waiting for you", agent tasks, latest build, limits. |

### R-020 — 2026-12-17 — Defilade (solo-dev modern RTS, #1 on Steam)

Tags: #competitor #gameplay #ai #attackers #animation #cover

- Source: https://www.instagram.com/p/DhBM3ABkjxx/ (author: blueviper.ai, looks like an ad). Facts from the press (pcgames.de, notebookcheck.net, allthings.how, 2026-12) and the Steam page https://store.steampowered.com/app/5383330 .
- What it is: modern-day real-time strategy by one developer (RBGames). Idea from early 2022, about 4 years of work. Steam page from 2026-09-21; about 200,000 wishlists in about 1 month. Free demo from 2026-12-01; Early Access from 2026-12-15, $19, about 8 months planned. Sides: West, East, Rebels.
- Key features: soldiers take cover by themselves and rescue wounded teammates; destructible buildings; fights across floors. About 99% of animations from human motion capture; AI tools helped with some buildings, text, VFX and animations (developer's words, via the post).
- Note: Yaroslav remembered a similar Steam game "in development since 2024, open alpha, almost no updates for 2 years". That is not Defilade (its Steam page is from 2026-09). The other game is not yet identified.

| Idea | Status | Note for Treeline |
|---|---|---|
| Units that act by themselves: take cover, drag wounded teammates | test | Fits design topic D (death, evacuation, retreat). Attackers could pull wounded pigs back; defenders could evacuate a wounded soldier. Design with the game-design agent. |
| Motion capture from real people for animation | backlog | Same idea as R-017 (phone video as animation reference). |
| Market signal: a serious modern-war strategy by one dev can reach #1 on Steam | take (fact) | A demo first, then Early Access; wishlists from a strong trailer that shows the unique mechanic (smart cover). For Treeline: show the adaptive attackers and burning tree lines in the trailer. |

### R-021 — 2026-12-17 — "What I tell my agent to learn a domain visually" (no content)

Tags: #agents #prompts #skip

- Source: https://www.instagram.com/reel/DhBhD_Psz4m/ (author: olaf.bobryk). Caption has no method; the prompt is sent only for a "WORDS" comment.
- Status: skip. Not checked further (video not watched).

### R-022 — 2026-12-17 — OpenArt "MCP cheat code" (side-hustle ad)

Tags: #ai-tools #paid #skip

- Source: https://www.instagram.com/reel/Dg9aM2dMU3P/ (author: kurtmakeswebsites). Side-hustle promo for the OpenArt app; guide only by DM.
- Status: skip. Paid AI image service, no method, not for Treeline.

### R-023 — 2026-12-17 — Free AI coder: NVIDIA Nemotron 3 Ultra in OpenCode

Tags: #ai-models #agents #cheap #free

- Source: https://www.instagram.com/reel/DhCnGQ0iXSF/ (author: jekaproai, Russian-language; guide only in his Telegram). Claim: a free API key from NVIDIA, install OpenCode with one command, pick Nemotron 3 Ultra; no card, "honest about limits". Not verified by R&D.
- Comments (opinions, not tested): "slow", "dumb, like GPT-3.5 but slower", "weaker than DeepSeek"; others suggest DeepSeek 4.1 flash or local Qwen 4 35B-A3B.

| Idea | Status | Note for Treeline |
|---|---|---|
| Free extra agent for routine tasks (Mistral often drops) | backlog | Same need as R-011 (MiniMax). If tested: one small real task (for example a docs or data-table change) through the agent office, next to Mistral. Only free tiers, no card, no API billing. |
