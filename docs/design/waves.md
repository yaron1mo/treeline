# Wave design (v1)

Yaroslav and Claude, 2026-12-06. Every wave generator, balance run and level uses these rules.

## 1. A wave = the mass + threats

- **Mass:** recruits (`herd` style, `direct` route). Many, weak, die easily. They add pressure and money; alone they almost never get through.
- **Threats:** 0–3 separate packets. They make the wave hard:
  - **regulars**: a squad of 4–6, `bounding`;
  - **special forces**: 1–4, `column`, smart route, try to find a hole in the defence;
  - **vehicles**: first fast (motorbike, buggy), later armour;
  - **aircraft**: recon UAV, FPV, later Shahed raids.

## 2. Four difficulty knobs

1. Size of the mass. 2. Number and type of threats. 3. Timing: threats come with the mass or apart from it. 4. Number of ways: one lane or 2–3 sides.

## 3. Rhythm in blocks of 5 waves

- A new threat type appears **alone and small** first, so the player learns it; then it mixes with the others.
- Every 5th wave is a **peak**; the next wave is a short **breather**.
- Introduction order (demo campaign): recruits + regulars → special forces → light vehicles (buggy, motorbike) → aircraft for a few waves (air defence) → armour. Endless: air defence and Shahed raids from wave 16 (1–2 raid waves in every 10).

## 4. Length

A wave lasts **20–40 s** of game time (`attacker_move_mult` 2): all units leave the edge within the first ~10 s, then the fight. A level = 10–15 waves ≈ 10–15 min with the build time.

## 5. Knowing the next wave (playtest rule)

For the playtest the Recon branch starts with the next-wave view: Radio intercepts I (attacker types of the level) is removed from the test tree; **"next wave composition" becomes the row-1 node**, the route view moves to row 2. The bot knows the next wave only when it owns that node. The game tree is not changed until Yaroslav decides after the test.

## 6. Directions (Yaroslav, 2026-12-06 22:29)

- Every map has **3 entry points** on the enemy edge: left flank, centre, right flank.
- The **mass** comes mostly from one front (usually the centre).
- **The player always sees the direction of the next wave** (arrows at the edge), without any node. The next-wave node adds what comes (the make-up).
- **No flank threats on the first levels** (little money: the player cannot build two lines). Early levels: threats come with the mass, from the same side. Flanks start from level 2–3 in the campaign and in Endless; then by the 5-wave block: waves 1–2 with the mass, 3–4 from the other flank, peak = front + 1–2 flanks, breather = one side.
- Special forces get an entry point; from there they pick their own way to the weakest spot.
- Campaign: directions fixed per level. Endless: random inside these rules.

## 7. Engineering structures in the tests

The balance bots must build wire, hedgehogs and trenches like a player (on the lanes of the coming wave, paid from the budget, with the Engineering node rules), not run without them.
