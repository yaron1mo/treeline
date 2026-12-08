# Tree balance by builds — issue #174

Proposal only. No data file is changed. Measured on the #171 waves and rules: `waves.csv`
(40 waves, waves.md v1), `rules-base.csv` (star economy, `node_cost_formula` = 2×row−1),
`meta_nodes.csv` (the #171 test tree), map Forest belts, line health 60, fort=6 structures
on the coming lanes, smart WaveShop bot.

Method: the #148 harness extended by #171 (`harness/make_harness_171.py`) plus two #174
model-only extensions (`harness/make_harness_174.py`): a `loadout` runs.csv column (a fixed
set of nodes granted free at wave 1 — value without the economy) and strategy `plan`
(a saving bot: at every 5-wave checkpoint it buys only the next plan target and stops at
the first target it cannot afford — no greedy spending). Driver: `tree_builds.py`.
Raw runs: `runs/*.csv`, aggregates: `runs/summary/*.csv`, `runs/evo_history.csv`,
`runs/evo_confirm.csv`.

## Verdict table

| Question | Answer |
| --- | --- |
| Are several different builds close to the top? | Yes — healthy. The evo top 10 confirm at 13.56–13.84 mean last wave on 32 new seeds (spread 0.28 waves); no single build is far ahead. |
| Nodes too strong (early in almost every top build, big in loadout) | `a3` Fire discipline (loadout single +2.31 waves, mean position 7.6/23), `d7` Recon optics 1 (position 4.2, pairs with a3/a6 give +4.7/+5.0), `d6` Recon slot (position 4.0), `i6` Sniper and `i7` Mortar ammo (positions 7.1/7.3). Proposal: a3 effect 15% → 10% or move to row 4 (cost 7); d7 sight +15% → +10%; d6 cost 3 → 4. |
| Nodes too weak (in no top build early + weak in loadout) | The whole drone combat path `d1→d2→d4→d5` (path loadout −0.38, singles ≤ +0.03, `d5` Fibre-optic FPV position 15.3) and the intel info nodes `i2/i3/i4` (loadout ≈ 0, positions 13.5–14.2). Proposal: d5 cost 7 → 5 or add +10% FPV damage at d4; i4 Howitzer is bought mid-build in the top plans (position 13.5) — acceptable; i2 stays a flavour node (already ~0 in #171). |
| Branch balance | Assault is the strongest branch by far alone (branch loadout +1.59, best fixed plan rush_a3 13.47 at x1); drones alone is weak (+0.40) but its recon nodes (d6/d7/d8) are the force multipliers in the best mixed builds; intelligence alone ≈ base (−0.19). Best build that starts in each branch vs overall: assault 13.66–13.72, drones 13.69–13.84, intelligence 13.56 (evo top 10, 32 seeds) vs best fixed plans 13.47 (x1) / 13.47 (x5) — all branches can reach the top once builds mix rows, but only assault does it alone. |
| Saving vs greedy | Saving plans match or beat the greedy #171 bot: best plan 13.47 vs greedy 13.38 (x1, 32 seeds, #171 base). The greedy bot's "buy everything ASAP" hides the deep-node value, as suspected. |

## 1. Loadout test (value without the economy)

Fixed node sets granted free at wave 1, 32 seeds each, x1 star pace, plan strategy with an
empty plan (nothing is ever bought). Loadouts include the requires chain of every node
("once owned" means the path to it is owned). Base (no nodes): mean 11.44, median 11.

Full table: `runs/summary/loadout_x1.csv`. Delta = mean last wave − base.

| Set | Mean | Median | Delta |
| --- | --- | --- | --- |
| base | 11.44 | 11 | — |
| single_a1 Rifleman II (row 1) | 13.59 | 13 | +2.15 |
| single_a2 Grenadier school | 13.56 | 13 | +2.12 |
| single_a3 Fire discipline | 13.75 | 13.5 | +2.31 |
| single_a5 Machine gunner | 12.66 | 12 | +1.22 |
| single_a6 Robotic platforms | 13.16 | 12.5 | +1.72 |
| single_a7 Engineering training | 12.50 | 12 | +1.06 |
| single_a8 Prepared positions | 13.09 | 12 | +1.65 |
| single_d1 Bomber | 11.09 | 11 | −0.35 |
| single_d2 Improvised FPV | 11.00 | 10.5 | −0.44 |
| single_d3 EW station | 11.12 | 11 | −0.32 |
| single_d4 Factory FPV | 11.28 | 11 | −0.16 |
| single_d5 Fibre-optic FPV | 11.47 | 11 | +0.03 |
| single_d6 Recon slot | 10.94 | 11 | −0.50 |
| single_d7 Recon optics 1 | 11.66 | 11 | +0.22 |
| single_d8 Recon optics 2 | 12.59 | 12 | +1.15 |
| single_i2 Next wave composition | 11.59 | 11 | +0.15 |
| single_i4 Howitzer call | 11.09 | 11 | −0.35 |
| single_i6 Sniper | 11.22 | 11 | −0.22 |
| single_i8 Mortar crew | 11.41 | 11 | −0.03 |
| path_assault (a1→a2→a3) | 13.41 | 13 | +1.97 |
| path_drones (d1→d2→d4→d5) | 11.06 | 11 | −0.38 |
| path_intel (i2→i4) | 11.16 | 11 | −0.28 |
| path_intel_deep (i2→i7→i8) | 11.28 | 11 | −0.16 |
| branch_assault (all 8) | 13.03 | 12.5 | +1.59 |
| branch_drones (all 8) | 11.84 | 11 | +0.40 |
| branch_intelligence (all 7) | 11.25 | 11 | −0.19 |
| pair_a3_d8 | 16.47 | 17.5 | +5.03 |
| pair_a6_d8 | 16.22 | 16 | +4.78 |
| pair_a3_d7 | 16.12 | 18 | +4.68 |
| pair_a6_i5 (= a6 + i2/i4/d7/i5) | 15.78 | 15.5 | +4.34 |
| pair_a3_i5 (= a3 + i2/i4/d7/i5) | 15.56 | 15 | +4.12 |
| pair_a8_d8 | 15.16 | 15.5 | +3.72 |
| pair_a6_d4 | 14.31 | 14.5 | +2.87 |
| pair_d8_i8 | 11.97 | 11.5 | +0.53 |
| pair_d4_i8 | 10.75 | 11 | −0.69 |

Reading: the assault branch carries the damage (+15% all ground units at a3 is the single
biggest lever). The drone combat path alone does nothing (the waves have few attacker
drones before wave 16, and EW barely matters) — its real value is the recon line
(d6→d7→d8), which multiplies the assault branch (a3+d8 = +5.03 together vs +2.31/+1.15
alone). Intelligence alone is invisible at this economy.

## 2. Build plans with saving (plan strategy)

9 fixed plans × x1/x5 star pace, 32 seeds, plan strategy, fort=6. Full table:
`runs/summary/plans_x1.csv`, `plans_x5.csv`.

| Plan | x1 mean | x1 median | x5 mean | x5 median |
| --- | --- | --- | --- | --- |
| rush_a3 (a1→a2→a3) | 13.47 | 12.5 | 13.31 | 13 |
| cheap_first (rows 1→4) | 13.22 | 12 | 13.44 | 12 |
| balanced (round-robin rows) | 12.53 | 12 | 13.47 | 12 |
| first_assault | 12.53 | 11 | 12.88 | 11 |
| first_intelligence | 11.12 | 11 | 12.28 | 11 |
| rush_i8 (i2→i7→i8) | 11.44 | 11 | 11.44 | 11 |
| rush_d5 (d1→d2→d4→d5) | 11.44 | 11 | 11.44 | 11 |
| rush_d8 (d6→d7→d8) | 11.31 | 11 | 11.31 | 11 |
| first_drones | 10.94 | 11 | 11.25 | 11 |

Reading: rushing the row-4 drone nodes is worthless at both economies (≈ base 11.44).
The best fixed plans put assault row-1/2 nodes and cheap nodes first. Saving works: the
best plans (13.47) beat the greedy #171 bot (13.38, x1).

## 3. Evolutionary search for the strongest builds

Population 40, 15 generations, fitness = mean last wave held on seeds 1–16, plan strategy,
x1, fort=6; genome = a node order; OX crossover + swap/move mutation, elitism 4, tournament 3.
Seeded with the 9 fixed plans + random orders. History: `runs/evo_history.csv`. The top 10
of the last generation were confirmed on 32 new seeds (101–132): `runs/evo_confirm.csv`.

| Rank | Confirm mean (32 new seeds) | First 6 nodes of the plan |
| --- | --- | --- |
| 0 | 13.62 | a8>d7>i4>d4>a5>d8 |
| 1 | 13.72 | a4>a8>d6>d7>i6>a3 |
| 2 | 13.72 | d6>d2>a3>d7>i6>i7 |
| 3 | 13.66 | a4>d8>d6>a3>a6>d7 |
| 4 | 13.72 | a4>a8>d6>d7>i6>a3 |
| 5 | 13.66 | a4>d6>i4>a3>a8>d7 |
| 6 | 13.69 | d8>d7>i7>a3>i6>d6 |
| 7 | 13.81 | d8>a6>d6>d7>i6>i5 |
| 8 | 13.84 | d3>d6>a3>d7>i6>i7 |
| 9 | 13.56 | i7>a4>d8>a3>a6>d7 |

Healthy: 10 different orders, all within 0.28 waves. Mean position of a node across the
top 10 (1 = bought first): d6 4.0, d7 4.2, i6 7.1, i7 7.3, a3 7.6, a5 8.1, a4 8.7, a6 9.1 —
then a long tail (a1 16.1, i2 20.8 last). The strongest builds open the recon line
(d6→d7) and the cheap combat nodes (a3/a5/i6/i7) early, and leave the drone combat path
(d1/d2/d4/d5) and the info nodes (i2/i3) for last.

## 4. Balance verdict

- **Too strong:** `a3` Fire discipline (+15% damage to all ground units for 5 stars — the
  biggest single lever, +2.31 waves alone, early in 8/10 top builds) and the recon line
  `d6`/`d7` (sight +15% for everything, early in all top builds, and the a3×d7/d8 pairs are
  the strongest loadouts). Proposal: a3 → +10% damage or row 4 (cost 7); d7 → +10% sight;
  d6 cost 3 → 4.
- **Too weak:** the drone combat path `d1→d2→d4→d5`, especially the row-4 `d5`
  Fibre-optic FPV (cost 7, loadout +0.03 alone, last-third in every top build) — the
  marquee deep node Yaroslav asked about is currently worth nothing. Proposal: d5 cost
  7 → 5, or make EW actually stop FPVs (d3 then matters) and/or add a damage effect at d4.
  The intel info nodes `i2`/`i3` measure ≈ 0 (same as #171) — acceptable as flavour, no
  change proposed.
- **Per branch, best build starting in it (evo top 10, 32 seeds) vs best overall:**
  assault start 13.66–13.72, drones start 13.69–13.84, intelligence start 13.56; best
  fixed plans 13.47 (x1) / 13.47 (x5). All branches reach the top with a mixed build, but
  only assault does it alone — the tree is assault-heavy; the drones branch only pays off
  through its recon line, not its combat line.

## Open questions for Yaroslav

1. The recon line (d6/d7/d8) is a global sight buff — it strengthens every branch. Keep
   it in drones, or move it to intelligence as a shared recon branch?
2. d5 Fibre-optic FPV is the row-4 drone node and measures ~0. Cheaper (cost 5), stronger
   (damage), or wait until EW actually stops FPVs in the Sim?
