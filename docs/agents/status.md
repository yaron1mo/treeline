## Issue 229 handover (2026-12-16, Codex)

- Recruit blast sheets and previews are in PR #233. Unity EditMode: 197 passed. Await visual review.

# Status (handover file)

Acting CTO: none (Claude chat of 2026-12-14 ended; next chat starts from this file)

Read `docs/agents/cto.md` first. Update this file at the end of every session. Older entries: `status-archive-2026-12.md` and Git history.

Updated: 2026-12-14 14:00 UTC (Claude).

## Death set (Claude, 2026-12-16 05:45 UTC) — branch `claude/death-set`
- In the game (recruit, 2 views): headshot, sniper_body, fall_back, fall_face, blast_far, blast_near, blast_centre_char, fpv_split, fpv_burn. Sim sends zone + weapon; Render picks a random variant per group (`Sim/DeathLook.cs`).
- Open: blast_centre_torn (not made); rework #232 (rifle disappears in fall_back/fall_face; blast_far crawls toward the blast). Both need the runner again.
- Blocker: C: disk full (0–60 MB free). Codex runs fail until Yaroslav frees space.
- Not checked in Unity play mode yet (compile + EditMode 198/198 only).

## Owner decisions in force
See `docs/context/decisions.md` (single list, append-only).

## Done 2026-12-14 (Claude)
- Token cut: script dispatcher `tools/office/dispatch.py`, Sonnet + lower turn limits, Codex effort medium (`da90396`).
- Context protocol `docs/context/` (README, decisions.md, inbox/) (`c426df4`).
- Graphify code graph + Claude Code hook + rules (`bb8a0f4`, `5a3a696`). main = integration = `5a3a696`.
- Check at the next Codex run: does the Windows runner have Python, so the "Code graph" step works? (it is continue-on-error).

## Next
Vision done (`docs/design/vision.md`, 2026-12-14). Next: (1) remove the veteran mechanic from Sim, data and tests; (2) clean the repo of old art context and stale art PRs (list for Yaroslav first); (3) death test FPV + fire, 3D bake vs 2D runtime (`docs/design/art-pipeline.md`); (4) unit size test 0.6 / 0.65 / 0.75 cm.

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

## 2026-12-16 — Codex issue #228 handover
- Issue #228: all three recruit bullet deaths have two review strips and preview GIFs in draft PR #231. The PR targets `codex/playable-steppe-patch-integration`. Await Yaroslav review; Unity integration is not included.
- Unity Ping passed; EditMode: 197 tests passed. No Unity assets changed.

