# Endless-wave balance model (issue #83)

Decided by Yaroslav (2026-11-30). The balance test model: endless waves on one map, base upgrades every 5
waves, many strategy combinations, imbalance metrics. This model is also the base of the weekly challenge.
No unit value was changed in this task: the model measures and proposes.

Iterations: run 1 (first model, 1700 runs), run 2 (on the #85 roster, curve eased to `target_scale` 0.15,
PR #86), run 3 (2026-11-30, **the rules of Yaroslav 2026-11-30 22:21**, rebased on the integration branch
with #85 and #88): start from zero, the slow wave ramp at `target_scale` 1.0, the #88 battle economy
(money per wave, buying and upgrading between waves, veterans) with the shared `tools/balance/WaveShop.cs`
bot, engineering structures in every strategy, 40 waves so the ramp reaches its last types (helicopter and
modern tank from wave 31).

## One command

```
python3 tools/balance/endless_model.py                     # full run (waves + build + search + metrics + report)
python3 tools/balance/endless_model.py --quick             # small test run
python3 tools/balance/endless_model.py --scripted-only     # only the 4 scripted strategies (curve tuning)
python3 tools/balance/endless_model.py --regen-waves       # regenerate endless_waves.csv after a rules change
```

The script makes the endless waves with the current wave generator (`tools/balance/make_waves.py`, fixed
seed, the `unlock=` schedule from the rules), builds the C# harness (`tools/balance/EndlessModel.cs` +
`tools/balance/WaveShop.cs` over `unity/Assets/Scripts/Sim`, Mono `mcs` when available, else the local
dotnet SDK), runs all bots, and writes every run to CSV plus the metrics and the report to
`docs/balance/endless-model/`. A full run is 2180 runs and takes about 20 minutes on 12 cores.

## Rules of the model

1. **Map:** one main map, `Forest belts` (`unity/Assets/Resources/Fields/forest-belts.json`), for all runs.

2. **Endless waves:** `tools/balance/endless_waves.csv` — the current wave generator extended past wave 20
   (40 waves, fixed seed 7). Waves 1–20 keep the `target_curve.csv` ratio targets, waves past 20 grow by
   `target_growth_past_20` (1.13) per wave, and every target is multiplied by `target_scale` (**1.0**,
   Yaroslav 2026-11-30: the slow ramp, not a smaller budget, makes the start slow). The ramp
   (`unlock=` in `endless_rules.csv`, passed to `make_waves.py`; Yaroslav's start plan — the measured first
   appearances are within the allowed 1–2 wave shift; `armoured_recruit` comes with #90 and is not in
   `units.csv` yet):

   | Waves | Attacker types (first appearance measured) |
   | --- | --- |
   | 1–5 | recruit (wave 1) only |
   | 6–10 | + regular (6), special_forces (7) |
   | 11–15 | + recon_uav (12) |
   | 16–20 | + motorbike (16), buggy (17), enemy fpv (18) |
   | 21–25 | + van (21), mrap (22), old_tank (23) |
   | 26–30 | + ifv (26), one_way_drone (27) |
   | 31–35 | + helicopter (31), modern_tank (32) |
   | 36–40 | mixes, growing budget |

   The enemy drone types have no price in the cost model (`model.json` was fit without them), so the model
   caps them (`caps=` rule: `one_way_drone:2, fpv:6, recon_uav:6`) — otherwise the generator would add them
   for free. Past about wave 32 the generator saturates (the single-type curves plateau and the 1.35
   growth rule binds), so waves 33–40 are the maximal mix; runs end before that. The run ends when the
   line falls. Result = the last wave held.

3. **Base points:** the bot earns `points_per_wave` (1) base points per wave held. Points accumulate.

4. **Base upgrades:** every `upgrade_interval_waves` (5) held waves the bot spends its points on base nodes
   in its node order; if it has enough points for 3 nodes it buys 3 (a node is bought only when all its
   `requires` are owned and the points cover its `cost`). The wave of every purchase is logged.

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
   (Meta node `i4` also unlocks the howitzer in the tree, but in this model the call is free from wave 1 per
   rule 6, so `i4` measures as a wasted point — see the report.)

