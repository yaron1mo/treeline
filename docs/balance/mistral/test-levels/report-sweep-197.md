# Night sweep of the 8 test levels — issue #197

Sweep after #189 (PR #194). Same setup as #189: Forest belts, the 8 test levels of 5 waves
(`waves.csv`), 32 seeds, x1 star pace, fort = 6, two bots per setting — the **prepare** bot
(the strong bot) and the **fixed-pool** bot (the weak bot, "dumb" in report-189.md). Each axis
was varied alone against the #189 baseline (`early_call_money_per_s` 3, attacker count x1.0,
`wave_income` 180, `wave_gap_s` 30), then the best 3 combinations were run. **No game data file
is changed**: every override is a harness-only copy (variant rules/waves CSVs in the local
`build/` folder; the `early_call_money_per_s` and `wave_gap_s` overrides were added to the
local harness build only). Raw runs: `runs/s197_*.csv`.

Baseline check: the sweep reproduces #189 — prepare bot 40.00 mean / 40 max, 32/32 runs reach
wave 40, weak bot 39.5, early call pays 36.6% of income (report-189.md: 37%), a level takes
3.7 min of fighting, 6.2 min with the 30 s gaps.

Targets from the issue: prepare bot reaches wave 40 in 50–80% of runs; weak bot mean last wave
20–30; early call pays 10–20% of income; a 5-wave level closer to 10 min of real time with gaps.

Metrics per setting: prepare mean/max last wave and share of runs that reach wave 40 (%40),
weak bot mean last wave, early-call share (early-call money / all money earned, prepare bot),
minutes per level = mean over the 8 levels and 32 runs, "fight" = game time only, "with gaps"
= fight + 5 x wave_gap_s.

## Axis 1 — `early_call_money_per_s` (others at baseline)

| money/s | prepare mean | max | %40 | weak mean | early-call share | min/level fight | min/level with gaps |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 38.19 | 40 | 24/32 (75%) | 35.94 | 0.0% | 3.7 | 6.2 |
| 1 | 39.62 | 40 | 31/32 (97%) | 37.75 | 12.2% | 3.8 | 6.3 |
| 2 | 40.00 | 40 | 32/32 (100%) | 38.62 | 24.4% | 3.7 | 6.2 |
| 3 (base) | 40.00 | 40 | 32/32 (100%) | 39.53 | 36.6% | 3.7 | 6.2 |

Only this axis moves the early-call share into the 10–20% target: **1 money/s pays 12.2%**.
The price is a small loss of income, so the bots get slightly weaker (prepare 97% instead of
100%, weak 37.8 instead of 39.5). 0 money/s makes the early call free and the bots weakest
(prepare 75%), but then the early call pays nothing — not a choice, a no-brainer.

## Axis 2 — attackers per wave (count multiplier on waves.csv, others at baseline)

| multiplier | prepare mean | max | %40 | weak mean | early-call share | min/level fight | min/level with gaps |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1.0 (base) | 40.00 | 40 | 32/32 (100%) | 39.53 | 36.6% | 3.7 | 6.2 |
| 1.3 | 36.56 | 40 | 20/32 (62%) | 36.88 | 37.1% | 3.5 | 6.0 |
| 1.6 | 29.62 | 40 | 8/32 (25%) | 25.44 | 37.9% | 3.1 | 5.6 |
| 2.0 | 25.69 | 40 | 4/32 (12%) | 22.06 | 38.2% | 2.7 | 5.2 |

This is the only axis that makes the levels harder for both bots. **x1.3 puts the prepare bot
into the 50–80% target (62%)**. The weak bot only drops into the 20–30 target at x1.6 (25.4)
— but then the prepare bot falls to 25%, below the 50% floor. More attackers do **not** make
the levels longer: fight time even shrinks (runs die earlier, waves hit the 240 s cap).

## Axis 3 — `wave_income` (others at baseline)

| income | prepare mean | max | %40 | weak mean | early-call share | min/level fight | min/level with gaps |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 120 | 39.91 | 40 | 30/32 (94%) | 37.00 | 48.9% | 3.9 | 6.4 |
| 150 | 39.41 | 40 | 30/32 (94%) | 38.25 | 41.8% | 3.7 | 6.2 |
| 180 (base) | 40.00 | 40 | 32/32 (100%) | 39.53 | 36.6% | 3.7 | 6.2 |

