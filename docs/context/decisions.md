# Owner decisions (append-only)

Yaroslav's decisions that are in force, newest first. One line each: `- YYYY-MM-DD **decision** (source: chat/terminal/issue #N)`.
Do not delete a line. When a decision changes, add a new line and mark the old one `~~old~~ → replaced YYYY-MM-DD`.
Older decisions before 2026-12-07: `docs/agents/status-archive-2026-12.md`, `docs/design/`, Git history.

- 2026-12-14 **The 3D model exists first of all for many death animations** (break, crush, blow apart; each death different). The 3D model does not have to replace the drawn 2D unit while it is alive. Yaroslav does not like the current deaths. The visual part is the core of the game, more than the mechanics. (source: chat)
- 2026-12-14 **Vision session:** Yaroslav gives his full visual vision in a separate chat; Claude writes it to `docs/design/vision.md`; all art work is checked against it. (source: chat)
- 2026-12-14 **Context lives in the repo, not in chats.** One protocol for Claude Code, claude.ai, Codex and ChatGPT: `docs/context/README.md`, save with the TREELINE SAVE block. (source: chat)
- 2026-12-14 **Yaroslav gives tasks mainly from the terminal (Claude Code)** and from chats; Claude carries out the steps (push, merge) for him, no manual commands. (source: chat)
- 2026-12-14 **Token cut:** dispatcher is a script without an AI model; Claude agents in Actions on Sonnet with lower turn limits; Codex reasoning medium. (source: chat)
- 2026-12-14 **Graphify code graph (free, Apache-2.0, code only, no tokens)** for all agents: ask the graph before reading files; Claude Code hook enforces it. (source: chat)
- 2026-12-14 Next topic: graphics style — try different styles, improve the 3D model, or drop the "3D model → pixel 2D snapshots" pipeline for another way. To decide. (source: chat)
- 2026-12-08 **Defenders are undead skeleton soldiers, modern military style** (not fantasy). Approved defender sprites #186 do not match yet; look decided in council #215. `docs/design/vision.md`.
- 2026-12-08 **Time target:** a wave ~40 s with the gap; a level of 5 waves 3–3.5 min; demo ≤ 20 waves, 10–15 min. Levers: faster foot attackers (not vehicles), shorter field, short gap.
- 2026-12-08 **Vehicles use sprite stacking** with detail from drawn/3D sources (not code models, not views). Camera 60° above the ground.
- 2026-12-08 Demo date is not fixed: quality first.
- 2026-12-08 Threat preview = the recon branch of the tree, not a new mechanic.
- 2026-12-07 Economy #183/#184 in the game (income 180, Stugna 350, Shahed 100 hp + MG, line 100, refund 0.7/1.0, kill rewards always, peak +300, reinforcements, early call 1/s). #197: gap 45 s, test-level counts ×1.3.
- 2026-12-07 Attack first, then defence (art order). Attacker art done.