7. **Units and start from zero (Yaroslav 2026-11-30):** units are read from `unity/Assets/Data/units.csv`, so
   new units join without a code change. No base node is bought at the start; the squad starts with
   **only the base units** (`base_units` in `endless_rules.csv`: `rifle_squad`, `grenadier`,
   `bomber_operator`, plus `recon_drone` in its special recon slot) in **4 slots** (`base_slots`). Every
   other defender needs its `unlock` node bought (the `MetaTree` locks them at the start) or an upgrade path
   from a base unit. Units in `units.csv` that are neither base, nor unlock targets, nor on a path — in the
   current data **`mortar`, `anti_tank`, `air_defence`** — are listed in the report, not invented (Yaroslav:
   if `meta_nodes.csv` has no unlock node for one of them, list it). **Money and upgrades between waves
   (#88):** the run starts with `battle_rules.csv` `start_budget` (250), `Battle.PayWave()` pays
   `wave_income` (100) + kill rewards after every held wave and gives XP (veterans: a veteran at 0 hp is
   wounded, not killed), and the `WaveShop` bot buys units of its slot types and upgrades placed units along
   their `requires` paths (`Battle.TryUpgrade`, veteran discount included) between waves — only to steps a
   bought unlock node opened, so upgrades never bypass the meta tree. **Fortifications:** every strategy
   places engineering structures: the `fort` column of a run builds that many structures (trench, wire,
   hedgehog, in this order) beside the lanes via `Battle.TryBuild`, topped up after every held wave.

Model parameters (points, intervals, base units, slots, line health for the longer run, `target_scale`, the
ramp, caps, search sizes, seeds) are in `tools/balance/endless_rules.csv`, not in code. `line_health` 120 =
the `battle_rules.csv` 60 (set for a 20-wave run) scaled to 40 waves; `battle_rules.csv` itself is unchanged.

## Strategies (bots)

- 4 scripted strategies, each on `scripted_seeds` (5) fixed seeds, each with the base units first in its
  squad: `infantry_fort` (rifle squads, grenadier, bomber + recon; assault branch first; 3 fortifications),
  `drones_fpv` (bomber operators + recon; drone branch, FPV/EW), `artillery_recon` (howitzer from wave 1 +
  bomber/recon; intelligence branch — note: `mortar` has no unlock node in the current data, see rule 7),
  `mixed`.
- Random search: `random_runs` (300) random squads (the 4 starting slots drawn from the base units, then
  reserve from all playable types) + random node orders, fixed seeds (search seed 83).
- Evolutionary step: `evo_generations` (3) generations of `evo_population` (300) runs; the best
  `evo_keep_share` (20%) carry over, the rest are mixed (squad and node order per position from either
  parent) and mutated (unit swap, node move, fortification count).
- Ablation: for every node, the best scripted strategy with the node (and its requires) first in its node
  order vs the same order without the node, `ablation_seeds` (16) seeds each — 16 so the noise is below
  ±0.5 wave.
- Every run is written to `docs/balance/endless-model/runs.csv`:
  `run_id, phase, strategy, seed, squad, node_order, fort, last_wave, points_left, nodes_bought,
  cost_spent, line_damage, defenders_left, howitzer_damage, error, earned, bought, upgraded, veterans,
  wounded, fallen, upgrades` — `nodes_bought` and `upgrades` carry the wave (`id@wave`, report item 4) —
  plus per-unit stats in `units.csv`.

## Imbalance metrics (report)

The full report with all tables is in `docs/balance/endless-model/report.md` (regenerated by the command);
the CSVs are `strategy_spread.csv`, `pick_rates.csv`, `node_value.csv`, `unit_damage_per_cost.csv`,
`purchase_waves.csv`.

1. Spread of the last wave between the 4 scripted strategies (flag if the best is more than 30% above the others).
2. Pick rate of each unit and each node in the top 10% runs (flag "always" > 90% and "never" < 5%).
3. Node value per point: (last wave with the node − without it, ablation) / cost; outliers flagged.
4. Unit damage per cost (damage dealt / build cost placed, over all runs); outliers flagged.
5. The ONE largest imbalance, with a proposed single change — see section 5 of `report.md`.
6. Plus (Yaroslav 2026-11-30): the last wave of each strategy (metric 1 table) and at which wave each unit
   upgrade and each base node was bought (report section 0b / `purchase_waves.csv`).

### Report of run 3 (2026-11-30, 2180 runs, 1270 s, fixed seeds; full tables in `report.md`)

Runs: 20 scripted + 300 random + 3×300 evo + 960 ablation (30 nodes × 16 seeds × 2). Search: mean last wave
random 16.71 → evo1 17.33 → evo2 17.98 → evo3 18.32; scripted 18.8; best run 29.

- **1. Strategy spread: no flag.** Mean last wave: artillery_recon 20.6, infantry_fort 20.0, mixed 17.6,
  drones_fpv 17.0 (best is 21% above the lowest; the flag is >30%).
- **2. Pick rates (top 122 of 1220 runs):** units `rifle_squad` 1.00 and `recon_drone` 0.98 = "always"
  (base units — every squad starts with them by rule 7, so this is by construction; the signal is among the
  gated units): `sniper` 0.008, `igla` 0.00, `fpv_fibre_operator` 0.00, `ew_station` 0.016, `ugv_mg` 0.016 =
  "never". Nodes: `d1` 0.99, `a2` 0.98, `a1` 0.93, `i4` 0.91 = "always"; `a10` 0.00, `d9` 0.00, `a9` 0.016,
  `d6` 0.041, `d7` 0.049 = "never" (tier-4 and late nodes: the runs end before the points and requires allow
  them).
- **3. Node value per point (ablation, 16 seeds; median −0.062 — the base strategy is already the best
  scripted one, so a wasted point shows as negative):** strongest for cost: `a2` (Body armour) **4.13**,
  `i1` 3.75, `d1` 3.56, `a3` 3.38, `a4` 3.03 waves per point. Weakest (flag < −0.5): `i4` −3.56 (howitzer
  unlock — a no-op by rule 6, the point is wasted), `d8` −2.69 (EW station), `i5` −1.92, `d4` −1.91,
  `a1` −1.69, `a8` −1.25, `a6`/`i10` −1.13, `d5` −1.03 (these are mostly `none`-effect nodes: they spend a
  point and do nothing in the Sim yet).
- **4. Unit damage per cost (median 0.5):** `sniper` 1.50 (**3.0×**, outlier high), `marksman` 1.15 (2.3×),
  `machine_gun` 0.68, `ugv_grenade` 0.65, `stugna` 0.63, `rifle_squad` 0.50 (median), `fpv_operator` 0.29,
  `grenadier` 0.29, **`bomber_operator` 0.031 (0.06×, outlier low)**; `recon_drone`/`ew_station` have no
  weapon (0 by design, not flagged).
- **5. The ONE largest imbalance: `bomber_operator` damage per cost 0.031 = 0.06× the median** (deviation
  score 10). **Proposed single change: change one value of `bomber_operator` in
  `unity/Assets/Data/units.csv` (damage 25 or build_cost 450) in the next balance pass and re-run
  `python3 tools/balance/endless_model.py`** — not applied in this task (measure and propose only).
  Runner-ups: `sniper` 3.0× and `marksman` 2.3× damage per cost (outlier high); node `a2` 4.13 waves per
  point at cost 1 (proposal: cost 1 → 2, re-measure).
- **6. Purchase waves (section 0b):** tier-1 nodes are bought at the first checkpoint (wave 5, mean wave
  6.9–7.9); tier-2 at wave 10–12; tier-3 at 15–16; tier-4 at 19–20. Unit upgrades: `marksman` from wave 5
  (mean 16.4 over 2400 upgrades — every rifle squad upgrades as soon as `a4` is bought), `stugna` mean 18.5,
  `sniper` 19.3, `fpv_operator` 20.5, `machine_gun` 20.9.
- **Not fieldable in this model (listed, not invented):** `mortar`, `anti_tank`, `air_defence` are in
  `units.csv` but are not base units, have no unlock node in `meta_nodes.csv` and are on no upgrade path.
  `armoured_recruit` is in the ramp plan but not in `units.csv` yet (comes with #90). Consequence: the
  artillery/air-defence game in the waves (recon_uav, fpv, one_way_drone, helicopter) is countered only by
  `igla`/`stugna` (via node `a5`) and the howitzer call.

## Files

| File | What |
| --- | --- |
| `tools/balance/endless_model.py` | the one command: waves, build, search, metrics, report |
| `tools/balance/EndlessModel.cs` | the harness: one endless run per row of a runs CSV, over Treeline.Sim |
| `tools/balance/make_waves.py` | wave generator; new optional `unlock=`, `exclude=`, `min_types_from=`, `caps=` (defaults unchanged) |
| `tools/balance/endless_rules.csv` | model parameters (points, intervals, base units, slots, `target_scale`, ramp, caps, seeds, search sizes) |
| `tools/balance/endless_waves.csv` | generated endless waves (40, past wave 20), fixed seed 7, slow ramp, curve × 1.0 |
| `unity/Assets/Data/meta_nodes.csv` | base nodes (PR #85 format; the model reads them through `Sim/MetaNodes.cs` `MetaTree`) — unchanged by this branch |
| `docs/balance/endless-model/` | runs.csv, units.csv, metric CSVs, purchase_waves.csv, report.md (generated) |

Notes: nodes with effect `none` (i1–i3, i5–i8, i10, a6, d4) are bought and recorded but have no Sim effect
yet; their ablation measures the point they spend (hence the negative values). `i4` is a no-op here by rule 6
(the howitzer call is free from wave 1). No unit value, rule or wave table of the game was changed: only the
model's own files (`endless_rules.csv`, `endless_waves.csv`, the new `make_waves.py` options with unchanged
defaults) and the harness/driver.
