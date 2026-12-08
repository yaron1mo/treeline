# Journal — issue #201: evolutionary bot on the new economy

Setup: the #180 self-learning bot (`../learning-bot/learning_bot.py`), harness chain
#148 → #171 → #174 → #178 → #189 → #180 → `harness/make_harness_201.py` (adds the `ec` gene:
call the next wave early or wait out the gap). Branch from
`codex/playable-steppe-patch-integration`, so the run uses the current data:
economy #183/#184 (early call 1/s, reinforcements, x1 star pace), #197 settings
(`wave_gap_s` 45, `early_call_money_per_s` 1, test-level counts x1.3 in
`../test-levels/waves.csv`), Forest belts, 8 levels x 5 waves, target 40.
Population 48, 16 fresh seeds per genome per generation, 30 generations max, elite 4.
Fitness = mean last wave − 0.001 × mean line damage. **No data file is changed.**

| Generation | Best mean last wave (search seeds) | Pop mean | Seconds | Notes |
| --- | --- | --- | --- | --- |
| 0 | 31.74 | 22.48 | 238 | seeded hand-bot gene already strong on the new economy |
| 1 | 32.93 | 23.42 | ~300 | |
| 2 | 34.07 | 25.63 | 307 | |
| 3 | 34.81 | 26.30 | 366 | |
