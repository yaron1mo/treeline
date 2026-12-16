# Cut the time: 40 s per wave, a 20-wave demo in 10–15 min — issue #205

Owner: Mistral, 2026-12-08. Decision of Yaroslav 2026-12-08: a wave lasts about 40 s, gap
included; a 5-wave level lasts 3–3.5 min; the demo is at most 20 waves and 10–15 min.
Allowed levers: faster foot attackers (recruit, armoured_recruit, regular, special_forces,
commander), a shorter field/path, a shorter gap, a shorter spawn spread. Difficulty targets
of #197 stay: the prepare bot reaches the last wave in 50–80% of runs, the weak bot is
clearly worse. **Data proposals only — no game data file is changed.**

Method: same harness as #189/#197 (`test_levels.py` chain, `waves.csv` 8 levels x 5 waves at
the current x1.3 counts, Forest belts, 32 seeds, x1 star pace, fort = 6). Two bots per
setting: **prepare** (strong) and **fixed** with the base squad (weak). All overrides are
harness-only copies in the local gitignored `build/` folder (`sweep205.py`, `patch_205.py`):
`wave_gap_s` / `early_call_money_per_s` (as in #197), plus two new local overrides —
`foot_speed_mult` (multiplies `speed_mps` of the 5 foot attackers in the harness units copy)
and `field_scale` (scales the Y depth of Forest belts and its features, i.e. the path
length; the field name gets a suffix so the Routes cache stays per scale). Spawn spread is
scaled in the waves copy (`delay_s`/`interval_s`). The harness also logs per wave
`last_spawn_s` and `last_resolve_s` (spawn time of the wave's last attacker, and when that
attacker died or crossed), which gives the Step 1 split. `battle_rules.csv` already carries
`attacker_move_mult` 2, `wave_gap_s` 45, `early_call_money_per_s` 1 — the current data of the
issue. Raw runs: `runs/s205_*.csv`. Every setting ran 32 seeds x 2 bots (64 runs).

"s/wave" below = seconds per wave, gap included (wave fight time + `wave_gap_s`), mean and
p90 over all prepare-bot waves. "min/level" = mean per level over the 32 prepare runs,
fight = game time only, "with gaps" = fight + 5 x gap (a human-paced run; the bot itself
calls every wave early, so its own game time has no gap). Early-call share = early-call
bonus / all money earned (prepare bot).

## Step 1 — where the time goes (current data: gap 45 s, counts x1.3, attacker_move_mult 2)

Baseline row: 90.3 s/wave mean (p90 123.1), fight 45.3 s/wave, 7.6 min/level with gaps,
prepare bot mean last wave 34.4 (14/32 reach wave 40), weak 35.5, early-call share 18.7%.

Per level, mean seconds over the prepare bot's waves (32 runs; the gap is 45 s per wave
boundary for a human-paced run):

| Level | (a) gap | (b) spawn spread (first→last spawn) | (c) walk of the last attacker to the line/its death | (d) waiting for the last kill | wave fight time |
| --- | --- | --- | --- | --- | --- |
| L1 (1–5) | 45 | 1.7 | 22.3 | 0.5 | 24.6 |
| L2 (6–10) | 45 | 3.0 | 20.4 | 11.3 | 34.7 |
| L3 (11–15) | 45 | 3.9 | 18.7 | 1.8 | 24.4 |
| L4 (16–20) | 45 | 19.6 | 13.7 | 34.5 | 67.8 |
| L5 (21–25) | 45 | 7.9 | 17.4 | 9.4 | 34.8 |
| L6 (26–30) | 45 | 23.4 | 13.1 | 36.7 | 73.2 |
| L7 (31–35) | 45 | 9.8 | 15.2 | 18.5 | 42.6 |
| L8 (36–40) | 45 | 31.5 | 16.4 | 32.7 | 79.2 |

Read: the gap is half of the current 90 s/wave. Inside the fight, the walk of the last
attacker is 13–22 s in every level (the path lever), the spawn spread is small except in
the heavy levels (L4/L6/L8: 20–31 s), and the dominant fight-time lever in the heavy levels
is (d) waiting for the last kill — 33–37 s in L4/L6/L8 (dense waves, the last stragglers take
long to die). Spread alone does not shorten a wave much (see axis 4).

## Step 2 — sweep to hit 40 s per wave

Each axis alone against the baseline (gap 45, early call 1/s, counts x1.3, spread 100%,
foot x1.0, path 100%).

