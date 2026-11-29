# Campaign structure and level design

Proposal by the designer agent, 2026-11-29, for issue #21. Status: **Open**. Nothing here changes a "Decided" item in `progression.md`. Squad slots: [squad-selection.md](squad-selection.md) (PR #24, open). Units: [unit-roster.md](unit-roster.md). Maps: [maps/README.md](maps/README.md). Story text is not written here. Places that need Yaroslav are marked **[STORY]**.

## 1. Goal

A story campaign of 10–15 hours. Each level teaches one new thing. The player always has a reason to change the squad. A level is one 3–5 minute session.

## 2. Player experience

The player opens the next level and reads a short brief: map, modifier, forecast. The player picks a squad and fights 5 to 20 waves. After the level, one new unit, upgrade or slot arrives. The next level uses it, or uses the answer to it. Every few levels a new modifier (night, fog, EW, two directions) turns the same units into a new problem. At the end of a chapter, a longer level mixes everything the chapter taught, and a new squad slot opens.

## 3. Rules

| # | Rule | Reason |
| --- | --- | --- |
| 1 | **One new element per level.** An element is an attacker type, a defender type, an upgrade or a modifier. A unit reward after the level does not count. | The player learns one thing at a time. |
| 2 | **Counter first.** The reward after level N is the counter to the threat of level N+1. | The player can win by choosing, not by luck. |
| 3 | **One modifier per level** in chapters 1–2. Two modifiers from chapter 3. | Keeps the learning clean. |
| 4 | **Waves per level:** 5–8 in chapter 1, median 8–10 later, at most 20 (decided). Only chapter finales have more than 12. | Decided: median 7–10, maximum 20. |
| 5 | **Threat grows from wave to wave.** Mistral's wave generator builds the waves from a level row (section 8). A new attacker type first appears in wave 2–4, after an easy wave, so the player sees it before it is a crisis. | Decided: difficulty grows by wave. |
| 6 | **Each level has a squad test:** the wave needs at least one type that the player does not want to leave out. No one squad wins all levels (measured later by `mistral/squads`). | Decided: the squad choice must be hard. |
| 7 | **Slots open with chapters:** 3 at start, 4 after chapter 1, 5 after chapter 2, 6 after chapter 3 (proposal of PR #24, not decided). Recon drones have their own slot. | Decided: 3 slots at start. The opening order is open. |
| 8 | **A lost level can be replayed at once** and costs nothing. Money in a level does not carry over. Experience and surviving units do (decided). | Short sessions; no punishment loop. |

## 4. Mission modifiers

Each modifier changes what the player must take. No new unit is needed.

| Modifier | Rule (simple) | First level | Squad pressure | What Claude builds |
| --- | --- | --- | --- | --- |
| Night | Defender sight is short. Attackers with night vision (special forces, modern tank) keep full sight. | 5 | The sniper loses range. Recon drone and mortar gain value. | A `night` row: sight multiplier by `nvg` flag. |
| Fog | Sight is short for **both** sides. The forecast is less exact (a range, not a number). Drones see half as far. | 9 | Long-range units and recon drones weaken. Close fire gains. | A `fog` row: sight multiplier for all. |
| EW | The attacker has 1–2 EW stations on the map from a set wave. The player sees the effect (shake, smoke), not the zone (decided). Radio FPV and bomber drones fail inside the zone. | 27 | Drone squads must kill the station (mortar, sniper) or use fibre-optic. | A level row that places an attacker `ew_station`. |
| Two directions | The enemy comes from two edges or two lanes. The line cannot be thin on one side. | 15 | One strong point fails. The squad needs cheap fill units. | A level row with two spawn points. Check Sim and map files. |

## 5. Chapters

Length estimate: 60 levels. A level takes about 6 minutes with brief and squad choice, and more with a retry. With retries, upgrades and the barracks: about 12 hours. Claude must measure the real wave time, because it sets the final length.

| Chapter | Levels | Theme | New attackers | New defenders and tools | New modifiers | Slots after | Maps (category) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Open ground **[STORY]** | 1–12 | Basics on steppe, belts and farms | recruit, regular, motorbike, buggy, van, special forces, old tank, MRAP | rifleman, mortar, machine gunner, sniper, recon drone, anti-tank, air defence | night, fog | 4 | Forest belts, Overlook, Farmstead, Forest and steppe, Left hill, Old trenches, Valley, Burned edge, Wreck field, Grove islands |
| 2. Eyes **[STORY]** | 13–24 | Drones and two fronts | recon UAV, FPV (radio) | bomber operator, FPV operator, EW station, howitzer call | two directions | 5 | Ruined bridge, River bend, Confluence, Ridge, Long slope, Gully mouth, Enemy heights, Overlook (return) |
| 3. Forest and night **[STORY]** | 25–36 | Short sight, EW war | EW team, IFV | rocket salvo call | EW; night and fog together | 6 | Clearings, Forest road, Sunflower, Forest and steppe (return), Grove islands (return), Burned edge (return) |
| 4. Villages **[STORY]** | 37–48 | Close fight, carriers, air | helicopter, one-way drone (rare) | air strike call | any two modifiers | 6 | Village street, Crossroads, Farmstead (return), Open steppe |
| 5. Iron **[STORY]** | 49–60 | Everything together, large waves | modern tank, fibre-optic FPV, one-way drone (often) | full upgrade paths | any pair | 6 | Forest belts (winter and night), Wreck field, Enemy heights, Open steppe |

The map list is a plan. All 22 maps and Forest belts fit. Each map is used 2–3 times with a new wave list, direction or modifier (question 3).

## 6. The first 15 levels

Forest belts is the first map and the tutorial. It comes back at level 5 (night) and level 12 (chapter finale). Early levels use maps that `maps/README.md` rates Easy or Medium.

| # | Map | Waves | New element | First wave of the new element | Modifier | Reward after the level | Squad test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Forest belts | 5 | Attacker: recruit. Defender: rifleman. The player learns to place, earn and upgrade. | 1 | none | Mortar | No choice. The squad is fixed. |
| 2 | Overlook | 6 | Attacker: regular (low armour) | 2 | none | Machine gunner | Fixed squad: rifleman and mortar. The regular shows why upgrades matter. |
| 3 | Farmstead | 6 | Attacker: motorbike (runner) | 3 | none | Sniper | First squad screen: 3 slots, 3 types. The machine gunner is the answer to the runner. |
| 4 | Forest and steppe | 7 | Attacker: buggy (raider) | 3 | none | Recon drone (own slot) | First hard choice: 4 types for 3 slots. A forest left and a steppe right need different units. |
| 5 | Forest belts | 7 | Modifier: **night** | 1 | night | none | The sniper loses range. The player learns that sight is a resource. |
| 6 | Left hill | 8 | Attacker: van (soft carrier) | 3 | none | none | The van must die before it unloads: a machine gunner on the hill, or a mortar for the unloaded group. |
| 7 | Old trenches | 8 | Upgrade: **experience** (a surviving unit gets cheap upgrades) | – | none | none | Depends on the open item "death or wounded". The player keeps one veteran alive on purpose. |
| 8 | Valley | 8 | Attacker: special forces (elite infantry) | 4 | none | none | Sniper or mortar. Machine guns lose. |
| 9 | Burned edge | 9 | Modifier: **fog** | 1 | fog | Anti-tank team | The burned strip gives no cover. The recon drone is weak in fog, so the close fight decides. |
| 10 | Wreck field | 9 | Attacker: old tank | 4 | none | none | Without anti-tank the tank walks through. The first "must take" unit. |
| 11 | Grove islands | 10 | Attacker: MRAP (carries special forces) | 4 | none | none | Small arms do not stop it. Anti-tank in one grove, a sniper in another for the unloaded troops. |
| 12 | Forest belts (**chapter finale**) | 12 | none; a mix of all ground types | – | none | Air defence, **slot 4**, chapter 2 | Four slots, but the wave needs five answers. **[STORY]**: end of chapter 1. |
| 13 | Ruined bridge | 8 | Attacker: recon UAV (spotter) | 2 | none | Bomber operator | Air defence or machine gunner kill the spotter. If it lives, the FPV strike follows. |
| 14 | River bend | 9 | Attacker: FPV (radio) | 3 | none | FPV operator | Mortar and sniper are the targets. Air defence or machine gunner is the answer. |
| 15 | Confluence | 10 | Modifier: **two directions** | 1 | two directions | EW station | One strong point fails. The squad must cover two lanes. |

Wave counts of the 15 levels: shortest 5, median 8, longest 12. All are inside the decided range.

## 7. How a level uses a map (Forest belts as the reference)

A map gives the defender functions (hold points, choke points, cover lines). A level gives the enemy. One map gives many levels when four rows change:

| Row | Example for Forest belts |
| --- | --- |
| Wave list and count | Level 1: 5 waves of recruits. Level 12: 12 waves of all ground types. |
| Modifier | Level 5: night. A winter version comes later (decided). |
| Enemy direction | A second spawn point turns it into a "two directions" level. |
| Allowed squad | The finale can bar one unit type, so the player must find another answer. |

## 8. What Claude must build or measure

1. **Level table** `unity/Assets/Data/levels.csv`: `level`, `chapter`, `map`, `waves`, `modifier`, `spawn_points`, `new_attacker`, `first_wave_of_new`, `reward_unit`, `reward_slot`. Mistral's wave generator reads it. `waves.csv` stays the 20-wave prototype.
2. **Modifier rows** for night, fog, EW and two directions (section 4). Check that the Sim has a sight multiplier per side and a second spawn point.
3. **Wave time.** The target is 3–5 minutes per level. If a 12-wave finale takes 8 minutes, split it (question 6).
4. **"Counter first" test.** For levels 4, 6, 8, 10, 11, 14: a squad without the counter must lose or lose badly; a squad with it must win. If both win, the level does not teach.
5. **Squad test** for each level, when the roster is final and the `squads` run exists.
6. **Total length.** Wave time × levels × retry rate. If it is below 10 or above 15 hours, change the number of levels, not the wave count.

## 9. Connection to decided items

Uses: waves per level (max 20, median 7–10); squad before each mission (3 slots, own recon slot); forecast by intelligence level; enemy variety from waves and modifiers; Forest belts is the reference map; separate progress per mode (this is the story roster); mortar as starting unit; no pair hints; EW zone not shown; no loot boxes, no forced ads. Endless and the weekly challenge can use the same maps and level rows with their own roster.

## 10. Open questions

1. **Campaign size.**
   - A: 40 levels (about 8 hours).
   - B: 60 levels (about 12 hours).
   - C: 80 levels (about 16 hours).
   - Recommendation: B. It fits "10–15 hours" in the middle. Claude must check the wave time first.
2. **Level order.**
   - A: fully linear.
   - B: linear in chapter 1; from chapter 2 the player picks 1 of 2 levels (both are needed to open the finale).
   - C: free choice of all levels in a chapter.
   - Recommendation: B. Chapter 1 teaches in order. Later, a choice adds replay and different squads, but each level keeps a clear place.
3. **Map reuse.**
   - A: each map once (23 levels, too few).
   - B: each map 2–3 times with a new wave list, modifier or direction.
   - C: make many more maps.
   - Recommendation: B. Maps cost art time. A known map is played better, and the story can use "the belts again".
4. **Unlock order in chapter 1.** The table gives mortar, machine gunner, sniper, recon drone, anti-tank, air defence.
   - A: this order (the counter comes before the threat).
   - B: sniper before machine gunner (more fun early, but the runner is then a problem).
   - C: the player picks the next unit from two.
   - Recommendation: A. It follows rule 2 and needs no new screen.
5. **Modifier order.**
   - A: night at level 5, fog at 9, two directions at 15, EW at 27.
   - B: fog before night.
   - Recommendation: A. Night has one simple rule (sight is short). Fog adds a loss of forecast.
6. **Long finales.**
   - A: one run of 12–20 waves.
   - B: two halves with a save point between them (for levels above 12 waves).
   - Recommendation: B, if Claude measures more than 5 minutes for the finale. This keeps sessions short.
7. **Slots by chapter.** The 4–5–6 table comes from PR #24. Decide it there. This file needs only the answer.
8. **Where the story needs Yaroslav [STORY].**
   - Name and theme of each chapter (section 5).
   - The tutorial character and who speaks in the brief (open item "Story").
   - The end of chapter 1 (level 12), level 60, and the nuclear ending (`progression.md`, section 3): is it the reward of chapter 5, or a separate goal?
   - Recommendation: write the story after question 1 is decided. The level table does not depend on the text.
