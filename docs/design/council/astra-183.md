# Council #183: Astra's proposal

2026-12-08. These are test targets for Yaroslav's decision. Claude has not reviewed them.

## 1. Targets

| Measure | Proposed target | Source and reason |
| --- | --- | --- |
| Level | 5 waves; median 6–8 min, 90th percentile at most 10 min, x1, excluding pauses | #197 measures about 7 min. This is a proposed phone-session target, not a genre statistic. |
| Run | 8 levels / 40 waves; median 48–64 min of active play, excluding pauses and menus | 8 times the level target. Let players stop between levels. This is a proposal, not a genre statistic. |
| Decisions | 2–4 meaningful decisions per active minute, median per level | Proposal for phone play. A meaningful decision commits a purchase, placement, upgrade, sell, early call, or ability. Repeated taps and menu navigation do not count. Humans must judge whether the choice matters. |
| Loss points | For failed runs, fewer than 40% of losses in any one 5-wave level; at least 3 of 8 levels account for 10% or more each | Proposal to detect a single wall, not a demand for uniform difficulty. Measure the first failed wave, including wave 40 failures. Report small samples with counts. |
| Wave 40 | New players: 10–30%; experienced TD players new to Treeline: 30–50%; trained Treeline players: 50–70% | Proposal for first complete attempts on the same build and difficulty. Measure completion as holding wave 40, not merely starting it. Record prior experience and attempts. |
| Builds | At least 3 distinct builds; each has at least 80% of the best build's completion rate on held-out seeds | Proposal based on Defense Grid's multiple solutions and Rogue Tower's choices. Builds must differ in at least 2 major unit or node choices; all get the same budget and threat information. |

Use the first attempt for the skill targets. Report later attempts separately. A bot is not a human skill tier. The #197 prepare bot reached wave 40 in 53–62% of runs in the tested combinations; the weak bot still reached about wave 35. This is a warning, not proof of human difficulty. The 32-seed sample is too small for a precise completion rate. Issue #197 uses a longer 10-minute level target; this proposal asks Yaroslav to choose the shorter phone target.

