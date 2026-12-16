# Council #183 — synthesis for Yaroslav (Claude, CTO, 2026-12-08)

Inputs: Astra (#183, design), Mistral Large 4 (#203, balance), Mistral time sweep (#205), Yaroslav's decisions in #183.

## Agreed by all three
| Topic | Decision or finding |
|---|---|
| Economy items 2–8 | Keep: kill rewards always, refunds 0.7 / 1.0, peak bonus, reinforcements, income 180 + Stugna 350, Shahed 100 hp + MG, line 100. |
| Early call | 1 money/s (applied). It pays 12–19% of income: a choice, not a must. |
| Threat preview | Not a new mechanic: it is the recon branch of the tree (Yaroslav). |
| Bots vs people | Bots measure length, completion, viable builds and decision counts. Only people show feel, fairness, real skill tiers and session length. |
| Viable builds | Bots find 10 builds within 2% of the best. The open question is whether people find them. |

## Disagreement and my position
| Point | Astra | Mistral | Claude |
|---|---|---|---|
| Level length | 6–8 min | 3–3.5 min (Yaroslav) | 3–3.5 min. Yaroslav decided. |
| Loss points | measure where people lose | only one real wall (L8); need a harder early ramp | Agree with Mistral: make waves 2–4 a little harder after the time cut, then measure. |
| Bot 55–62% to wave 40 | "experienced player" tier | not a human tier | Mistral is right: bot % is a screen, not a player tier. |

## Time: how to reach ~40 s per wave (#205)
| Setting | Seconds per wave | Minutes per level | Prepare bot to wave 40 |
|---|---|---|---|
| Now (gap 45 s) | 90 | ~7 | 53–62% |
| **C1: gap 5 s, early call 1/s, foot ×1.5, field 70% deep** | **41.5** (p90 81) | **3.6** | **66%** |

Demo of 20 waves = test levels 1, 3, 4, 6 at C1: **15.1 min**, prepare bot 62%, weak bot 34%.
Only the gap moves the clock a lot; foot speed and a shorter field cut at most ~12 s of fight.

## Dynamics ideas, ranked (cost S/M)
1. Reinforcement prompt on the section under pressure (S, mechanic exists).
2. Peak reward choice after waves 5, 10, …: 1 of 2 (money / repairs / a counter unit) (M).
3. A second group inside a wave from a marked direction (M; needs warning time).

## Decisions for Yaroslav
1. Apply C1 and the 20-wave demo (levels 1, 3, 4, 6)?
2. Which dynamics idea goes into the demo: 1 only (cheap), or 1 + 2?
3. Playtest: 10 new + 10 experienced players, with the log list from #203.
