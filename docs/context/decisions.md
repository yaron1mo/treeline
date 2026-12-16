# Owner decisions (append-only)

Yaroslav's decisions that are in force, newest first. One line each: `- YYYY-MM-DD **decision** (source: chat/terminal/issue #N)`.
Do not delete a line. When a decision changes, add a new line and mark the old one `~~old~~ → replaced YYYY-MM-DD`.
Older decisions before 2026-12-07: `docs/agents/status-archive-2026-12.md`, `docs/design/`, Git history.

- 2026-12-16 **Defender kit** — Keep the faces. Use 3 camouflage sets with no blue. Show a diagonal rifle in the south view of the rifleman and marksman. Keep the rear views. (source: chat)
- 2026-12-16 **Dropped** — The blue uniform looked like a police uniform. The vertical rifle in the centre of the south view looked unnatural. (source: chat)
- 2026-12-16 **Defender identity** — Give each defender a call sign. Select the items once when the unit appears. Keep or improve each item at every upgrade. Use all 3 rifleman concepts as sources of items. Keep the same eyes on the marksman. Keep the helmet, scarf, camouflage and marks on the skeleton. (source: chat)
- 2026-12-15 **Rifleman** — Start with 3 new human defenders. Keep the face wider than its height. Keep the chin clear of the collar. ~~Wait for a selection before work on the rear views.~~ → replaced 2026-12-16 (source: chat)
- 2026-12-15 **Dropped** — Yaroslav rejected the scared face, the "ape" face and V1 to V3. He said, "the faces are too stretched, not real. Redo it completely, from scratch." (source: chat)
- 2026-12-15 **Rifleman** — ~~Keep the rear views. Use the old light skin colour, a short face, separate eyebrows and a closed mouth. Compare the 3 expressions before a change to the final files.~~ → replaced 2026-12-15 (source: chat)
- 2026-12-15 **Dropped** — The second rifleman face was too dark. The jaw extended too far forward. The eyebrows looked like one line. (source: chat)
- 2026-12-15 **Infantry defenders** — Use marksman B with the skull print, live eyes and gloves. Give the young rifleman a calm, serious face ~~and a firm jaw~~ → replaced 2026-12-15. Keep the sniper and machine gunner. In the north view, show only the muzzle above the helmet, a little to the right. Turn the tip with the figure in the northwest view. (source: chat)
- 2026-12-15 **Dropped** — Yaroslav said that marksman A looked like a "blue face". Keep A and C for reference only. Remove the scared expression and the colour on the cheeks of the rifleman. (source: chat)
- 2026-12-15 **Infantry defenders** — Use the M4 recruit as the reference for size, colour and camera tilt. Draw 5 views from south to north. Mirror the east views. The rifleman is human. The marksman starts the change. The sniper and machine gunner have ivory skulls and bone hands in modern kit. Show the skull and spine from the rear. ~~Compare A, B and C before a decision.~~ → replaced 2026-12-15 (source: chat)
- 2026-12-15 **Armoured recruit** — Start with the old drawings and walk. Keep the pig's own face, grey helmet, vest and proportions. Use the other units only to check the camera tilt and the southwest turn of the head, snout and ears. (source: chat)
- 2026-12-15 **Dropped** — Yaroslav rejected the copied recruit head and olive helmet. They removed the features of the old pig. (source: chat)
- 2026-12-15 **Armoured recruit** — ~~Match the head size and camera tilt of the M4 recruit.~~ → replaced 2026-12-15. Turn the head, snout and ears southwest with the body. Keep the wide vest and slow walk. (source: chat)
- 2026-12-15 **Dropped** — Yaroslav rejected the old `armoured_recruit` tilt and the forward snout in the diagonal view. (source: chat)
- 2026-12-15 **Vehicle camera** — Use 1 camera at 50° above the ground for all views. Make a 3D guide for each view. Draw each sprite in the M4 style. The minimum IoU is 0.85. Keep the approved infantry for the demo. (source: chat)
- 2026-12-15 **Camera test** — Use a 3D guide to set the camera for each view. Compare the M4 drawings at 40°, 50° and 60°. Check each outline against its guide. The minimum IoU is 0.85. (source: chat)
- 2026-12-15 **Vehicle style** — Use the M4 infantry style, palette and pixel size. ~~Draw the vehicles from about 40° above the ground.~~ → replaced 2026-12-15 (source: chat)
- 2026-12-15 **Dropped** — Yaroslav rejected sprite stacking, voxel art and 3D renders for the final vehicle art. The vehicles looked soft. (source: chat)
- 2026-12-15 **Infantry attackers** — Yaroslav approved both views of all 5 units. Keep the ~~approved poses~~ → replaced 2026-12-15 for `armoured_recruit` only, palette and 3 layers as the base for the walks. (source: chat)
- 2026-12-14 **Infantry style** — Yaroslav approved the normal M4 recruit for all 5 attackers. M4 had the label B in the blind test. Use 1 shared palette. (source: chat)
- 2026-12-14 **Dropped** — Yaroslav rejected the alternate M4 face with white eyes and a harder expression. (source: chat)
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