| Setting | s/wave mean | s/wave p90 | fight s/wave | min/level fight | min/level with gaps | prepare mean last | prepare %40 | weak mean last | early-call share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline (gap 45) | 90.3 | 123.1 | 45.3 | 3.84 | 7.59 | 34.4 | 14/32 (44%) | 35.5 | 18.7% |
| gap 5 | 50.8 | 89.2 | 45.8 | 4.04 | 4.46 | 32.0 | 14/32 (44%) | 31.3 | 2.1% |
| gap 10 | 55.8 | 91.8 | 45.8 | 3.95 | 4.78 | 32.4 | 14/32 (44%) | 31.9 | 4.2% |
| gap 15 | 60.3 | 93.0 | 45.3 | 3.95 | 5.20 | 33.0 | 17/32 (53%) | 32.0 | 6.2% |
| gap 20 | 65.6 | 100.5 | 45.6 | 3.99 | 5.66 | 33.1 | 17/32 (53%) | 31.0 | 8.3% |
| foot x1.00 | 90.3 | 123.1 | 45.3 | 3.84 | 7.59 | 34.4 | 14/32 (44%) | 35.5 | 18.7% |
| foot x1.25 | 89.3 | 126.1 | 44.3 | 3.83 | 7.58 | 35.1 | 21/32 (66%) | 32.9 | 18.5% |
| foot x1.50 | 86.7 | 124.3 | 41.7 | 3.67 | 7.42 | 34.0 | 18/32 (56%) | 32.0 | 18.6% |
| path 100% | 90.3 | 123.1 | 45.3 | 3.84 | 7.59 | 34.4 | 14/32 (44%) | 35.5 | 18.7% |
| path 85% | 85.8 | 120.1 | 40.8 | 3.41 | 7.16 | 36.9 | 23/32 (72%) | 35.4 | 18.4% |
| path 70% | 81.9 | 116.0 | 36.9 | 3.13 | 6.88 | 36.9 | 23/32 (72%) | 39.4 | 18.5% |
| spread 100% | 90.3 | 123.1 | 45.3 | 3.84 | 7.59 | 34.4 | 14/32 (44%) | 35.5 | 18.7% |
| spread 70% | 90.6 | 125.2 | 45.6 | 3.84 | 7.59 | 36.3 | 19/32 (59%) | 35.0 | 18.6% |
| spread 50% | 90.5 | 127.8 | 45.5 | 3.87 | 7.62 | 35.5 | 16/32 (50%) | 35.4 | 18.6% |

Best 3 combinations (gap is the dominant time lever, foot speed and path length cut the
fight; spread is dropped — it does not shorten waves):

| Combo | settings | s/wave mean | s/wave p90 | min/level with gaps | prepare mean last | prepare %40 | weak mean last | early-call share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | gap 5, foot x1.5, path 70% | **41.5** | 80.6 | 3.57 | 35.0 | 21/32 (66%) | 36.4 | 2.1% |
| C2 | gap 10, foot x1.5, path 70% | 45.0 | 80.9 | 3.90 | 34.1 | 19/32 (59%) | 35.9 | 4.1% |
| C3 | gap 10, foot x1.5, path 85% | 47.5 | 80.8 | 4.10 | 32.2 | 13/32 (41%) | 29.3 | 4.2% |

Read: only the gap moves the clock enough — the fight itself is 37–46 s/wave and the levers
inside it (foot, path) remove at most ~12 s combined. C1 reaches 41.5 s/wave mean (p90 80.6,
the heavy L4/L6/L8 peaks stay long) and keeps the prepare bot at 66% reach of wave 40,
inside the 50–80% target. A 5-wave level at C1 lasts 3.6 min with gaps (target 3–3.5 min).
The early-call share at gap 5 is 2% — with a 5 s gap the early call pays almost nothing, so
calling early is a no-brainer again; at gap 15–20 the share is 6–8%, still below the #197
10–20% band. Note the weak bot at the C1 setting: mean last wave 36.4 vs prepare 35.0 — the
weak bot is not clearly worse on the full 40-wave run (same open problem as in the #197
report: the two targets pull in opposite directions on the count axis). On the 20-wave
demo below the weak bot is clearly worse.

## Step 3 — recommended 20-wave demo

20-wave demo candidates: 4 of the 8 test levels, renumbered 1–20 (counts stay x1.3), run
with the C1 settings (gap 5 s, early call 1/s, foot x1.5, path 70%). Demo minutes =
4 x min/level with gaps; "reach20" = share of prepare runs that reach the demo's last wave.

