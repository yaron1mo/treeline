# Endless-wave balance model (issue #83)

Decided by Yaroslav (2026-11-30). The balance test model: endless waves on one map, base upgrades every 5
waves, many strategy combinations, imbalance metrics. This model is also the base of the weekly challenge.
No unit value was changed in this task: the model measures and proposes.

Second iteration (2026-11-30, after PR #85 merged into the integration branch): the model now uses the final
defence roster, the engineering structures, the howitzer support call and `meta_nodes.csv` with the Sim loader
`MetaTree`, and a retuned wave curve so the runs reach wave 15–25 (Claude review of PR #86).

## One command

```
python3 tools/balance/endless_model.py                     # full run (waves + build + search + metrics + report)
python3 tools/balance/endless_model.py --quick             # small test run
python3 tools/balance/endless_model.py --scripted-only     # only the 4 scripted strategies (curve tuning)
python3 tools/balance/endless_model.py --regen-waves       # regenerate endless_waves.csv after a rules change
```

The script makes the endless waves with the current wave generator (`tools/balance/make_waves.py`, fixed
seed), builds the C# harness (`tools/balance/EndlessModel.cs` over `unity/Assets/Scripts/Sim`, Mono `mcs`
when available, else the local dotnet SDK), runs all bots, and writes every run to CSV plus the metrics and
the report to `docs/balance/endless-model/`.

## Rules of the model

1. **Map:** one main map, `Forest belts` (`unity/Assets/Resources/Fields/forest-belts.json`), for all runs.
2. **Endless waves:** `tools/balance/endless_waves.csv` — the current wave generator extended past wave 20
   (30 waves, fixed seed 7). The wave curve of the model (only this curve is tuned, never a unit value):
   waves 1–20 keep the `target_curve.csv` ratio targets, **every wave target is multiplied by
   `target_scale` (0.15)**, and waves past 20 grow by `target_growth_past_20` (1.13) per wave, so new
   attacker types keep joining as the budget grows. Chosen curve: with `target_scale` 0.15 the 4 scripted
   strategies reach mean last wave 20.0–20.4 (band asked: 15–25; at 1.0 they reached only 7.6). The run ends
   when the line falls. Result = the last wave held.
3. **Base points:** the bot earns `points_per_wave` (1) base points per wave held. Points accumulate.
4. **Base upgrades:** every `upgrade_interval_waves` (5) held waves the bot spends its points on base nodes
   in its node order; if it has enough points for 3 nodes it buys 3 (a node is bought only when all its
   `requires` are owned and the points cover its `cost`).
5. **Node costs are balance parameters** and live in the data table `unity/Assets/Data/meta_nodes.csv`
   (PR #85 format, from `docs/design/meta-branches.json` on branch `design/meta-branches`:
   `node, branch, name, tier, requires, cost, effect, target, stat, value, notes`; one row per effect, a node
   may have several rows; start: cost = tier, 1–4). The model reads the table through the Sim's
   `MetaTree` (`MetaTree.Parse` / `CanBuy` / `Apply`), so node effects are real: `stat_percent` / `stat_add`
   change the live unit table, `slot` adds squad/recon slots, `unlock` opens a unit, `none` is a UI/meta
   effect not in the Sim yet. The test tells if a node is too strong or too weak for its cost (metric 3).
6. **Howitzer call:** available from wave 1, not a node (`howitzer_from_wave` 1). The model calls
   `Battle.TryCallSupport("howitzer", x, y)` on the attacker closest to the line whenever the data cooldown
   is over; delay, rounds, spread, blast and cooldown are the `units.csv` row `howitzer`, not model numbers.
   (Meta node `i4` unlocks the howitzer in the tree, but in this model the call is free from wave 1 per
   rule 6, so `i4` measures as a no-op.)
7. **Units:** read from `unity/Assets/Data/units.csv` (`side=defence`, placeable = not a `support_call` row),
   so new units join without a code change. A unit that an `unlock` node opens (marksman, Igla, Stugna,
   machine gun, sniper, FPV, EW station, fibre FPV, the UGVs) is locked until the bot buys that node; the
   squad lists up to 8 units, `base_slots` (6) are placed at the start and the rest are reserve that join
   when a slot node (a1/a8) is bought; recon drones are limited by `base_recon_slots` (1, d10 adds one).
   **Fortifications:** the `fort` column of a run builds that many engineering structures at the start —
   trench, then wire, then hedgehog — via `Battle.TryBuild` (`obstacles.csv` buildable rows).

Model parameters (points, intervals, line health for the longer run, `target_scale`, search sizes, seeds)
are in `tools/balance/endless_rules.csv`, not in code. `line_health` 90 = the `battle_rules.csv` 60 (set for a
20-wave run) scaled to 30 waves; `battle_rules.csv` itself is unchanged.

## Strategies (bots)

- 4 scripted strategies, each on `scripted_seeds` (5) fixed seeds: `infantry_fort` (rifle squads, grenadier,
  anti-tank, mortar, air defence + 3 fortifications; assault branch first), `drones_fpv` (bomber + recon
  drone, FPV/EW via the drone branch), `artillery_recon` (mortars, anti-tank, recon; intelligence branch),
  `mixed` — each with a scripted squad and node order.
- Random search: `random_runs` (300) random squads (6–8 units from the placeable defence rows) + random node
  orders, fixed seeds (search seed 83).
- Evolutionary step: `evo_generations` (3) generations of `evo_population` (300) runs; the best
  `evo_keep_share` (20%) carry over, the rest are mixed (squad and node order per position from either
  parent) and mutated (unit swap, node move, fortification count).
- Ablation: for every node, the best scripted strategy with the node (and its requires) first in its node
  order vs the same order without the node, `ablation_seeds` (16) seeds each — 16 so the noise is below
  ±0.5 wave.
- Every run is written to `docs/balance/endless-model/runs.csv`:
  `run_id, phase, strategy, seed, squad, node_order, fort, last_wave, points_left, nodes_bought,
  cost_spent, line_damage, defenders_left, howitzer_damage, error` (plus per-unit stats in `units.csv`).

## Imbalance metrics (report)

The full report with all tables is in `docs/balance/endless-model/report.md` (regenerated by the command);
the CSVs are `strategy_spread.csv`, `pick_rates.csv`, `node_value.csv`, `unit_damage_per_cost.csv`.

1. Spread of the last wave between the 4 scripted strategies (flag if the best is more than 30% above the others).
2. Pick rate of each unit and each node in the top 10% runs (flag "always" > 90% and "never" < 5%).
3. Node value per point: (last wave with the node − without it, ablation) / cost; outliers flagged.
4. Unit damage per cost (damage dealt / build cost placed, over all runs); outliers flagged.
5. The ONE largest imbalance, with a proposed single change — see section 5 of `report.md`.

### First report (2026-11-30, second run on the #85 roster; 2180 runs, 339 s, fixed seeds; full tables in `report.md`)

Runs: 20 scripted + 300 random + 3×300 evo + 960 ablation (30 nodes × 16 seeds × 2).

- Search: mean last wave random 18.72 → evo1 19.39 → evo2 19.69 → evo3 20.06; scripted 20.2; best run 30 (cap).
- **1. Strategy spread: no flag.** Mean last wave: drones_fpv 20.4, infantry_fort 20.2, mixed 20.2,
  artillery_recon 20.0 (best is 2% above the lowest).
- **2. Pick rates (top 122 of 1220 runs):** nodes `a3` 0.98, `a2` 0.96, `d1` 0.96, `a1` 0.93 = "always";
  `a10` 0.02, `a9` 0.03, `d6` 0.03, `d9` 0.03, `i6` 0.04 = "never" (tier-4 and late tier-3 nodes: the runs end
  before the points and requires allow them). Units: `recon_drone` 0.89, `rifle_squad` 0.74 lead; no unit is
  "always" or "never".
- **3. Node value per point (ablation, 16 seeds):** median 0.062 waves per point. Too strong for cost
  (> 3× median): `a1` 0.81, `a3` 0.63, `d3` 0.38, `d1` 0.31, `i5` 0.31, `a7` 0.25, `a4` 0.19, `i10` 0.19.
  Too weak (< −0.5): `d2` −1.06 (bomber +1 bomb, cost 1), `i4` −0.94 (howitzer unlock — a no-op in this model
  by rule 6, so this is the wasted point).
- **4. Unit damage per cost:** median 0.207. `ugv_mg` 2.87 (**13.9×**, but a small sample: 3 units placed,
  450 cost), `marksman` 2.14 (10.3×, 190 units), `rifle_squad` 2.00 (9.6×), `sniper` 1.15 (5.6×),
  `ugv_grenade` 0.95 (4.6×), `grenadier` 0.79 (3.8×), `fpv_operator` 0.42 (2.0×); low outliers:
  `bomber_operator` 0.089 (0.43×), `mortar` 0.030 (0.14×). `air_defence`, `igla`, `recon_drone`,
  `ew_station` fired no shots: at the eased curve no helicopter appears in waves 1–30, so the air game is
  not exercised by this curve (open point for the next iteration).
- **5. The ONE largest imbalance: `ugv_mg` damage per cost 2.87 = 13.9× the median 0.207** (deviation score
  13.9; small sample, 3 units). **Proposed single change: change one value of `ugv_mg` in
  `unity/Assets/Data/units.csv` (damage 6 or build_cost 150) in the next balance pass and re-run
  `python3 tools/balance/endless_model.py`** — not applied in this task (this task measures and proposes
  only). Runner-ups: `marksman` 10.3× and `rifle_squad` 9.6× damage per cost (large samples); node `a1`
  0.81 and `a3` 0.63 waves per point at cost 1 (proposal: cost 1 → 2, re-measure).

## Files

| File | What |
| --- | --- |
| `tools/balance/endless_model.py` | the one command: waves, build, search, metrics, report |
| `tools/balance/EndlessModel.cs` | the harness: one endless run per row of a runs CSV, over Treeline.Sim |
| `tools/balance/endless_rules.csv` | model parameters (points, intervals, `target_scale`, seeds, search sizes) |
| `tools/balance/endless_waves.csv` | generated endless waves (30, past wave 20), fixed seed 7, curve × 0.15 |
| `unity/Assets/Data/meta_nodes.csv` | base nodes (PR #85 format; the model reads them through `Sim/MetaNodes.cs` `MetaTree`) |
| `docs/balance/endless-model/` | runs.csv, units.csv, metric CSVs, report.md (generated) |

Notes: nodes with effect `none` (i1–i3, i5–i8, i10, a6, d4) are bought and recorded but have no Sim effect yet;
their ablation measures the point they spend. `i4` is a no-op here by rule 6 (the howitzer call is free from
wave 1). Air-defence units never fire at this curve (no helicopter in waves 1–30). No unit value, rule or
wave table of the game was changed: only the model's own curve (`target_scale` in `endless_rules.csv`) was
tuned.
