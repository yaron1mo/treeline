# Test levels rerun with the new economy (#183/#184) — issue #189

Rerun of #178 (report.md in this folder): same harness chain (`harness/make_harness_178.py`),
same levels (`waves.csv`, 8 levels x 5 waves), same map (Forest belts), 32 seeds per set,
star pace x1 (real) and x5, fort = 6. **No game data file is changed**; the only model change
is `harness/make_harness_189.py`, which adds the simple #184 active policy to the bot: it calls
the next wave early right after shopping and calls reinforcements when the line takes damage.
`rules-base.csv` now reads `line_health` and `economy_wave_income` from `battle_rules.csv`
(-1 = follow the data), so the rerun uses the new economy: wave_income 180, line_health 100,
peak bonus 300 per 5th wave, sell_refund 0.7 / same-phase 1.0, kill rewards always paid,
early call 3/s of the 30 s gap, reinforcements (2 rifle_squad, 60 s cooldown), stugna 350,
Shahed hp 100 and targetable by machine_gun. Raw runs: `runs/*_189*.csv`, tables:
`runs/summary/*_189*.csv`.

## Per-level table (prepare bot, 32 seeds, x1 star pace)

`reach%` = share of runs that fought the level; `held` = waves held / fought;
`line` = line damage dealt in the level, summed over runs (line health is 100 per run).

| Level | Peak wave make-up | reach% | held | mean line/wave | spawned | killed | crossed | line damage | top leaks (crossed/line) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L1 1–5 | 2 recr, 1 regu | 100 | 160/160 | 0.13 | 320 | 299 | 21 | 21 | recr 19/19, regu 2/2 |
| L2 6–10 | 3 recr, 1 regu, 1 moto, 1 uav | 100 | 160/160 | 0.12 | 608 | 556 | 20 | 20 | regu 12/12, bugg 8/8 |
| L3 11–15 | 4 recr, 2 spec, 1 bugg | 100 | 160/160 | 0.03 | 768 | 763 | 5 | 5 | spec 5/5 |
| L4 16–20 | 5 recr, 2 spec, 1 IFV, 1 old tank, 1 uav | 100 | 160/160 | 0.17 | 1848 | 1808 | 9 | 27 | ifv 2/16, oldt 1/5, regu 6/6 |
| L5 21–25 | 6 recr, 2 spec, 2 Shahed, 2 fpv, 1 uav | 100 | 160/160 | 0.38 | 1408 | 1370 | 6 | 60 | **shahed 6/60** |
| L6 26–30 | 8 recr, 3 spec, 1 IFV, 1 old tank, 1 bugg, 1 uav | 100 | 160/160 | 0.07 | 2616 | 2560 | 1 | 12 | ifv 1/12 |
| L7 31–35 | 5 recr, 3 Shahed, 4 fpv, 1 uav | 100 | 160/160 | 0.12 | 1760 | 1722 | 2 | 20 | shahed 2/20 |
| L8 36–40 | everything (incl. modern tank, heli, 3 Shahed) | 100 | 160/160 | 0.32 | 5184 | 5011 | 6 | 51 | shahed 5/50, spec 1/1 |

Every wave of every level is held by every run at x1. Full per-wave table:
`runs/summary/per_wave_prepare_x1_189.csv`, leaks per type per level:
`runs/summary/leaks_prepare_x1_189.csv`.

## How far the bots get (32 seeds, last wave held, x1 star pace)

| Bot | #178 x1 mean (max) | #189 x1 mean (max) | reached 40 |
| --- | --- | --- | --- |
| `dumb` — fixed pool (base 4 only), greedy buys (the weak bot) | 18.8 (20) | **39.31 (40)** | 26/32 |
| `smart` — #148/#176 bot, per-wave re-pick | 18.8 (20) | 39.59 (40) | 31/32 |
| `prepare` — sees the next level, re-picks slots, buys counters first | 19.0 (21) | **40.00 (40)** | **32/32** |
| `prepare_blind` — direction only, no next-level knowledge | 18.8 (20) | 38.97 (40) | 28/32 |
| `prepfixed` — prepare buys, pool never re-picked | 19.0 (21) | 40.00 (40) | 32/32 |
| `prepare` x5 star pace | 19.3 (21) | 40.00 (40) | 32/32 |
| `prepare` 2x income (200) / 4x income (400), harness rules only | 22.4 (24) / 25.7 (33) | 39.97 (40) / 40.00 (40) | 31/32, 32/32 |

**The 40-wave target is now met at the real economy (x1): the prepare bot reaches wave 40 on
all 32 seeds.** Even the weak fixed-pool bot reaches 40 on 26 of 32 seeds. Paired by seed,
the same bot on the same seeds gains +21.0 waves (prepare, se 0.25), +20.5 (dumb), +20.8
(smart); at x5 +20.7. The money lever is saturated: 2x/4x income now changes nothing at x1
(-0.03 / 0.00 waves) — the economy is no longer the wall.

## Where the walls are now

