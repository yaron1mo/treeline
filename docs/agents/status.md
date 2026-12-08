# Status (handover file)

Acting CTO: none (Claude's chat of 2026-12-07/08 ended; next Claude chat starts from this file)

Read `docs/agents/cto.md` first. Update this file at the end of every session. Older entries: `status-archive-2026-12.md` and Git history.

Updated: 2026-12-08 21:00 UTC (Claude).

## Owner decisions in force (newest first)
- 2026-12-08 **Defenders are undead skeleton soldiers, modern military style** (not fantasy). Approved defender sprites #186 do not match yet; look decided in council #215. `docs/design/vision.md`.
- 2026-12-08 **Time target:** a wave ~40 s with the gap; a level of 5 waves 3–3.5 min; demo ≤ 20 waves, 10–15 min. Levers: faster foot attackers (not vehicles), shorter field, short gap.
- 2026-12-08 **Vehicles use sprite stacking** with detail from drawn/3D sources (not code models, not views). Camera 60° above the ground.
- 2026-12-08 Demo date is not fixed: quality first.
- 2026-12-08 Threat preview = the recon branch of the tree, not a new mechanic.
- 2026-12-07 Economy #183/#184 in the game (income 180, Stugna 350, Shahed 100 hp + MG, line 100, refund 0.7/1.0, kill rewards always, peak +300, reinforcements, early call 1/s). #197: gap 45 s, test-level counts ×1.3.
- 2026-12-07 Attack first, then defence (art order). Attacker art done.

## Waiting for Yaroslav
1. **C1 time setting (#205, synthesis `docs/design/council/synthesis-183.md`):** gap 5 s, foot ×1.5, field 70% deep → 41.5 s/wave, 3.6 min/level; demo = test levels 1, 3, 4, 6 (15.1 min). Also fixes tiny units on screen.
2. Dynamics for the demo: reinforcement prompt only, or + peak reward choice.
3. Playtest: 10 new + 10 experienced players?
4. #218 token review: approve the 6 changes (items 1 and 5 do not touch main).
5. Recruit side view #179 (Astra REWORK): one more try or keep.
6. Delete ~1 GB Codex temp files `C:\actions-runner\actions-runner\_work\treeline\treeline\build\webgl-tools`?

## Running / queued (agents)
- Codex #211: 6 gameplay GIFs from the real game → `docs/design/visual/mockups/gameplay/`.
- Codex #216: pipeline Stage 1 — one recruit from a Blender source (bpy works headless in Claude's cloud too).
- Council #215 (art pipeline): Astra (label agent:codex), Mistral Large #217. Claude consolidates when both answered.
- Codex #199 (vehicle blueprints for stacking): superseded in practice by #215/#216; keep paused unless the owner asks.

## Web demo
Public page: https://claude.ai/artifact/TnUxNqUpWQ881NZkCXQ1pw (artifact slug d8e74d73-b725-4f11-b1e5-a794bbcd6ff4, read = public → every republish needs shared_live public + artifact_title "Treeline — demo").
Republish: stage `build/webgl-demo/Build/*` from `C:\actions-runner\actions-runner\_work\treeline\treeline\`; the host serves no `.unityweb`, so ship `*.wasm.unityweb` and `*.data.unityweb` as base64 text (`*.gz.b64.txt`, the page unpacks gzip), `framework.js` unzipped, `loader.js` as is. Page source: last published `index.html` (keep it).
Known: units too small (whole field in view) — fix with C1 field or camera zoom.

## Infrastructure notes
- Runner: `C:\actions-runner\actions-runner\run.cmd` on Yaroslav's PC (not a service; after sleep it must be started again). `actions-runner-2` exists, usually off.
- Queues: Codex and Mistral have no concurrency group now (#187, #202) — the runner is the queue.
- Label `mistral:large` → Mistral Large 4.
- Unity: Web Build Support installed (6000.3.28f1). WebGL workflow `webgl-build.yml` on main.
- Unity stand-in for the compile check: `tools/tests/UnityEngineStub.cs` — add members when new Unity APIs are used.
