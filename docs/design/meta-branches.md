# Meta upgrade trees of the base

Proposal by the designer agent, 2026-11-30, issue #72. Yaroslav decides. Nothing here is **Decided**.

Goal: give the player upgrades of the base that make whole groups better and unlock things. Unit upgrades (paths of one unit) are not here; see [progression.md](progression.md), section "Final defence roster".

## Player experience

After a battle the player spends base points on one of three branches. Each branch has 10 upgrades. A branch is a short list; the player reads each node in one line. Some nodes need a node of another branch, so the player plans a route through the three branches. FPV, for example, needs the bomber racks (Drones) and the anti-tank school (Assault).

## Rules

- 3 branches, 10 nodes each, tiers 1–4. A node needs all nodes in its `requires` list.
- Nodes give rights and group bonuses. The unit upgrade still costs money (experience gives a discount). This matches the decided rule: steps 2 and 3 need the meta branch level.
- Percent values are examples. Claude sets the numbers in the data tables.
- Cross-branch links: a5→d5, d4→a10, d1→i3, d1→i7, a4→i9.

## Connection to decided items

Slots (6 at start; here +2), forecast items, retreat upgrade, mortar in fire support, sniper = intelligence, FPV unlock rule, UGV late, EW in Drones, three support calls at release, no loot boxes. The slot count rises 6 → 8 only here; the barracks size is a different number.

## Assault

Ground units: more slots, tougher and sharper soldiers, then robots. Steps 2 and 3 of the infantry and grenadier unit paths open here.

| id | name | tier | requires | effect | why |
| --- | --- | --- | --- | --- | --- |
| a1 | Barracks drill | 1 | – | +1 squad slot (7 in total). | More types in one squad is the main way to get depth. |
| a2 | Body armour | 1 | – | Ground units get +15% HP. | Plates and helmets keep soldiers alive longer. |
| a3 | Range practice | 1 | – | Ground units get +10% accuracy. | Real armies train shooting first. |
| a4 | Veteran training | 2 | a2, a3 | Opens step 2 of the assault unit paths. | Experienced soldiers learn a second role. |
| a5 | Anti-tank school | 2 | a1 | Opens the Igla and Stugna paths of the grenadier. | This line holds the early waves; it is also the key for FPV. |
| a6 | Field medicine | 2 | a2 | Ground units slowly regain HP when no enemy is near. | Simple first aid; wounds only, no fatigue. |
| a7 | Fire discipline | 3 | a4 | Ground units get +15% damage. | Trained squads shoot as one. |
| a8 | Second line | 3 | a4 | +1 squad slot (8 in total). | A deeper position holds more types. |
| a9 | Master training | 4 | a7 | Opens step 3 of the assault unit paths. | Veterans earn their badge. |
| a10 | Robot platforms | 4 | a8, d4 | Opens the machine-gun UGV and the grenade-launcher UGV. | Cheap robots replace soldiers; they need drone operators. |

## Birds (Drone forces)

Everything that flies, plus EW and the recon drone. One path improves the FPV type. One path makes drones cheaper and more numerous.

| id | name | tier | requires | effect | why |
| --- | --- | --- | --- | --- | --- |
| d1 | Recon optics | 1 | – | Recon drone sight radius +25%. | Recon drone has no branch; it belongs to the drones, so its stats grow here. |
| d2 | Bomber racks | 1 | – | Bomber drone carries more: +1 bomb. | The bomber is the base of the drone line. |
| d3 | Spare batteries | 1 | – | Drones stay in the air 20% longer. | Battery life limits real drones. |
| d4 | Operator course | 2 | d2 | Opens step 2 of the drone unit paths. | A trained operator flies a better line. |
| d5 | Improvised FPV | 2 | d2, a5 | Unlocks the FPV drone (radio, stopped by EW). | Needs the bomber line and the anti-tank line (decided rule). |
| d6 | Cheap parts | 3 | d5 | FPV build cost -20%. | Scaling path: the real FPV costs a few hundred dollars. |
| d7 | Factory FPV | 3 | d5 | Improved FPV: +20% damage, longer range. | FPV type path: a factory makes a better drone. |
| d8 | EW station | 3 | d4 | Unlocks the mini EW station (support utility). | EW belongs to the drone branch (decided). |
| d9 | Fibre-optic FPV | 4 | d7 | Top FPV: EW does not stop it. | FPV type path: a cable cannot be jammed. |
| d10 | Bulk order | 4 | d6 | Each FPV slot gives +1 FPV per battle. | Scaling path: more drones for the same slot. |

## Intelligence

Information first: what comes, how many, and which way. Then fire support: calls and the mortar. The recon drone is a utility of the Drones branch (see open question 1).

| id | name | tier | requires | effect | why |
| --- | --- | --- | --- | --- | --- |
| i1 | Level briefing | 1 | – | Shows the number of waves and the attacker types of the level. | First forecast item (decided). |
| i2 | Wave watch | 2 | i1 | Shows the composition of the next wave. | Second forecast item. |
| i3 | Best route | 4 | i2, d1 | Shows the best enemy route. | Last forecast item; the recon drone gives the data. |
| i4 | Howitzer call | 1 | – | Unlocks the howitzer support call (aimed by hand). | First support call at release. |
| i5 | Rocket salvo | 3 | i4 | Unlocks the rocket salvo support call. | Second support call. |
| i6 | Air strike | 4 | i5 | Unlocks the air strike support call. | Third support call; strongest, longest cooldown. |
| i7 | Recon-linked call | 3 | i4, d1 | Artillery can call itself on targets that the recon drone sees. Manual aim stays. | Decided: automatic call through the recon drone. |
| i8 | Mortar tactics | 2 | i1 | Opens smoke and mines for the mortar. | Mortar is the fire-support base unit (decided). |
| i9 | Sniper school | 3 | a4 | Opens the sniper path of the marksman. | Sniper belongs to intelligence (decided). |
| i10 | Orderly retreat | 2 | i1 | Retreat from a battle keeps a part of the earned money. | The retreat ability is upgradeable (decided). |

## What Claude must build or measure

1. A data table `meta_nodes.csv` (id, branch, tier, requires, effect type, value). Effects are `behaviour` rows, not code on a node name.
2. A check that each branch is used: measure how often each node is in a winning run (a dead branch is not allowed; imbalance is).
3. Measure the smallest slot count that works (6, 7, 8) with `mistral/squads`.

## Open questions for Yaroslav

1. **Recon drone upgrades: Drones or Intelligence?** (a) Drones (recommended): the recon drone is a drone; its stats (d1) grow with the other drones; Intelligence keeps the information and the calls, and links to d1. (b) Intelligence: one branch holds all information. (c) Split: sight in Drones, the link to artillery in Intelligence (now).
2. **Branch size:** (a) 10/10/10 (recommended: enough for a 30–50 hour counter if each node costs more than the last). (b) 8/8/8. (c) 12/12/12.
3. **Where do the slots come from?** (a) Assault gives 2 slots (7 and 8; recommended: simple). (b) Slots also come from the chapters. (c) One slot per branch.
4. **Is the number of waves a separate forecast item?** (a) Joined with attacker types in i1 (recommended: saves a node). (b) Separate node.
5. **Support calls: all three in Intelligence?** (a) Yes (recommended: one category, decided). (b) Air strike goes to Drones (aircraft are "birds").
6. **EW and fibre-optic FPV:** should the player get a node that makes own EW safe for own radio drones? (a) No (recommended: keep 10). (b) Yes, replaces d10.
7. **Cost of nodes:** points per tier, or money? Claude proposes numbers after your choice.
