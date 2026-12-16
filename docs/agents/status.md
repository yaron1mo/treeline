# Status (handover file)

Acting CTO: none (Claude chat of 2026-12-14 ended; next chat starts from this file)

Read `docs/agents/cto.md` first. Update this file at the end of every session. Older entries: `status-archive-2026-12.md` and Git history.

Updated on 2026-12-16 at 04:33 UTC by Astra.

## TREELINE SAVE — 2026-12-16 04:33 — codex

- **Decisions** — Keep the faces. Use 3 camouflage sets with no blue. Change the south pose of the rifleman and marksman.
- **Tasks** — Review the [poses at 4×](../design/visual/defenders/kit/compare-hold.png) and the [woodland uniform at 2×](../design/visual/defenders/kit/random-12-phone.png). Keep the commits local on `codex/defenders`.
- **Facts** — All 23,760 sprites and 6 sheets pass. The [minimum overlap](../design/visual/defenders/kit/results.csv) for the new south poses is 0.91588. The southwest, west and rear poses have no changes. No Unity files changed.
- **Dropped** — The blue uniform looked like a police uniform. The vertical rifle looked unnatural.
- **Open questions** — None for this change.

## TREELINE SAVE — 2026-12-16 04:07 — codex

- **Decisions** — Give each defender one call sign and one set of items. Keep the identity through both upgrades. Use all 3 rifleman concepts for the kit.
- **Tasks** — Review [W-03, J-06 and E-08](../design/visual/defenders/kit/paths.png). Check the [12 riflemen at 2×](../design/visual/defenders/kit/random-12-phone.png). Keep the commits local on `codex/defenders`.
- **Facts** — The [standing pose prototype](../design/visual/defenders/kit/README.md) has 1,188 sets. All 23,760 sprites pass. The lowest [guide overlap](../design/visual/defenders/kit/results.csv) is 0.86721. No Unity files changed.
- **Dropped** — The 3 concepts are no longer separate candidates. Each one supplies items for the same unit.
- **Open questions** — None for this prototype.

## TREELINE SAVE — 2026-12-15 23:11 — codex

- **Decisions** — Yaroslav rejected all the previous rifleman faces. Start with a new human defender. Keep the final files unchanged.
- **Tasks** — Yaroslav will select [1, 2 or 3](../design/visual/defenders/rifle_squad/scratch/compare-phone.png). Draw the rear views after his selection.
- **Facts** — All [9 sprites](../design/visual/defenders/rifle_squad/scratch/README.md) pass the guide check. The lowest overlap is 0.89129. See the [4× sheet](../design/visual/defenders/rifle_squad/scratch/compare.png) and the [face check](../design/visual/defenders/rifle_squad/scratch/face-check.png). Keep the commits local on `codex/defenders`.
- **Dropped** — The old helmet and collar left too little space for the cheeks. The faces looked too long.
- **Open questions** — Which concept do you want for the rifleman?

## TREELINE SAVE — 2026-12-15 18:31 — codex

- **Decisions** — Yaroslav selected [marksman B](../design/visual/defenders/marksman/README.md). Keep the sniper and machine gunner. Give the rifleman a serious face. Show only the muzzle above the helmet in the rear views.
- **Tasks** — Review the [rifleman](../design/visual/defenders/compare-rifleman.png), [8 rear views](../design/visual/defenders/compare-back.png) and [upgrade path](../design/visual/defenders/progression.png). Keep the commits local on `codex/defenders`.
- **Facts** — All 20 outlines, 60 layers and 4 loose items pass. The lowest [IoU](../design/visual/defenders/results.csv) is 0.87524. The lowest value for a rear view is 0.88773. The [2× sheet](../design/visual/defenders/lineup-phone.png) includes the recruit for scale. Unity files have no changes.
- **Dropped** — Keep [A and C](../design/visual/defenders/marksman/source/rejected/) for reference only. The new rifleman has no blush or open mouth.
- **Open questions** — None for this export.

## TREELINE SAVE — 2026-12-15 15:29 — codex

