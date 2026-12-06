# Level time: where it goes and the settings for a 10–15 min level (issue #150)

Measurement only. **No data value is changed** (`unity/Assets/Data` untouched; the levers are model
parameters and wave-file variants of the measurement, not game data).

## Method

- Setup: the smart bot of issue #148 (`tools/balance/smart_bot.py` + `EndlessModel.cs` strategy `smart`) on the
  data of `codex/playable-steppe-patch-integration` (foot attackers +2 m/s, `kill_reward_group_discount` = TRUE).
  Map: Forest belts. Waves: `tools/balance/endless_waves.csv` — the wave file of PR #149 (40 waves, the #83 slow
  ramp). Line health 60 (`battle_rules.csv`). Star economy of #140, test pace x5 (`star_test_mult` 5) as the
  primary set, the real-game pace x1 (`star_test_mult` 1) as a check. **24 seeds per config**, 0 error runs.
- Baseline reproduces PR #149: the first 15 waves take 1233 s of game time (PR #149: 1245 s), mean last wave
  20.71 (PR #149: 21.46).
- A **level** = the first N waves of a run plus a 10 s build phase per wave. Level minutes below = the sum of the
  mean per-wave game times (first spawn to the wave decided) + 10 s x N.
- **Wave time split** (logged per wave in the harness): (a) spawn window = first to last spawn, (b) walk = last
  spawn to first contact (first attacker damaged, killed or through), (c) fight = first contact to the last kill,
  (d) tail = last kill to the wave end. The four parts tile the wave, so they sum to its duration. When the first
  contact happens inside the spawn window (waves 13+), the walk of the first attackers is counted inside the
  spawn-window part and (b) is near zero.
- Levers: field length = field height (the spawn distance) scaled, terrain y scaled with it; spawn interval =
  `interval_s` of the wave file scaled (`delay_s` unchanged); attacker speed = attacker `speed_mps` x 1.15 in the
  model only. Waves per level is read from the same runs (N = 10, 12, 15).
- Difficulty check (target: within ±10% of now): hold rate at wave 15 and at the level's last wave, and mean last
  wave held of the full run, vs the baseline of the same pace.

## 1. Where the time goes (baseline, mean by wave number, x5)

| wave | duration s | spawn window s | walk s | fight s | tail s | cumulative s |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 57.4 | 3.0 | 34.1 | 12.6 | 7.7 | 57.4 |
| 2 | 60.1 | 4.0 | 33.7 | 10.9 | 11.4 | 117.4 |
| 3 | 59.6 | 5.0 | 32.8 | 10.6 | 11.3 | 177.1 |
| 4 | 60.8 | 6.0 | 30.3 | 13.3 | 11.2 | 237.8 |
| 5 | 66.0 | 9.0 | 29.1 | 14.0 | 13.9 | 303.9 |
| 6 | 74.4 | 13.5 | 9.4 | 48.1 | 3.4 | 378.3 |
| 7 | 65.5 | 8.5 | 21.6 | 26.9 | 8.5 | 443.8 |
| 8 | 74.0 | 14.5 | 9.0 | 46.7 | 3.7 | 517.8 |
| 9 | 78.9 | 16.5 | 5.6 | 49.5 | 7.3 | 596.7 |
| 10 | 63.4 | 12.0 | 17.0 | 30.2 | 4.3 | 660.1 |
| 11 | 64.9 | 13.0 | 18.4 | 29.8 | 3.7 | 725.1 |
| 12 | 90.7 | 19.5 | 6.6 | 58.0 | 6.6 | 815.8 |
| 13 | 143.0 | 53.5 | 0.0 | 63.1 | 26.4 | 958.8 |
| 14 | 139.1 | 56.0 | 0.1 | 55.5 | 27.6 | 1098.0 |
| 15 | 134.8 | 45.5 | 0.0 | 68.1 | 21.3 | 1232.8 |

(Full table: `wave_split_baseline.csv`.)

Findings:

1. Waves 1–5 are **walk-dominated**: about 30–34 s of about 60 s is the attackers walking from the spawn edge to
   the first contact (field 400 m deep, defence placed from 55% of the depth).
2. From wave 6 the **fight** dominates (27–68 s) and the walk shrinks; the spawn window grows to 13–20 s.
3. Waves 13–15 are big waves: spawn window 45–56 s, fight 55–68 s, tail 21–28 s; each wave takes 135–143 s.
4. Level totals at the current settings: **10 waves = 12.7 min, 12 waves = 15.6 min, 15 waves = 23.1 min**
   (game time + 10 s build per wave; x5. At x1: 12.8 / 15.8 / 22.8 min). So today's 15-wave level is about
   23 min, and even a 12-wave level is at the top of the 10–15 min band.

## 2. Levers (each alone; 24 seeds; x5 unless noted; full data in `lever_table.csv`)

| lever | level min (10/12/15 waves) | hold rate at level end (10/12/15) | mean last wave, Δ | hold wave 15, Δ | verdict |
| --- | --- | --- | --- | --- | --- |
| baseline (now) | 12.67 / 15.60 / 23.05 | 1.00 / 0.96 / 0.83 | 20.71, — | 0.833, — | — |
| field length 80% | 10.89 / 13.64 / 20.35 | 0.96 / 0.92 / 0.83 | 20.54, −0.8% | 0.833, 0.0% | saves time, difficulty same at x5 |
| field length 65% | 9.95 / 12.50 / 18.48 | 1.00 / 0.92 / 0.79 | 20.29, −2.0% | 0.792, −4.9% | saves more, within ±10% |
| spawn interval ×0.6 | 12.94 / 15.95 / 23.12 | 1.00 / 0.88 / 0.67 | 19.08, −7.8% | 0.667, −19.9% | **no time saved, harder** |
| spawn interval ×0.4 | 12.98 / 16.08 / 23.37 | 0.96 / 0.92 / 0.79 | 19.67, −5.0% | 0.792, −4.9% | **no time saved** |
| attacker speed +15% | 11.83 / 14.79 / 21.80 | 1.00 / 0.92 / 0.71 | 19.12, −7.6% | 0.708, −15.0% | saves little, harder |
| waves per level 10 / 12 / 15 | 12.67 / 15.60 / 23.05 | 1.00 / 0.96 / 0.83 | 20.71, 0% | 0.833, 0% | time set by N, difficulty identical by construction |

Combinations of the best levers:

| combination | level min (10/12/15 waves) | hold wave 15, Δ | mean last wave, Δ | verdict |
| --- | --- | --- | --- | --- |
| field 80% + interval ×0.6 | 11.00 / 13.75 / 20.15 | 0.833, 0.0% | 20.54, −0.8% | interval adds nothing over field 80% alone |
| interval ×0.6 + speed +15% | 12.01 / 14.86 / 21.88 | 0.708, −15.0% | 18.50, −10.7% | harder, outside ±10% |
| field 80% + interval ×0.6 + speed +15% | 10.26 / 12.70 / 18.81 | 0.750, −10.0% | 19.17, −7.4% | borderline harder |
| field 65% + interval ×0.4 | 10.00 / 12.62 / 18.77 | 0.875, +5.0% | 20.12, −2.8% | within ±10%, but 10-wave level drops to 10.0 min |

x1 (real-game pace) checks: baseline 12.76 / 15.77 / 22.82 min, hold wave 15 = 0.458, mean last wave 15.63.
Field 80% at x1: 10.92 / 13.90 / 20.76 min, but hold wave 15 = 0.583 (+27.3% — **easier**, outside ±10%), so the
field-length lever alone drifts at the real pace. The recommended combination below was checked at x1 too.

## 3. Recommendation (one combination)

**10 waves per level + field length 80% (spawn distance ×0.8).**

- Level time: **10.9 min at x5 (10.89), 10.9 min at x1 (10.92)** — inside 10–15 min at both paces.
- Difficulty: hold rate of the 10-wave level 0.96 at x5 (baseline 1.00, −4.2%) and 0.792 at x1 (baseline 0.792,
  0.0%); mean last wave held 20.54 at x5 (−0.8%) and 16.33 at x1 (+4.5%). All inside ±10% at both paces.
- Why this one: waves-per-level is the only lever that cuts the time directly and it cannot change difficulty
  (the level is the same first waves). Field 80% removes the walk share (about 30 s per early wave) and keeps the
  level mid-band instead of at the 12.7 min edge; at 10 waves its difficulty drift is still inside ±10% at both
  paces (at 12 or 15 waves it is not, at x1). The spawn-interval and speed levers do not pay for their difficulty
  cost and are left out.
- Fallback if the field length must stay 100%: **10 waves per level alone** = 12.7 min (x5) / 12.8 min (x1), difficulty
  identical by construction.

## Notes

- A 15-wave level cannot reach 15 min with these levers alone (best measured: field 65% + interval ×0.4 = 18.8 min).
- The 10 s build phase per wave is the brief's rule; the model's preparation phase itself logs no game time.
- Per-wave split means are over the runs that reached the wave (same convention as PR #149's time table).

## Files

- `report.md` — this report.
- `lever_table.csv` — one row per config: level minutes at 10/12/15 waves, hold rates, mean last wave and its Δ,
  hold wave 15 and its Δ (x5 and x1).
- `wave_split_baseline.csv` — the per-wave time split of the baseline (all 40 waves).
