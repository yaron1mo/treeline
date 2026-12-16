# Owner decisions (append-only)

Yaroslav's decisions that are in force, newest first. One line each: `- YYYY-MM-DD **decision** (source: chat/terminal/issue #N)`.
Do not delete a line. When a decision changes, add a new line and mark the old one `~~old~~ → replaced YYYY-MM-DD`.
Older decisions before 2026-12-07: `docs/agents/status-archive-2026-12.md`, `docs/design/`, Git history.

- 2026-12-16 **Defender customisation:** each defender gets a random set of items when it appears (face, headgear, neck, camo, small marks) and keeps it for life with its call sign; upgrades keep the items and add tier extras; the same items work for rifleman, marksman and skeleton tiers (the player recognises his soldier as a skeleton). Rifleman concepts (open helmet, scarf, headset) become items. Prototype: branch codex/defenders, docs/design/visual/defenders/kit/. (source: chat)
- 2026-12-15 **Defenders look:** human base, skeleton at the end of a branch (real skulls in modern kit, no fantasy); approved sniper and machine gunner looks; **marksman = skull-print balaclava with live eyes (variant B)**; rifleman must look serious, not scared; 5 views (s, sw, w, nw, n), the back view shows only the muzzle. armoured_recruit: really big (about 1.5 times the recruit), unique. (source: chat)
- 2026-12-15 **Pixel quality first:** the screen must show the art pixel by pixel (integer scale, one pixel grid for units and ground). Direction: a smaller field on screen, more detail, slightly larger units; it also answers the unit size test (0.6–0.75 cm). Exact scale: by test on the phone. (source: chat)
- 2026-12-15 **armoured_recruit redo:** match the tilt of recruit/regular/special_forces (approved); turn the head and snout in the diagonal view. **Keep it unique:** its own head, face and grey helmet; never copy parts of other units onto it (Yaroslav rejected the copy). (source: chat)
- 2026-12-15 **Camera target: 50° above the ground for all units (infantry and vehicles), one camera for all views.** The approved infantry reads as almost 0° (only the large head shows the tilt). For the demo keep the current infantry sprites; re-angle later with the 3D guide pipeline (`tools/art/guide/`, branch codex/attack-infantry-b). (source: chat)
- 2026-12-15 **Vehicles use the 3D guide + M4 redraw** (rough 3D block-out rendered at the target camera, redrawn in the approved style, silhouette check IoU ≥ 0.85). Not sprite stacking, not 3D render as final art. (source: chat)
- 2026-12-15 **Attack infantry approved in the M4 style** (image-model redraw, Astra GPT-6.3; blind test entry B): recruit, regular, special_forces, armoured_recruit, commander, straight + diagonal, walk 8 frames. Deaths later, after vehicles. (source: chat)
- 2026-12-14 **Codex models:** default GPT-6.2-Astra; GPT-6.3-Astra (label model:astra-6.3) for brainstorm and complex tasks; GPT-6.1-Terra (label model:terra) as the cheaper visual analyst. (source: chat)
- 2026-12-14 **Unit style test:** methods × models (`docs/design/unit-style-test.md`); agents pick their own tools after research, free first; paid only Meshy/fal, $10 for stage 1. Anchor = approved recruit; units from layers. (source: chat)
- 2026-12-14 **Vision session done:** `docs/design/vision.md` is the single source for look, tone and product; it wins over older files. (source: chat)
- 2026-12-14 **Defenders: human at the base upgrade level, more undead (skeleton) at each higher level.** No veterans: the veteran mechanic is removed. (source: chat)
- 2026-12-14 **Tone: half satire/irony, half real losses; 16+, push brutality to the 16+ limit; deaths real, not cartoon; no red blood.** (source: chat)
- 2026-12-14 **Deaths are the key feature: start with 10 death animations by weapon, hit place and shell; burning a crowd is a main moment; music pushes the action.** (source: chat)
- 2026-12-14 **Unit size test: infantry 0.6 / 0.65 / 0.75 cm on the phone** (not 1 cm); smaller field and/or larger units. (source: chat)
- 2026-12-14 **Product: story game with a fixed end (Plants vs. Zombies), 5–10 min sessions; weekly challenges with % bonuses (Air Defense TDS); no endless scaling. Target: 70% of Air Defense TDS success.** (source: chat)
- 2026-12-14 **Clean the repo of old context** (old concepts, veterans, stale art); standardise the docs. (source: chat)
- 2026-12-14 **The 3D model exists first of all for many death animations** (break, crush, blow apart; each death different). The 3D model does not have to replace the drawn 2D unit while it is alive. Yaroslav does not like the current deaths. The visual part is the core of the game, more than the mechanics. (source: chat)
- 2026-12-14 **Vision session:** Yaroslav gives his full visual vision in a separate chat; Claude writes it to `docs/design/vision.md`; all art work is checked against it. (source: chat)
- 2026-12-14 **Context lives in the repo, not in chats.** One protocol for Claude Code, claude.ai, Codex and ChatGPT: `docs/context/README.md`, save with the TREELINE SAVE block. (source: chat)
- 2026-12-14 **Yaroslav gives tasks mainly from the terminal (Claude Code)** and from chats; Claude carries out the steps (push, merge) for him, no manual commands. (source: chat)
- 2026-12-14 **Token cut:** dispatcher is a script without an AI model; Claude agents in Actions on Sonnet with lower turn limits; Codex reasoning medium. (source: chat)
- 2026-12-14 **Graphify code graph (free, Apache-2.0, code only, no tokens)** for all agents: ask the graph before reading files; Claude Code hook enforces it. (source: chat)
- 2026-12-14 Next topic: graphics style — try different styles, improve the 3D model, or drop the "3D model → pixel 2D snapshots" pipeline for another way. To decide. (source: chat)
- ~~2026-12-08 **Defenders are undead skeleton soldiers, modern military style** (not fantasy).~~ → replaced 2026-12-14 (human → undead by upgrade level). Approved defender sprites #186 do not match yet; look decided in council #215. `docs/design/vision.md`.
- 2026-12-08 **Time target:** a wave ~40 s with the gap; a level of 5 waves 3–3.5 min; demo ≤ 20 waves, 10–15 min. Levers: faster foot attackers (not vehicles), shorter field, short gap.
- ~~2026-12-08 **Vehicles use sprite stacking** with detail from drawn/3D sources (not code models, not views). Camera 60° above the ground.~~ → replaced 2026-12-15
- 2026-12-08 Demo date is not fixed: quality first.
- 2026-12-08 Threat preview = the recon branch of the tree, not a new mechanic.
- 2026-12-07 Economy #183/#184 in the game (income 180, Stugna 350, Shahed 100 hp + MG, line 100, refund 0.7/1.0, kill rewards always, peak +300, reinforcements, early call 1/s). #197: gap 45 s, test-level counts ×1.3.
- 2026-12-07 Attack first, then defence (art order). Attacker art done.