Income is nearly saturated (as #189 already showed): cutting it to 120–150 barely weakens the
bots, it only makes the early-call share worse (42–49%). Keep `wave_income` at 180.

## Axis 4 — `wave_gap_s` (others at baseline)

| gap s | prepare mean | max | %40 | weak mean | early-call share | min/level fight | min/level with gaps |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 40.00 | 40 | 32/32 (100%) | 38.62 | 24.4% | 3.7 | 5.4 |
| 30 (base) | 40.00 | 40 | 32/32 (100%) | 39.53 | 36.6% | 3.7 | 6.2 |
| 45 | 38.50 | 40 | 28/32 (88%) | 38.47 | 55.1% | 3.5 | 7.2 |

The gap is the length lever: 45 s adds 1.25 min per level of real time (6.2 → 7.2 min with
gaps). Alone it also makes the early call pay 55% of income, so it must be combined with
`early_call_money_per_s` 1 (then the share is ~19%, inside the target). Fight time does not
change with the gap.

## Top 3 combinations

| combo | settings | prepare mean | max | %40 | weak mean | early-call share | min/level fight | min/level with gaps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | money/s 1, count x1.3, gap 30 | 34.41 | 40 | 19/32 (59%) | 33.88 | 12.4% | 3.3 | 5.8 |
| C2 | money/s 1, count x1.6, gap 45 | 29.91 | 40 | 9/32 (28%) | 24.34 | 18.9% | 3.2 | 7.0 |
| C3 | money/s 1, count x1.3, gap 45 | 34.56 | 40 | 17/32 (53%) | 35.41 | 18.6% | 3.3 | 7.0 |

Confirmation run outside the top 3: money/s 1, count x1.45, gap 45 → prepare 35.31, 17/32
(53%), weak 35.12, early-call share 18.6%, 7.1 min/level with gaps (same picture as C3).

| target | C1 | C2 | C3 |
| --- | --- | --- | --- |
| prepare 50–80% reach wave 40 | 59% yes | 28% no | 53% yes |
| weak mean 20–30 | 33.9 no | 24.3 yes | 35.4 no |
| early call 10–20% of income | 12.4% yes | 18.9% yes | 18.6% yes |
| level closer to 10 min with gaps | 5.8 min | 7.0 min | 7.0 min |

No tested setting meets all four targets at once: the weak bot mean only falls into 20–30 at
count x1.6, which pushes the prepare bot below the 50% floor. The count multiplier has a cliff
between x1.45 (weak 35.1) and x1.6 (weak 25.4).

## Recommended setting (plain words)

Set **`early_call_money_per_s` to 1**, keep **`wave_income` at 180**, raise **`wave_gap_s` to
45 seconds**, and raise **every attacker count in the levels by about 1.3x** (combo C3). With
that setting the prepare bot reaches the last wave in about half of the runs (53%, target
50–80%), the early call pays about 19% of the income (target 10–20%, so waiting out the gap is
a real choice), and a level takes about 7 minutes of real time with the gaps (the heavy levels
L4/L6/L8 reach 9–11 min; baseline was 6.2 min average). The weak bot still averages wave 35,
above the 20–30 target — reaching that needs about 1.6x attackers, which drops the prepare bot
to 28%, so the two targets pull in opposite directions on this axis. If length matters more
than the weak bot, C3 is the pick; if the early-call share should sit in the middle of the
range, C1 (gap 30 s) pays 12% but levels stay at 5.8 min.

## Method notes

- Harness and levels are the #189 ones (`test_levels.py` chain, `waves.csv` 8 levels x 5 waves,
  Forest belts). The sweep driver and the two new rule overrides live only in the local
  gitignored `build/` folder (`sweep197.py`, `patch_197.py`); `unity/Assets/Data`, `rules/` and
  the game tree are untouched.
- Each setting ran 32 seeds x 2 bots (prepare, fixed-pool weak bot) at x1 star pace, 64 runs,
  about 40–60 s per setting on the runner; 14 settings in total plus 1 confirmation run.
- Count multiplier: every `count` in waves.csv scaled and rounded to the nearest whole attacker
  (minimum 1). `wave_income` used the existing `economy_wave_income` harness override.
- "min/level with gaps" assumes a human-paced run that waits out the full gap between waves
  (the bot itself calls every wave early, so its game time has no gap time).
