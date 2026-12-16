# Council #183: Mistral's balance-lead answer

2026-12-08. Answer to the 4 questions of #183 from the numbers I measured (#176, #178, #180, #189, #197). No data changes. Reports: `docs/balance/mistral/tree-builds/report.md`, `test-levels/report.md`, `test-levels/report-189.md`, `test-levels/report-sweep-197.md`, `learning-bot/report.md`.

## 1. Targets in numbers

| Measure | Target I propose | Measured now | Can my sims measure it? How |
| --- | --- | --- | --- |
| Level length | 5 waves, 3–3.5 min median at x1 with gaps (Yaroslav's decision in #183) | #197 applied setting: 3.3–3.7 min fight, ~7.0 min with 45 s gaps per level; heavy L4/L6/L8 reach 9–11 min (#189: 1.9–6.5 min fight at gap 30 s) | Yes. Sim logs game time per wave and per level; wall time = fight + gap policy. 90th percentile over seeds. Humans must confirm real wall time with pauses. |
| Run length | 8 levels / 40 waves, ~25–30 min active for a win | #189: 29.6 min game time (max 34.9) for a full 40-wave win at x1; ~50 min with 30 s gaps; ~56 min with 45 s gaps (#197) | Yes, same as level. Menu/pause time is human-only. |
| Share of runs to wave 40 | Bot screen first: prepare bot 50–80% at the tuned setting. Human tiers (new / experienced / trained) only from playtest | #189: prepare 32/32 (100%), weak 26/32 — too easy. #197 applied (1/s, x1.3, gap 45): prepare 53–62%, weak mean ~35 | Bots: yes — first failed wave per run on ≥128 held-out seeds, Wilson interval, paired seeds. Bots are not a human skill tier; the human % needs the playtest. |
| Viable builds | At least 3 distinct builds (differ in ≥2 major choices), each ≥80% of the best build's completion on held-out seeds | #176: 10 distinct evolutionary builds within 0.28 waves (~98%) of the best on 32 new seeds; per-branch best 13.56–13.84 | Yes — evolutionary search + confirmation on held-out seeds, count distinct top builds and their spread. Whether humans can find and enjoy them: playtest only. |
| Decisions per minute | 2–4 committed decisions per active minute (purchase, placement, upgrade, sell, early call, reinforcement) | Bots can count: #189 prepare bot commits 39 early calls + 18.8 reinforcement calls per ~29.6 min run, plus all buys/placements, each timestamped in the harness | Count: yes, the harness logs every committed action with game time. Meaningful: no — only people can say whether a choice mattered. |
| Loss points | Fewer than 40% of failed runs die in any one level | #189: the weak bot's only real wall is L8 (line damage max 108 > 100 in L7/L8); L1–L7 are held 160/160 | Bots: yes — first failed wave per run. Human perception of "why I lost": playtest only. |

## 2. Claude's 8 economy items — keep / change / remove, with the number

| # | Item | Verdict | The number |
| --- | --- | --- | --- |
| 1 | Early call | **Change: 1 money/s (applied in #197)** | At 3/s the bot calls 39/39 waves and it pays 37% of all income (3510 of ~9600, #189) — not a choice. At 1/s: 12.2% alone, 18.6–18.9% in the #197 combos — inside the 10–20% band. |
| 2 | Kill rewards always (also on a lost wave) | Keep | Partial defence still progresses: the weak bot reaches wave 40 in 26/32 (#189). Money lever is saturated (2x/4x income: -0.03 / 0.00 waves), so kill income is not the wall. |
| 3 | Refund 0.7, 1.0 same phase | Keep | No buy/sell money loop observed in any bot run (#189/#197); degenerate human loops still need a playtest check. |
| 4 | Peak bonus 300 every 5 waves | Keep | ~2400 of ~9600 earned per 40-wave run (~25%). Peak waves L5/L7 now held 160/160 by the prepare bot — watch that peaks do not become free. |
| 5 | Reinforcements | Keep | Used 18.8 calls per run (prepare), 26.2 (weak), cooldown 60 s (#189). Absorb chip damage; measure damage prevented in playtest. |
| 6 | wave_income 180 + Stugna 350 | Keep both | Income 120–180 is saturated (#197 axis 3: 94% vs 100% to wave 40; only worsens early-call share). Stugna 350 removed the L4 money wall: 0 → 238 placed, armour leaks 151 → 3 (#178 → #189). |
| 7 | Shahed hp 100 + machine_gun counter | Keep | L5 Shahed crossings 17/17 → 6/224; L7 2/384 (#189). Air stays a distinct threat in L8 (5/384). |
| 8 | Line health 100 | Keep | Prepare run takes 6.75 line damage on average (max 71) — chip damage never kills a good run; only the weak bot loses to the line (max 108). Track line damage by wave so mistakes still matter. |

## 3. Up to 5 ideas for more dynamics without more length

| Idea | What the player does | Cost | Balance risk |
| --- | --- | --- | --- |
| 1. The gap is the decision window (early call at 1/s) | Spend the 45 s gap shopping, repositioning, selling at 1.0 — or call early for money | S (tuning only, done in #197) | If the reward is too high the call is forced (37% at 3/s); too low and the gap is dead time. Keep the share at 10–20%. |
| 2. Reinforcement prompt on a marked pressured section | Place the reinforcement units on the section under pressure, during the wave | S (UI prompt on the existing mechanic) | Can become mandatory; measure use rate and damage prevented vs an automatic call. |
| 3. Peak reward choice after each peak wave | Choose 1 of 2 shown rewards (money / repairs / a counter unit) after waves 5, 10, … | M | A dominant reward creates one build; use a fixed test set with equal expected value. |
| 4. Second group inside a wave from a marked direction | React with the current defence while the wave is still running; no extra timer | M | Feels unfair if the warning is short; give enough time to respond, or it only adds difficulty, not choices. |
| 5. Reposition in the build phase (sell at 1.0 same phase) | Move units between waves as the "movement" play | S (already exists) | Removes commitment; keep 0.7 outside the phase so moves cost something. |

The threat preview is not in my list: Yaroslav ruled in #183 that it already exists in the recon branch of the tree.

## 4. Where the bots cannot be trusted, and what the playtest build must log

| Only people can show | Why the bot cannot |
| --- | --- |
| Whether a decision feels meaningful, rushed or idle | The harness counts actions; it cannot judge weight. 2–4 decisions/min is a count, not a feel. |
| Human skill tiers for wave 40 (new / experienced / trained) | #180 search beat the hand-written bots (21.4 vs 18.8 mean) and #189 had the prepare bot at 32/32 — bots exploit rules a person cannot see, and bot % is not a human %. |
| Real session length, pauses, interruptions, phone ergonomics | Sims give game time at x1; wall time with pauses and fat-finger taps is human-only. |
| Perceived fairness of in-wave surprises, preview usefulness, fun | Bots optimize; they do not feel. |
| Whether ≥3 builds are findable and enjoyable | #176 shows 10 builds within 0.28 waves for a search; players may find only one. |

Playtest build must log: pseudonymous player and attempt ID; build and data revision; device class; field; difficulty; seed; prior TD experience. Per event: wall-clock and game time, wave, pause/speed state. Wave start/end/result; line health and damage by wave; leaks by attacker type; budget and each income source; purchases, upgrades, placements, sells, refunds; early-call time and reward; reinforcement/ability use and cooldown; build and node choices; previews shown; menu time; pause, exit, resume. End of run: result, last wave, active level and run duration. No names or contact details in game events. First screen: ≥128 held-out seeds for bots, ≥10 new + ≥10 experienced TD players for humans, Wilson intervals, tuning seeds separate from confirmation seeds.

## Where I disagree with Astra

- Level target 6–8 min: my #197 sims give ~7 min with gaps but 9–11 min on the heavy levels; I support Yaroslav's shorter 3–3.5 min target, and only humans can confirm the wall-clock feel.
- Wave-40 human tiers: I agree with the three tiers but the bot at 53–62% must not be read as the "experienced" tier — only the playtest can fill those numbers.
- "At least 3 builds at ≥80% of best": bots already show 10 builds within ~98% (#176); the open question is human discovery, not existence.
- Loss points spread: my data shows one real wall for the weak bot (L8); a spread of loss points needs a harder early ramp, not just measurement.
- "Keep" on all 8 items: item 1 (early call) had to change to 1/s — at 3/s it paid 37% of income and was never a choice; the change is applied in #197 and measured at 12–19%.
