# Smooth waves 1-40 (issue #154)

Proposal only. `unity/Assets/Data/waves.csv` is NOT replaced. The proposed files are
`waves.csv` and `endless_waves.csv` in this folder (40 waves, seed 7, same content).
`tools/balance/make_waves.py` carries the new rules; regenerate with:

```
python3 tools/balance/make_waves.py unity/Assets/Data/units.csv docs/balance/mistral/smooth-waves/waves.csv waves=40 seed=7
```

## Method

- Generator: `make_waves.py` in threat mode (`predict=threat`, `group_threat_exponent` 0.6 from
  `battle_rules.csv`, carriers count their dismounts). Target threat per wave: two-part ramp
  `first=110`, `growth1=1.12` (waves 1-15), `growth2=1.045` (waves 16-40), breather x0.85 on the
  marked breather waves 10, 17, 27, 37. Rules enforced in the search (0 violations in the output):
  - predicted threat rises every wave; only the 4 marked breather waves may dip (1 per 10 waves);
  - no wave has the same make-up (unit counts) as one of the 3 waves before it;
  - special forces: at most 2 mixed in before wave 15 (forced 1 on waves 7 and 11), a squad of
    3-4 in its own `group` "sf" from wave 15 (forced every 3rd wave 15-36), others in "main";
  - Shahed raids: waves 16, 26, 36 (1 wave in every 10 from wave 16) are raid waves - planned
    drone count 1/2/3 in group "raid" plus 1-4 ground units in "main"; one_way_drone appears
    only on raid waves. Wave 16 is the air-defence onset (a Shahed can be shot only by air
    defence / Igla);
  - at most 8 attackers per wave, tight spawn intervals (troops 0.6 s, light vehicles 1.5 s,
    armour 3 s, aviation 5 s), the slowest group spawns first;
  - old task rules kept: caps per type, min 4 infantry in waves 1-3, min 2 types from wave 4,
    no type above 70% of the threat from wave 8 (not on raid waves), commander from wave 10
    never alone, at most 2 helicopters (helicopter joins from wave 32).
- Recon UAVs stay as now: they are not in the generated waves (as in the current `waves.csv`).
  Reason: a loitering spotter holds its wave for `aviation_loiter_s` 60 s, which breaks the
  20-30 s wave length. The unit itself is unchanged in `units.csv`.
- Measurement: the smart bot of issue #148 (`EndlessModel.cs` strategy `smart`, PR #149) on the
  data of `codex/playable-steppe-patch-integration` (`attacker_move_mult` 2,
  `kill_reward_group_discount` TRUE, line health 60). Map: Forest belts. 32 seeds, star pace x1
  (`star_test_mult` 1). Runs: `runs.csv`, per-wave log: `wave_times.csv`.

## Per-wave table (32 seeds, smart bot, x1)

Make-up abbreviations: recr recruit, regu regular, spec special forces, comm commander,
moto motorbike, bugg buggy, van van, armo armoured recruit, mrap MRAP, ifv IFV, mode modern
tank, old old tank, one one-way drone (Shahed). `reach%` = share of runs that fought the wave;
`held%` = share of fought runs that held it; `lost%` = killed / spawned in the wave;
`line` = mean line damage of the wave; `dMean`/`dP90` = wave duration in game seconds
(first spawn to the last attacker dead or through).

