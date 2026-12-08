# Status (handover file)

Acting CTO: none (Claude's #161 session of 2026-12-06 ended)

Read `docs/agents/cto.md` first. Update this file at the end of every session.

## Session 2026-12-08 (Codex, #215)

PR #221 adds the Windows runner consultation. PR #220 contains the separate Stage 1 still experiment. Yaroslav must review the art and camera before later stages. PR #219 contains Mistral input. The integration branch was at `4b08b8315fa264fdd3554d854c1b094666d6eb23` when checked. No production migration is approved.

## Session 2026-12-08 (Claude, #215, taken over from Codex)

PR #221 (branch `codex/issue-215` → `codex/playable-steppe-patch-integration`), docs only: `docs/design/council/astra-215.md` (CDO answer and undead skeleton defender look, Claude as a stand-in for Astra) and `synthesis-215.md` (CTO consolidation, stages 1–4). Open: Terra/Codex consult inside #216; Astra may overrule the stand-in; Yaroslav decides the plan, skeleton via 3D source (Stage 1b) and the skull symbol. Mistral input is in PR #219.

## Session 2026-12-07 (Claude, #184, taken over from Codex)

PR #188 (branch `codex/issue-184` → `codex/playable-steppe-patch-integration`): #183 items 1–5 in the Sim with rules in `battle_rules.csv` and tests in `WaveEconomyTests` (197 tests pass): early call (+3 per second left of a new proposal gap `wave_gap_s` = 30), kill rewards paid at each kill (`kill_reward_only_if_held` FALSE), full refund in the same build phase, peak bonus 300 every 5th wave, reinforcements (2 free rifle squads, 20 s, cooldown 60 s). Balance hook: `ActiveBot` in `tools/balance/Routes.cs`, `PLAYTEST_ACTIVE=1` in PlaytestRun. Open for Yaroslav: confirm `wave_gap_s` 30, and whether the next wave should start by itself when the gap runs out (now it does not). Unity-only, for Codex: phone UI for the early-call arrow and the reinforcements button (the playtest IMGUI view has both), checking the playtest view in Unity. Next: Mistral re-measures with `PLAYTEST_ACTIVE=1`.

## Session 2026-12-06 (Claude, #161, taken over from Codex)

Branch `codex/issue-161`, PR opened: `units.csv` `route_mode` (recruit `direct` = cannon fodder, shortest way, no danger memory; special forces `smart` = as before; regulars and others empty = as before), battle uses it per attacker; `aviation_loiter_s` 60 → 20; new `RouteModeTests` + a recon UAV loiter test (168 tests pass). No Unity-only items in this issue. Next: Yaroslav reviews and merges; then Mistral re-measures in #162. Open question for Yaroslav: should `armoured_recruit` also be `direct` (the issue named only `recruit`)?
## Session 2026-12-06 (Claude, #158 part 1)

Branch `codex/issue-158` (taken over from Codex): Sim death events with a cause (`Battle.Deaths`, `DeathEvent`, `DeathCause`, `DeathRegion`), tests in `DeathEventTests`; battle results unchanged. Part 2 (Render gore deaths, `DeathPreview` scene, GIF) is Unity-only, for Codex, after #159 is approved.

## Session 2026-12-06 (Claude, #153)

PR #156 (branch `codex/issue-153`, taken over from Codex): wave squads with their own route (`waves.csv` `group`, `make_waves.py groups=`), and squad styles from `units.csv` `squad_style`: special forces column, recruits herd, regulars bounding in contact. All new keys are proposals; Mistral re-measures in #154. Waiting for Yaroslav's review and merge.

## Decided today (2026-12-02)

- Base trees 8/8/8 (#118, PR #120 merged): `meta_nodes.csv`, costs = row ± 1 by strength (`docs/design/meta-costs.md`). Start units: rifleman, grenadier, mortar (HE), 1 recon drone. MLRS = kill milestone (~20%). Pepper smoke: slow + misses with a "MISS" pop-up. Radio intercepts I–III in Recon.
- Fat pig v2 and commander "radio + flag" concepts approved (made lighter) in `approved/` (PR #122).
- Zombie pigs: no red blood; grey-green goo. Our defenders never come apart.

## Session check (2026-12-02, Astra)

- Checked the latest 30 issues and 25 open PRs. The issue search showed no updates after Claude's 15:30 UTC handover.
- Checked PR runs for #126, #127, #129 and #131. No PR-triggered run was listed for #127. The full list of the last 20 repository runs was unavailable. Check it at the next session. No new job was started.
- #121 has a result in open PR #127 (1,240 model runs). Recon-first reached 19.9 waves, 33% above the other paths. The target is at most 15%. The starting roster passed.
- Yaroslav: choose the point rate (one per wave, spent every five waves, or one per five waves). Decide whether strong nodes can cost two points above the row. Then test the prices again. Defer the price of information-only nodes until the model can measure them.

## Unity prototype

PR #134 adds a recruit preview with walk, left and right impacts, rotation and replay. A separate reference animation was rendered from the model rules. Unity execution and phone performance remain unverified. Next: open the preview in Unity and review the motion. PR #133 is the separate source art review.

## Pixel volume study

Astra showed a recruit construction study in chat for #132. Test a larger spine, internal colour blocks and torn cloth at native scale. This is a concept only. Yaroslav has not approved a new asset or a runtime system.

## Recruit impact study

Yaroslav rejected the redesigned recruit and the cutout effect. #132 now uses the approved recruit and a newly drawn irregular lower remnant. Astra showed a single pose. Check the original boot shapes, native pixel size and loss of balance before animation. Waiting for art feedback.

## Visual concept handover

Yaroslav rejected the invented scenes. Astra replaced the scope in #132: use the approved recruit, armoured recruit and commander PNGs and the real Forest belts map. A source-based unit study was shown in chat. Next: review Terra's map capture and blast timing at phone size. No new style has approval.

## Voxel units (Yaroslav likes this direction, 2026-12-02 18:01)

Claude made voxel unit v2 (round body, parts, 5 hit kinds, rigid helmet and weapon; see CHANGELOG). Running (2026-12-03): **#135** v3 (skeleton, torn edges, bones) and **#138** voxel battle slice (100–300 voxel pigs, sun shadows, FPS on a phone), both Terra/Codex. Production art stays on hold until the style is final.

## Waiting for Yaroslav

1. **Art style (production art is on hold).** Round 1 (#128, PR #129) too cartoon. Round 2 (#130, PR #131): A sunlit steppe (16+), B dusk glow (16+), C brutal top-down (18+). Claude recommends A, made vertical, our unit size, semi-realistic proportions, less horror. Yaroslav liked the look of the game STILL (3D, one low light, long shadows, near-monochrome palette, snow, real post-Soviet objects). Ideas not started: Unity 2D lights test on the current scene; Terra round 3 = A + STILL atmosphere (winter village). Yaroslav said "do not start" (15:28).
2. Fat pig walk #123: straight OK, diagonal REWORK (Astra). Commander walk #124: Astra ACCEPT. Both may be redone after the style decision.
3. Vehicles in pig style (#125, PR #126): level A/B/C; Claude recommends B.
4. Recon on the field (#116): Claude recommends red marks + "?" pins (variants 2 + 3).

## Backlog

#119 Mistral task list spec · #104 regular/special forces sprites in Unity · #99/#100 recruit art in Unity · core rules doc from #94 · craters in the Sim · #101 design court · #115 hook brainstorm · #114 visual upgrade pass.