- **L4 money wall: gone.** With wave_income 180 + peak bonus 300 + early-call money (below)
  the bot fields Stugna (238 placed in 32 prepare x1 runs, 39 kills) and L4 armour leaks drop
  from 75 IFV + 76 old tank crossed (#178) to 2 IFV + 1 old tank (of 96 each). The weak bot,
  which never buys counters, still leaks armour in L4 (26 IFV / 31 old tank of 96) — its
  wall is now L4/L6 armour and L8 (modern tank 13/85), not money.
- **L5/L7 Shahed wall: mostly gone for the prepare bot.** Shahed hp 100 + machine_gun can
  target it: L5 Shahed crossings 6 of 224 spawned (60 line damage) vs 17 of 17 in #178;
  L7 2 of 384. The weak bot still leaks 14/224 in L5 and 10/381 in L7. Remaining Shahed
  leak is in L8 (5/384) — the last level, mostly air plus a modern tank and a helicopter.
- **Line health 100 absorbs the residual leaks**: a 40-wave prepare run takes 6.75 line
  damage on average (max 71), so chip damage no longer kills runs; the weak bot takes 43.75
  (max 108 — it does lose runs to the line in L7/L8).

## Level length in minutes

Game time (first spawn to wave decided, summed over the 5 waves of the level), prepare x1:
L1 1.9, L2 2.7, L3 1.8, L4 5.4, L5 2.7, L6 5.5, L7 3.1, L8 6.5 min — a full 40-wave run is
**~29.6 min of game time** (max 34.9). The 10–15 min per level target is **not** met: levels
take 2–6.5 min of fighting. Note the bot spends no gap time (it calls every wave early), so a
human-paced run with the full 30 s gap between waves adds ~20 min (40 x 30 s) → ~50 min per
40-wave run.

## Early calls and reinforcements (the #184 policy in the bot)

- **Early call: every wave, full bonus.** The bot calls the next wave early on 39.0 of 39
  possible calls per run (prepare x1; weak bot 38.5). Each call pays the full 30 s gap x 3 =
  **90 money**, so **3510 per 40-wave run — 37% of everything the bot earns** (earned total
  ~9600). With the simple policy the gap is never waited out.
- **Reinforcements: 18.8 calls per run** for prepare (22/32 runs use them; max 34), 26.2 for
  the weak bot (30/32 runs). Cooldown 60 s of wave time, 2 rifle_squad per call, 20 s on the
  field.

## Before (#178) → after (#189), same seeds, x1

| Metric (32 seeds) | #178 | #189 | delta |
| --- | --- | --- | --- |
| prepare last wave mean (max) | 19.0 (21) | 40.0 (40) | +21.0 |
| weak (dumb) last wave mean (max) | 18.8 (20) | 39.31 (40) | +20.5 |
| prepare runs reaching wave 40 | 0/32 | 32/32 | +32 |
| L4 armour crossed (IFV+old tank, of 96 each) | 151 | 3 | -148 |
| L5 Shahed crossed (of spawned) | 17/17 | 6/224 | wall gone |
| L7 Shahed crossed | n/a (never reached) | 2/384 | — |
| money wall (2x/4x income lever) | +3.5 / +6.7 waves | -0.03 / 0.00 | saturated |
| line health | 60 | 100 | from data |
| value of knowing next level (prepare vs blind, x1) | +0.16 (0.12) | +1.03 (0.56) | +0.9 |
| value of slot re-pick (prepare vs prepfixed, x1) | 0.00 | 0.00 | 0 |
| early-call income per 40-wave run | 0 (no gap rule) | 3510 (37% of earned) | new |

## Method notes

- Same driver (`test_levels.py run --suffix _189`), same 12 sets x 32 seeds as #178; the #178
  raw runs stay untouched in `runs/` (tags without suffix), the rerun lands in `*_189*` files.
- `make_harness_189.py` patches the #178 model: between waves `TickGap(0)` +
  `CallNextWaveEarly()` (the whole gap is left, full bonus — ActiveBot.GapUsedS = 0), and
  `ActiveBot.Step(b)` every battle step for reinforcements; three new runs.csv columns:
  early_calls, early_bonus, reinforce_calls.
- Harness rules change only in `rules-base.csv`: `line_health` 60 → -1 and
  `economy_wave_income` note updated, both now follow `battle_rules.csv` (the #178 harness
  had hard-coded 60, which would have hidden the #183 line_health 100).
- No data changes: `unity/Assets/Data`, `rules/` and the game tree are untouched.

## Proposals (NOT applied — for Yaroslav's decision)

1. **Level length:** levels run 2–6.5 min of game time against the 10–15 min target. Options:
   larger waves per level (more attackers per wave), more waves per level, or slower waves
   (spawn intervals); or accept shorter levels and lengthen the 30 s gap the player can spend.
2. **The weak bot now also reaches 40** (26/32) — the 8-level ladder no longer separates a
   weak bot from a good one at x1. If the ladder should discriminate, the ramp needs to start
   harder (L1–L3 are 100% held by every bot) or the late levels need more punch (L8 is the
   only level that still kills runs: modern tank + helicopter + 3 Shaheds).
3. **Early call pays 37% of income** with the simple policy (call everything immediately).
   If the early call should be a real decision, the bot policy is the lever to test (GapUsedS),
   or `early_call_money_per_s` / `wave_gap_s` in the data.
4. Keep the level ladder and waves.csv as in #178 — the new economy fixed L4/L5/L7 without
   touching them.