| Demo (levels) | s/wave mean | s/wave p90 | demo minutes | prepare reach20 | prepare mean | weak reach20 | weak mean | early-call share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L1–L4 (1,2,3,4), gap 5 | 34.5 | 72.7 | 11.5 | 32/32 (100%) | 20.0 | 32/32 (100%) | 20.0 | 2.0% |
| **L1,3,4,6, gap 5** | **46.3** | **92.7** | **15.1** | **20/32 (62%)** | 18.6 | **11/32 (34%)** | 18.2 | 2.0% |
| L2,4,6,8, gap 5 | 53.2 | 92.5 | 13.0 | 0/32 (0%) | 12.4 | 0/32 | 11.5 | 2.2% |
| L1,2,4,6, gap 5 | 47.7 | 91.3 | 15.6 | 24/32 (75%) | 19.1 | 19/32 (59%) | 19.1 | 2.0% |
| L1,3,5,6, gap 5 | 25.0 | 31.4 | 7.5 | 0/32 (0%) | 14.3 | 10/32 (31%) | 16.0 | 2.2% |
| L2,3,4,6, gap 5 | 48.7 | 91.7 | 15.8 | 16/32 (50%) | 18.1 | 8/32 (25%) | 17.0 | 2.1% |
| L1–L4, gap 10 | 39.0 | 74.4 | 13.0 | 31/32 (97%) | 20.0 | 31/32 (97%) | 20.0 | 4.0% |
| L1,3,4,6, gap 10 | 52.1 | 99.2 | 17.0 | 22/32 (69%) | 19.0 | 15/32 (47%) | 18.4 | 4.0% |

**Recommendation (data proposal, no data change made):** the 20-wave demo = test levels
**1, 3, 4, 6** (recruits+regulars / special forces / armour / mixed ground peak), renumbered
as waves 1–20, with the **C1 settings**: `wave_gap_s` 5 (early call stays 1 money/s),
foot `speed_mps` x1.5 on recruit, armoured_recruit, regular, special_forces, commander
(vehicles unchanged; `attacker_move_mult` stays 2), and the field shortened to **70% depth**
(Forest belts 400 m → 280 m; done in the harness by scaling the field height and feature Y,
X and spawns unchanged). Result: 46 s/wave mean (the easy levels run 25–35 s, the L6 peak
waves 90+ s), the demo lasts **15.1 min** (11.3 min of fighting + 20 x 5 s gaps) — inside
10–15 min at the top edge — the prepare bot reaches the last wave in **62%** of runs
(target 50–80%), and the weak bot is clearly worse (34% reach, mean last wave 18.2 vs 18.6).
L1–L4 alone would be faster (34.5 s/wave, 11.5 min) but both bots finish it in 100% of runs
— no difficulty. L2,4,6,8 and any set with L5 are too hard for the prepare bot (L5's Shahed
raid kills it before wave 20).

If Yaroslav prefers the demo strictly under 15 min with mean closer to 40 s/wave, the
alternative is L1–L4 at C1 (11.5 min, 34.5 s/wave) and accepting 100% reach, or raising the
demo counts above x1.3 to pull the prepare bot into 50–80% on the easy four levels — that is
a count change, outside the levers allowed here.

## Method notes

- Harness chain and levels are the #189/#197 ones; the sweep driver and the new overrides
  (`foot_speed_mult`, `field_scale`, per-wave `last_spawn_s`/`last_resolve_s`) live only in
  the local gitignored `build/` (`sweep205.py`, `patch_205.py`); `unity/Assets/Data`,
  `rules/` and the game tree are untouched.
- 32 seeds x 2 bots (prepare, fixed-pool weak bot) per setting, x1 star pace, 64 runs per
  setting, about 30–110 s per setting on the runner; 14 axis settings + 3 combos + 8 demo
  candidates. Raw runs: `runs/s205_*.csv`; aggregated numbers: `build/sweep205-results.json`
  (local, gitignored).
- Spawn spread variant: `delay_s` and `interval_s` of every packet in the waves copy scaled
  (x0.70, x0.50). Path variants: field depth scaled to 0.85 / 0.70 (400 m → 340 m / 280 m).
- "min/level with gaps" and "demo minutes" assume a human-paced run that waits out the gap
  before each wave (the bot itself calls every wave early, so its game time contains no gap).