The genre sources give design examples, not evidence for the numerical targets above: [Kingdom Rush early calls](https://wikily.gg/kingdom-rush/game-modes); [Bloons TD 6 freeplay after a winning round](https://teemo.dev/game-design/bloons-td-6/wiki/modes/freeplay/); [Rogue Tower paths and card choices](https://store.steampowered.com/app/1843760/Rogue_Tower/); [Defense Grid placement and multiple solutions](https://store.steampowered.com/app/18500/Defense_Grid_The_Awakening/); [Mindustry waves and resource supply](https://store.steampowered.com/app/1127400/Mindustry/). None establishes a universal session length or decision rate.

## 2. Review of the 8 economy items

| Item | Recommendation | Reason |
| --- | --- | --- |
| 1. Early call | Keep at 1 per second, with the 45 s gap | #197 reports 12–19% of earned income in tested settings. Test whether players feel forced to call early. |
| 2. Kill rewards during a lost wave | Keep | A partial defence still earns money. Check whether losses allow recovery instead of an unwinnable loop. |
| 3. Refund: 0.7 normally, 1.0 in the same build phase | Keep | Free correction supports touch input. Check that repeated buys and sells cannot produce money or erase meaningful risk. |
| 4. Peak bonus: 300 every 5 waves | Keep for testing | It gives a clear reward. Measure its share of income and whether it makes peak waves too easy. |
| 5. Reinforcements | Keep for testing | A timed response can save the line. Measure use, damage prevented, and whether free units replace other choices. |
| 6. `wave_income` 180 and Stugna 350 | Keep for testing | #197 finds income 120–180 saturated for these bots. #180 found an earlier anti-tank money wall. |
| 7. Shahed hp 100 and `machine_gun` counter | Keep for testing | The old Igla throughput wall is gone in #189. Check whether air remains a distinct threat across builds. |
| 8. Line health 100 | Keep for testing | It gives room to recover. Track line damage by wave and check whether mistakes still matter. |

These are recommendations, not new values. The #189 changes were tested together, so their individual effects are not proven.

## 3. Ideas for more active play

S, M and L are relative build sizes, not estimates of days. Test 1 idea at a time.

| Idea | Player action | Cost | Balance risk |
| --- | --- | --- | --- |
| Threat preview | Read the next wave's main threat; buy or move a counter before it arrives. | S | Perfect information can make recon nodes useless. Test partial information and compare with no preview. |
| Reinforcement prompt | Place the existing reinforcements when a marked section is under pressure. | S | A strong prompt or free units can make the ability mandatory. Measure use and prevented damage. |
| Peak reward choice | Choose 1 of 2 limited rewards after wave 5; show both before selection. | M | Random choices can create dominant builds. Use a fixed test set and equal expected value. |
| Threat inside a wave | React to a visible second group from a marked direction during the wave. | M | Surprise attacks can feel unfair or make the level harder without adding choices. Give enough warning to respond. |
| Targeted ability | Use a cooldown ability at a chosen point during a wave. | L | A strong ability can erase threats or require constant attention. Compare automatic and manual use. |

Start with the threat preview and reinforcement prompt. Do not extend the wave timer to add these choices. Test whether players notice and understand them on a phone.

## 4. Measurement plan

| Target | Mistral's bot checks | Human checks |
| --- | --- | --- |
| Level and run time | Record simulated time and x1 wall time separately, including actual gap policy. Report median and 90th percentile for completed levels. | Record active wall time, pauses, menus and interruptions separately on phones. Ask whether players want to stop. |
| Decisions per minute | Count committed actions with timestamps. The count is only a proxy. | Observe whether each choice matters, is understood, and feels rushed or idle. Record the same action count. |
| Loss points and wave 40 | Compare weak, prepare and evolutionary policies on identical seeds. Record first failed wave, line health and completion. | Compare first attempts by prior TD experience. Record later attempts separately. Ask why each loss happened. |
| Build variety | Search with the new economy. Confirm at least 3 distinct builds on the same held-out seeds. Report completion and uncertainty. | Ask players to try different builds. Check whether each is understandable and enjoyable. |
| Economy and dynamics | Record income by source, purchases, unused budget, ability use and line damage. Compare one change at a time. | Observe early calls, failed taps, ability discovery and perceived fairness. Ask about tension and satisfaction. |

Use at least 128 held-out seeds per bot and build for the first screen. Report the numerator, denominator and a 95% Wilson interval for completion. Compare builds on paired seeds. Run more seeds if intervals overlap the decision threshold. Keep tuning seeds separate from confirmation seeds. Record the code and data revision, field, difficulty, bot policy, seed, speed and gap policy. A bot can exploit a rule that a person cannot see or use. The #180 search beat the hand-written bots under the old economy; repeat it under the current economy in #201.

For the first human study, recruit at least 10 new players and 10 experienced TD players. This is a discovery sample, not proof of the completion-rate targets. Record individual counts and uncertainty. Use more players before a final balance decision. Ask participants to play without coaching, then explain their choices and losses. Track trained players separately after practice. Record consent for playtest logs.

The playtest build must log a pseudonymous player and attempt ID; build and data revision; device class; field; difficulty; seed; and prior TD experience. For every event, record wall-clock and game time, wave, and pause or speed state. Log wave start, end and result; line health and damage; attacker type and leaks; budget and each income source; purchases, upgrades, placements, sells and refunds; early-call time and reward; ability use and cooldown; selected builds and node choices; previews shown; menu time; pause, exit and resume. Record loss or completion, last wave, and active level and run duration. Do not log names or contact details in game events. Verify the event definitions and offline storage before the playtest.

Claude's review is pending. Mistral's separate council work is in #203. The proposal does not claim their agreement.