| wave | make-up | count | reach% | held% | lost% | line | dMean s | dP90 s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 4 recr | 4 | 100 | 100 | 116 | 0.9 | 30.2 | 35.5 |
| 2 | 5 recr | 5 | 100 | 100 | 88 | 1.8 | 33.4 | 36.8 |
| 3 | 6 recr | 6 | 100 | 100 | 78 | 2.4 | 34.2 | 37.3 |
| 4 | 2 recr + 1 regu | 3 | 100 | 100 | 71 | 1.4 | 34.9 | 37.5 |
| 5 | 3 recr + 2 moto | 5 | 100 | 100 | 64 | 2.4 | 29.7 | 34.9 |
| 6 | 3 recr + 3 moto | 6 | 100 | 100 | 47 | 3.2 | 33.1 | 36.2 |
| 7 | 1 recr + 1 spec | 2 | 100 | 100 | 67 | 1.2 | 30.3 | 35.1 |
| 8 | 3 recr + 1 spec + 1 bugg | 5 | 100 | 100 | 47 | 3.0 | 34.1 | 36.2 |
| 9 | 1 regu + 3 recr + 1 spec | 5 | 100 | 100 | 46 | 3.3 | 36.7 | 38.5 |
| 10 | 2 regu + 3 bugg (breather) | 5 | 100 | 100 | 37 | 3.3 | 33.2 | 35.8 |
| 11 | 1 comm + 1 spec | 2 | 100 | 100 | 61 | 1.2 | 37.3 | 41.4 |
| 12 | 1 comm + 3 recr + 1 van | 5 | 100 | 100 | 73 | 6.2 | 36.9 | 41.4 |
| 13 | 1 comm + 1 van + 3 moto | 5 | 100 | 78 | 71 | 6.3 | 33.2 | 41.4 |
| 14 | 1 comm + 1 recr + 1 van + 1 moto | 4 | 78 | 96 | 87 | 3.4 | 36.0 | 41.4 |
| 15 | 3 spec (sf) + 1 ifv | 4 | 75 | 67 | 91 | 12.5 | 53.7 | 84.1 |
| 16 | 3 spec (sf) + 1 one (raid) + 1 moto | 5 | 50 | 81 | 74 | 9.7 | 30.0 | 40.6 |
| 17 | 1 comm + 2 recr + 4 bugg + 1 moto (breather) | 8 | 41 | 100 | 101 | 0.2 | 33.7 | 37.9 |
| 18 | 1 armo + 1 comm + 3 spec (sf) | 5 | 41 | 100 | 106 | 0.2 | 41.0 | 48.5 |
| 19 | 1 recr + 3 spec (sf) + 1 van | 5 | 41 | 100 | 103 | 0.0 | 31.4 | 36.7 |
| 20 | 3 spec (sf) + 1 van + 1 moto | 5 | 41 | 100 | 102 | 0.1 | 30.1 | 41.6 |
| 21 | 3 spec (sf) + 1 van + 1 bugg | 5 | 41 | 92 | 103 | 0.8 | 29.3 | 35.0 |
| 22 | 1 regu + 3 spec (sf) + 1 van | 5 | 38 | 100 | 102 | 0.0 | 32.4 | 39.9 |
| 23 | 3 spec (sf) + 1 van + 2 moto | 6 | 38 | 100 | 103 | 0.0 | 28.5 | 38.9 |
| 24 | 2 recr + 3 spec (sf) + 1 van | 6 | 38 | 100 | 101 | 0.1 | 32.3 | 41.1 |
| 25 | 2 armo + 1 comm + 3 spec (sf) | 6 | 38 | 100 | 103 | 0.1 | 42.7 | 53.4 |
| 26 | 1 armo + 1 mode + 2 one (raid) + 1 bugg | 5 | 38 | 17 | 35 | 21.5 | 43.3 | 45.6 |
| 27 | 1 comm + 3 regu + 3 spec (sf) (breather) | 7 | 6 | 100 | 100 | 0.0 | 35.5 | 38.5 |
| 28 | 1 armo + 1 comm + 3 spec (sf) | 5 | 6 | 100 | 100 | 0.0 | 36.4 | 38.0 |
| 29 | 1 armo + 1 regu + 3 spec (sf) + 1 bugg + 1 moto | 7 | 6 | 100 | 100 | 0.0 | 38.3 | 38.6 |
| 30 | 2 armo + 1 regu + 3 spec (sf) + 1 moto | 7 | 6 | 100 | 100 | 0.0 | 38.1 | 41.1 |
| 31 | 2 armo + 1 recr + 3 spec (sf) + 1 bugg | 7 | 6 | 100 | 100 | 0.0 | 38.2 | 42.1 |
| 32 | 2 armo + 3 regu + 3 spec (sf) | 8 | 6 | 100 | 100 | 0.0 | 35.1 | 38.7 |
| 33 | 3 spec (sf) + 1 van + 3 moto | 7 | 6 | 100 | 100 | 0.0 | 26.1 | 27.9 |
| 34 | 2 recr + 3 spec (sf) + 1 van + 2 moto | 8 | 6 | 100 | 100 | 0.0 | 28.8 | 29.6 |
| 35 | 1 comm + 3 spec (sf) + 1 van | 5 | 6 | 100 | 100 | 0.0 | 29.2 | 31.0 |
| 36 | 3 spec (sf) + 1 mrap + 3 one (raid) | 7 | 6 | 0 | 29 | 10.0 | 28.0 | 28.0 |

Waves 37-40 were reached by at most 6% of the runs and are not in the table (see `wave_times.csv`).

## Results against the targets

1. Smooth ramp: PASS. Predicted threat rises every wave (115 -> 1620) except the 4 marked
   breather waves (10, 17, 27, 37); no wave repeats the make-up of the 3 waves before it.
   Verified programmatically on `waves.csv`.
2. Wave length: mean 34.5 s, p90 41.4 s over all fought waves. Fast mixed waves measure
   26-30 s; pure-infantry waves measure 30-37 s. The floor is the walk: at
   `attacker_move_mult` 2 a foot attacker crosses the ~220 m from spawn to the defence line
   in ~17 s on the 400 m Forest belts field, and the map is unchanged per the brief. So
   20-30 s holds for vehicle/mixed waves; infantry waves sit just above 30 s. The previous
   cliff (waves 6-9 of the old file) is gone: line damage there is 1.2-3.3 per wave, spread
   like the other early waves.
3. Special forces: 1-2 mixed in on waves 7-14, squads of 3-4 in group "sf" from wave 15
   (column `group` written for issue #153; Sim support not merged yet).
4. Air defence from wave 16: raid waves 16/26/36 (1 per 10) with 1/2/3 Shaheds. An unanswered
   Shahed costs 10 line damage, so the raids show as the line-damage peaks at waves 16 and 26
   (9.7 / 21.5) - the intended Igla check. Recon UAVs unchanged (not in the wave files).
5. Measurement: 32 seeds, 0 error runs, mean last wave held 18.56 (max 35). Losses spread over
   waves 12-16 and the raid waves, no cliff at 6-9. Level time of the first 15 waves:
   677 s game time + 15 x 10 s build = 827 s = 11.3 min (target 10-15 min). PASS.

## Notes and assumptions

- Raid waves are local peaks by design (the wave after each raid is its marked breather), the
  same "lighter wave after a new heavy attacker" language as `target_curve.csv`.
- The carrier dismounts (van 7 recruits, MRAP 4 special forces, IFV 8 regulars) count into the
  wave threat in the generator; otherwise a "small" wave with 2 vans was 18 attackers on the
  field (the old cliff at waves 8-9 came from exactly that).
- `group` column values: "main", "sf" (special-forces squad, from wave 15), "raid" (Shahed
  squad, raid waves). Empty group is not used; every row has a group.
- The endless file `endless_waves.csv` is the same 40 waves; endless mode reads it as now.
