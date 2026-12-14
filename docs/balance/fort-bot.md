# Fort bot: wire and hedgehogs turned to an angle in the balance runs (#90)

Yaroslav (2026-11-30): the bots must place wire and hedgehogs in every simulation, and the player can turn them (for
example about 35° down the field) so attackers run along them and line up at the gap.

## What there is

- Sim: `Battle.TryBuild(obstacleId, x, y, angleDeg, out why)` and `Run.Build(..., angleDeg, ...)`. Wire and hedgehogs
  are strips (`obstacles.csv` `build_radius_m` = half the length, `build_width_m` = width, at least 3 m). Angle 0 lies
  across the field; a positive angle turns the right end down the field (towards our line). The last way across can
  never be closed.
- Harness helper `FortBot` in `tools/balance/Routes.cs` (compiled by every harness already, so no build line changes):
  - `FortBot.Parse("wire@35|hedgehog@-35*4")`: a plan of funnels; `id@angle`, optional `*max` builds.
    A positive angle starts at the left edge and leaves the gap on the right; a negative one starts at the right edge.
  - `FortBot.Lay(battle, plan, width, height, edgeMarginM)`: lays every funnel, the first at 45% of the field depth,
    each next one 12% deeper; each runs until 10 m of open way is left on the far side, the build is refused or the
    money runs out.
  - `FortBot.MaxCost(obstacles, plan, width, edgeMarginM)`: the most a plan can cost, for the start budget.
- `EndlessModel-fortplan.patch` (for Mistral's `tools/balance/EndlessModel.cs` on `mistral/endless-model`; not applied
  here, the file is not on this branch): optional `fort_plan` column in the runs csv, laid after the old `fort` count;
  the start budget gets `MaxCost`; the runs output gets a `fort_plan` column. `endless_model.py` can then put plans in
  the random search and the evolution (for example from `["", "wire@35", "wire@-35", "wire@35|hedgehog@-35*4"]`).

## Smoke run (Claude, 2026-11-30)

Patched `EndlessModel` (dotnet build), Forest belts, endless waves of `mistral/endless-model`, squad
`rifle_squad|machine_gun|rifle_squad|grenadier|mortar|recon_drone`, no nodes, seeds 1–6:

| fort_plan | last wave held per seed | mean |
| --- | --- | --- |
| (none) | 20 18 18 21 18 18 | 18.8 |
| `wire@35\|wire@-35` | 20 20 20 19 19 20 | 19.7 |

Not a balance result: 6 seeds, and the funnel runs get the wire's price on top of their budget (as the `fort` column
does). It shows the plan is built and the runs finish without errors.

Note: the `EndlessModel.cs` on `mistral/endless-model` does not compile with Mono `mcs` (a local function in the
runs csv reader, the same problem as #55); `endless_model.py` uses mcs when it is installed, so on CI it may need the
dotnet path or a small fix.