- **Decisions** — Keep the old armoured recruit's own face, grey helmet and body. Change only the camera tilt and the southwest turn.
- **Tasks** — Review column 3 of the [4× comparison](../design/visual/attack-infantry/armoured_recruit/compare.png), the [south walk](../design/visual/attack-infantry/armoured_recruit/walk/straight.gif) and the [southwest walk](../design/visual/attack-infantry/armoured_recruit/walk/diagonal.gif). Keep the commits local on `codex/attack-infantry-b`.
- **Facts** — The grey helmet has a depth of 24 px and 25 px in the 2 views. The [head check](../design/visual/attack-infantry/armoured_recruit/check_head.py) found 0 identical detailed 4 × 4 blocks with the other 3 units. All 80 layer checks and 12 GIF checks pass. The [old drawings](../design/visual/attack-infantry/armoured_recruit/source/old/README.md) and Unity files have no changes.
- **Dropped** — Yaroslav rejected the [copied head and olive helmet](../design/visual/attack-infantry/armoured_recruit/source/rejected-copy/compare.png).
- **Open questions** — None for this export.

## TREELINE SAVE — 2026-12-15 04:41 — codex

- **Decisions** — Yaroslav selected 50° above the ground for all vehicle views. Keep the approved infantry for the demo.
- **Tasks** — Yaroslav will connect the [11 units](../design/visual/attack-vehicles-50/STRUCTURE.md) to Unity. Keep the commits local on `codex/attack-infantry-b`.
- **Facts** — All [204 outlines](../design/visual/attack-vehicles-50/results.csv) pass. The lowest IoU is 0.87862. All 132 movement frames match their layers. All 288 turret placements fit. See the [2× lineup](../design/visual/attack-vehicles-50/lineup-phone.png). The extra cost was $0. Unity and infantry files have no changes.
- **Dropped** — The 40° and 60° views remain in the camera test only.
- **Open questions** — None for this export.

## TREELINE SAVE — 2026-12-15 01:30 — codex

- **Decisions** — Yaroslav asked for 3D guides and measured outlines. Keep the M4 drawings as the final art.
- **Tasks** — Review the [2× field comparison](../design/visual/camera-test/compare-field.png) and the [4× comparison](../design/visual/camera-test/compare.png). Keep the work local on `codex/attack-infantry-b`.
- **Facts** — All 15 views pass. The lowest IoU is 0.87874. See the [measurements](../design/visual/camera-test/README.md) and [guide tools](../../tools/art/guide/README.md). The extra cost was $0. Unity files have no changes.
- **Dropped** — The previous vehicle test used a visual estimate for the camera angle. Its views have different scales.
- **Open questions** — Which elevation should the next field test use?

## TREELINE SAVE — 2026-12-15 01:03 — codex

- **Decisions** — Yaroslav selected the M4 infantry style for vehicles. Use the same pixels, palette and camera angle.
- **Tasks** — Review the [2× lineup](../design/visual/attack-vehicles/lineup-phone.png), [movement](../design/visual/attack-vehicles/move.gif) and [turret](../design/visual/attack-vehicles/turret.gif). Keep the test local on `codex/attack-infantry-b`.
- **Facts** — The [test](../design/visual/attack-vehicles/STRUCTURE.md) covers `old_tank` and `buggy`. All 24 movement frames match their layers. All 96 turret placements fit. The extra cost was $0. Unity files have no changes.
- **Dropped** — Yaroslav rejected sprite stacking and the soft 3D look for vehicles.
- **Open questions** — The 2 vehicle drawings await review.

## TREELINE SAVE — 2026-12-15 00:15 — codex

- **Decisions** — Yaroslav approved the 10 ready poses for the 5 infantry attackers.
- **Tasks** — Review the [2× walks](../design/visual/attack-infantry/walk-lineup-phone.gif) or the [4× walks](../design/visual/attack-infantry/walk-lineup.gif). Keep the commits local on `codex/attack-infantry-b`.
- **Facts** — All 10 walks start with the approved poses. The [check](../design/visual/attack-infantry/check_walk.py) found 0 different pixels in 80 stacks and 12 previews. The extra cost was $0. Unity files have no changes.
- **Dropped** — No camera change for `armoured_recruit`. The comparison showed no clear angle error.
- **Open questions** — None for these walks.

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
