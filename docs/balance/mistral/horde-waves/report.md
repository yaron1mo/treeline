# Horde waves — report (issue #136)

2026-12-02, Mistral. Branch `mistral/horde-waves`, base `codex/playable-steppe-patch-integration`.
No unit value in `units.csv` was changed. The current `unity/Assets/Data/waves.csv` was not replaced.

## 1. What was added

`tools/balance/make_waves.py` has a new option `count_target`:

- `count_target=auto` uses the proposal curve through (wave 1, 6), (wave 10, 25), (wave 20, 60), (wave 40, 150) attackers. Between the points the curve is log-log interpolated. Past the last point it keeps the last slope.
- `count_target=1:6,10:25,...` sets the points directly.
- Without `count_target` the output is byte-identical to before (checked: same waves with `predict=threat`, seed 7, 20 waves).

Rules of the option:

- The threat target of each wave does not change. The same seed gives the same waves.
- A wave must hold at least `count_target` attackers, and its predicted threat may not exceed 110% of the wave target. The search fills the count with the cheapest units (recruits first, then regulars; the group threat discount `threat_value × n^k`, k = 0.6, makes a crowd of cheap units worth little). The count lands near the curve, not far above it.
- The caps of `recruit` and `regular` rise to the count target in this mode (waves.csv rows only). All other caps are unchanged.

## 2. Generated waves (threat mode, seed 7, 40 waves, endless target curve)

Proposed wave list: `waves.csv` in this folder (not replacing the current one). Targets: waves 1-20 keep the `target_curve.csv` ratio rule, waves 21-40 grow by 1.13 per wave (the endless rule of #83).

| wave | count target | current count | horde count | predicted threat vs target (horde) |
| --- | --- | --- | --- | --- |
| 1 | 6 | 7 | 7 | -3.8% |
| 5 | 17 | 14 | 17 | -0.6% |
| 10 | 25 | 28 | 25 | +0.3% |
| 15 | 42 | 28 | 42 | -0.0% |
| 20 | 60 | 38 | 60 | -0.0% |
| 25 | 81 | 57 | 81 | -0.0% |
| 30 | 103 | 90 | 103 | +0.0% |
| 35 | 126 | 133 | 126 | -0.0% |
| 40 | 150 | 185 | 184 | -16.9% |

- No rule violations in any of the 40 waves. The largest positive deviation of the predicted threat is +4.2% (wave 3). The +10% difficulty cap holds.
- Waves 39-40 sit below the target in both variants: the heavy types are capped, so the target of the 1.13 growth is not reachable there even without `count_target` (current: -6.2% / -17.0%). Not caused by this change.
- Example (wave 20, horde): 19 regular, 5 motorbike, 9 buggy, 3 van, 9 armoured_recruit, 15 recruit — the extra count is cheap infantry on top of the same mix.

## 3. Endless model: last wave held (issue #83/#121 model, Forest belts)

Setup: 40 waves (seed 7, threat mode), 24 seeds for each of the 4 scripted strategies plus 120 random-strategy runs, identical seeds for both variants — 216 runs per variant. Result = last wave held. Runs: `runs.csv` in this folder.

| variant | runs | mean | median | max | min |
| --- | --- | --- | --- | --- | --- |
| current waves | 216 | 8.375 | 7 | 17 | 5 |
| horde waves | 216 | 9.343 | 8 | 23 | 7 |
| change | | +11.6% | +14.3% | +35% | |

Per scripted strategy (mean last wave, current → horde): artillery_recon 7.25 → 8.04, drones_fpv 8.21 → 8.38, infantry_fort 8.79 → 9.54, mixed 8.42 → 9.96. Random strategies 8.54 → 9.63.

The horde waves are slightly easier, not harder. The predicted threat is the same, so the cause is the kill reward: `reward_value` is empty for most attackers, so the model pays `threat_value` per unit, and a horde wave pays more money for the same threat. Target of the issue (last wave held changes by at most 10%): the mean moves +11.6%, just over the target, in the easier direction.

## 4. Wave cost (balance-run method, `WaveCost.cs`, Forest belts, MAX_BUDGET 12000, 10 seeds per wave)

CSVs: `wave-cost-current.csv`, `wave-cost-horde.csv` in this folder.

- On the 30 waves that both variants hold: mean cost change +17.8%, median +23.6%, range -61.9% to +133.3%. Early and middle waves cost more (for example wave 7: 600 → 1400), because the battle itself has no group discount: a crowd of cheap infantry takes real firepower to stop. Late waves cost less or are not held in both variants.
- Not held at 12000: current waves 33, 35-40; horde waves 29, 30, 33-40 (wave 34: current held at 11825, horde not held).

So the generator's threat prediction (with the n^k discount) understates the measured cost of cheap crowds. The endless model still holds slightly more waves with the horde because of the extra kill-reward money (section 3).

## 5. Performance: one Sim step with a horde on the field

Method: `StepPerf.cs` over `Treeline.Sim` (kept in `build/horde/perf/`, not committed), Forest belts, one wave of N recruits spawned at once, 3 defenders shooting, dt = 0.05 s, warm-up 50 steps, then 200 measured steps, best of 3 repetitions. All N attackers were alive during the measurement. Built with the local dotnet 10 SDK (Release); this machine has no Mono, so these are dotnet numbers, not Mono numbers — the CI uses Mono. The headroom is large, so the conclusion transfers.

| attackers on the field | ms per step (two runs) |
| --- | --- |
| 50 | 0.038 / 0.031 |
| 100 | 0.062 / 0.061 |
| 200 | 0.061 / 0.050 |
| 300 | 0.080 / 0.059 |

At 20 steps per second, 300 attackers cost about 1.2-1.6 ms of CPU per second, about 1% of one core. A horde of hundreds of attackers is not a performance limit for phones at the current Sim step.

## 6. Findings and proposals (no value changed)

1. The count curve works as proposed: wave 1 ≈ 6, wave 10 = 25, wave 20 = 60 attackers; wave 40 reaches 184 (the curve asks 150; the heavy-type caps saturate at the 1.13 growth target, same as the current generator).
2. Predicted threat stays within +4.2% of the target curve (cap +10%). No `units.csv` change was needed.
3. Endless model: last wave held mean 8.375 → 9.343 (+11.6%), median 7 → 8, max 17 → 23. Slightly easier. Cause: kill rewards pay per attacker unit, not per discounted group threat.
4. Measured wave cost of cheap crowds is higher than the n^k threat prediction (mean +17.8% on the waves both hold). The group discount exists only in the wave generator, not in the battle.
5. Proposal (design decision for Yaroslav, not made here): if the horde must be difficulty-neutral in the endless economy, pay the kill reward on the group-discounted threat (`WavePlan.GroupThreat`) instead of `threat_value` per unit. That would remove the +11.6% shift without touching any unit value.
6. Performance: 300 attackers on the field cost about 0.06-0.08 ms per Sim step (dotnet, this machine). Not a limit for phones.

## 7. Files

- `tools/balance/make_waves.py` — new `count_target` option (only change outside this folder).
- `docs/balance/mistral/horde-waves/report.md` — this report.
- `docs/balance/mistral/horde-waves/waves.csv` — proposed horde waves (40 waves, threat mode, seed 7). The current `unity/Assets/Data/waves.csv` is unchanged.
- `docs/balance/mistral/horde-waves/runs.csv` — all 432 endless-model runs (216 per variant, `variant` column).
- `docs/balance/mistral/horde-waves/wave-cost-current.csv`, `wave-cost-horde.csv` — measured wave cost per wave.
