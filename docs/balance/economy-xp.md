# Battle economy and experience in the endless model (#88, item 3)

Claude, 2026-11-30 (took over #88 from Codex: usage limit). No unit values and no economy values in
`battle_rules.csv` were changed by this measurement.

## What the harness can call now

All in `Treeline.Sim` (pure C#), on branch `codex/issue-88`:

| Call | What it does |
| --- | --- |
| `Battle.PayWave()` | After a held wave: pays the kill rewards (`kill_reward_share` × `reward_value` or `threat_value`) and `wave_income`, and gives every defender on the field `xp_per_wave_held` experience. Returns the money paid. |
| `Battle.UpgradesOf(d)`, `UpgradeCost(d, to)`, `TryUpgrade(id, to)` | The next steps of a unit's path (`units.csv` `requires`), their price now (next step's price minus the current `build_cost`, less the veteran discount), and the upgrade itself. Between waves only. |
| `Defender.Xp`, `Kills`, `VeteranLevel` | Experience (threat of the kills × `xp_per_threat`, plus held waves), kills, veteran level 0–3 (`veteran_xp`). |
| `Battle.Wounded`, `Battle.Fallen`, `UnitStats.Wounded` | Veterans at 0 hp are wounded (back after `veteran_wounded_rest_waves` held waves); normal units are killed. |
| `tools/balance/WaveShop.cs` | A between-waves bot: buys units of its slot types and upgrades along paths with the money it has. |

**A slot is a unit type, not one unit** (`docs/design/squad-selection.md` 3.1: "one slot holds one unit type
with its upgrade path; the player can build many units of that type in the battle, for money";
`progression.md`: 6 slots, one shared set). The current endless model (`tools/balance/EndlessModel.cs`, PR #86)
treats `base_slots` 6 as six units bought once and given for free. This is the "fixed squad of 6" in the issue.
`WaveShop` follows the design: the squad list gives the types (the first `Slots` different ones, recon drones
in their own slot with their own count) and the buying order, repeated. Lost units are bought again first.

## How to switch it on in the endless model

`docs/balance/economy-xp/EndlessModel-economy.patch` applies to `tools/balance/EndlessModel.cs` on
`mistral/endless-model` (`patch -p1 < …`). Add `tools/balance/WaveShop.cs` to the compile line. New model
rules in `tools/balance/endless_rules.csv`:

| key | meaning |
| --- | --- |
| `economy` | 1 = the run starts with `start_budget` (plus the trenches of `fort`), not with the squad for free; `PayWave` after every held wave; `WaveShop` buys and upgrades at the start and after every held wave. |
| `economy_wave_income` | Model-only override of `wave_income` (−1 = `battle_rules.csv`). |
| `paths` | Preferred next steps, `|`-joined (empty = the first step offered). |
| `upgrade_first` | 1 = upgrades before buying. |

The patch adds the columns `earned, bought, upgraded, veterans, wounded, fallen, final` to the runs CSV.
The harness needs the current Sim (`codex/issue-88` or later); the Mistral branch has an older Sim.

## Measurement

Forest belts, the endless waves of PR #86 (`tools/balance/endless_waves.csv`, made for `wave_income` 100),
the meta nodes of PR #86, `line_health` 90, the 4 scripted strategies of PR #86, 12 seeds each (48 runs per
row group). Files: `docs/balance/economy-xp/*.runs.csv`. Baseline (PR #86 model, no economy, 3 seeds):
mean last wave 7.7, best 9.

| run | income | XP | strategy | mean | median | max | runs >= 15 |
|---|---|---|---|---|---|---|---|
| w100 | 100 | on | infantry_fort | 8.8 | 9.0 | 11 | 0/12 |
| w100 | 100 | on | drones_fpv | 9.3 | 9.0 | 11 | 0/12 |
| w100 | 100 | on | artillery_recon | 9.6 | 9.5 | 11 | 0/12 |
| w100 | 100 | on | mixed | 10.2 | 9.0 | 19 | 1/12 |
| nx100 | 100 | off | mixed | 10.8 | 10.5 | 20 | 1/12 |
| w200 | 200 | on | infantry_fort | 9.2 | 9.0 | 12 | 0/12 |
| w200 | 200 | on | drones_fpv | 9.4 | 9.5 | 11 | 0/12 |
| w200 | 200 | on | artillery_recon | 9.3 | 9.0 | 11 | 0/12 |
| w200 | 200 | on | mixed | 14.2 | 10.0 | 26 | 4/12 |
| nx200 | 200 | off | mixed | 11.8 | 9.0 | 25 | 2/12 |
| w300 | 300 | on | artillery_recon | 12.9 | 12.0 | 20 | 3/12 |
| w300 | 300 | on | mixed | 13.5 | 9.5 | 26 | 3/12 |
| w400 | 400 | on | drones_fpv | 7.8 | 7.5 | 10 | 0/12 |
| w400 | 400 | on | mixed | 12.2 | 9.0 | 27 | 2/12 |

(The full table with every strategy is in the CSV files.)

## What it shows

1. **The economy and experience work and lift the model:** mean last wave 7.7 → 9.5 with the shipped values;
   the best runs reach waves 19–27 (before: 9). Veterans, upgrades and wounds now happen (w100: 256
   upgrades, 70 wounded veterans in 48 runs).
2. **The result is two-peaked:** a run either breaks at waves 8–10 or snowballs (kill rewards and
   experience) to 20+. The median of every strategy stays at 9–10 at any income.
3. **Money does not break the wall at waves 8–10.** Double or quadruple income barely moves the median
   (`drones_fpv` even falls at 400). In a losing run the line health goes on leaks, not on one wave:
   `mixed` seed 2 at income 400: line 15 after wave 4, 27 after 5, **57 after wave 6** (10 motorbikes + 7 buggies pass
   6–7 defenders), 90 at wave 9. The line never heals, so the fast vehicles of waves 4–6 decide the run.
4. **Experience helps the mid strategy** (mixed, income 200: 14.2 with XP, 11.8 without) and the upgrade
   discount drives more upgrades (252 vs 208).

## Start values

Kept: `start_budget` 250 and `kill_reward_share` 0.25 (decided by Yaroslav, 2026-11-16) and `wave_income` 100.
`wave_income` is not raised because the wave generator sizes every wave from the money the defence should
have (`start_budget` + `wave_income` + kill rewards; `endless_model.py` `endless_targets`): with more income
the next generated waves grow with it, and the 20-wave playtest would change too. The experience values
(`xp_per_threat` 0.1, `xp_per_wave_held` 1, `veteran_xp` 10/25/50, discount 50/65/80%, rest 1 wave) are the
values of `unit-progression.md`; their reasons are in `notes`.

**The issue's target (a mid strategy at about wave 15–25) is not reached by economy values alone.** The wall
is the leak of fast vehicles in waves 4–9 against a defence of 2–7 units with a line that never heals. Options,
for Yaroslav (one decision):

- (a) the endless model uses `economy_wave_income` 200 with the waves kept as they are: `mixed` mean 14.2,
  4 of 12 runs past 15 (close to the target, but two-peaked);
- (b) the bot places against fast vehicles (anti-tank / machine gun on the vehicle lanes, wire and hedgehogs
  from #84 on the roads) — a change of the bot in `EndlessModel.cs` (Mistral);
- (c) the wave generator gives waves 4–9 fewer fast vehicles, or `line_health` regains a little after a held
  wave — a design change.

Recommendation: (b) first, because it measures the game as a player would play it; then (a) if the median
is still under 15.
