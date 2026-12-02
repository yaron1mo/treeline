# Weekly challenge: score, rewards, modifier, fund

Proposal by the designer agent, 2026-11-29, for issue #22. Status: **open, for Yaroslav**. This file changes no "Decided" item in `progression.md`. All numbers are placeholders; Claude measures them.

## 1. Goal

One short, fair contest each week. Same map, same seed and same modifier for all players. The player tries again and again to beat a score. The week supports one fund. No own server. No loot boxes.

## 2. Why events like this work (reference, not copy)

Events in Air Defense TDS work for four reasons. (1) The rules are fixed, so a score means something. (2) The time limit makes the player return. (3) The reward is visible before the start. (4) A retry costs only 3–5 minutes. We keep these four reasons. We do not copy their content, currency or reward items.

## 3. Player experience

On Monday the player sees a card on the main menu: the map, the modifier, the fund, the reward tiers and the time left. The player starts a run in one tap. After the run the player sees the score, the tier reached and the rank among friends and in the world. The player tries again at once. The best score counts. When the week ends, the player gets a cosmetic reward for the best tier reached, and a new card appears. Missing a week costs nothing.

## 4. Rules

### 4.1 Week, map, seed, modifier (no server)

| Item | Rule |
| --- | --- |
| Week | Week number counted from a fixed start date, in UTC. The week changes on Monday 00:00 UTC. |
| Seed | A hash of the week number. The same on all phones. |
| Map | Taken from a list in a data table. The order is a fixed shuffle that does not repeat a map inside one cycle. |
| Modifier | Taken from a list in a data table with the same method. Never the same modifier two weeks in a row. |
| Modifier list | The decided list: night, fog, EW, two directions. More later (data rows, not code). |
| Waves | A fixed wave list for the week. Difficulty grows from wave to wave (decided). Median 7–10 waves, 20 at most (decided). |
| Squad | Open (progression.md, "Weekly challenge squad"). Nothing carries over from other modes (decided). See question 1. |

The phone reads the week from its clock. A user can change the clock. The platform leaderboard is the check (see section 7, item 6).

### 4.2 Score formula

The score comes only from the run result. It does not depend on money paid.

| Part | Rule | Why |
| --- | --- | --- |
| Waves | Points for each wave cleared. Later waves give more. | The main goal: survive. |
| Base | Points for the health of the base at the end. | A clean defence is better. |
| Efficiency | Points for money not spent at the end. | A smart, cheap build wins over a rich one. |
| Speed | Points for each wave called early (the player taps "next wave" before the timer). | Risk and reward. Fits a 3–5 minute session. |
| Losses | Points taken for each unit lost. | A unit has a name. A loss must hurt. |

`score = 1000 × waves + 5 × base% + money_left ÷ 10 + 50 × early_calls − 100 × units_lost` (all weights are placeholders).

A failed run (base destroyed) scores only the waves cleared. It still counts as a try.

### 4.3 Tries

The number of tries is not limited. The best score counts. No ad is needed to try again. No ad gives a score advantage.

### 4.4 Reward tiers (cosmetic only)

Tiers use fixed score limits, not the rank (a rank needs a server). Claude sets the limits for each week with a bot run (a "par" score).

| Tier | Limit | Reward (cosmetic) |
| --- | --- | --- |
| Participation | Finish one run | A week badge in the collection |
| Bronze | 50% of par | A call-sign frame |
| Silver | 80% of par | A helmet paint for one unit type |
| Gold | 100% of par | A skull badge (a veteran look) with the week's modifier as the picture |
| Top | Top 100 on the platform board | A rare gold frame with the week number |

The player knows each reward before the week starts. Nothing is random. No reward is in a shop, and no reward changes the battle. A reward of an old week cannot be got later (this is the reason to return). The collection shows all weeks.

### 4.5 Fund of the week and donations

The fund is one data row for each week: fund name, short text (2 lines), link, picture. The player sees it on the card, on the result screen and in the collection.

The first version does not collect money. Reason: store rules for donations in an app are strict, and only checked non-profit organisations may use them. The game shows the fund and opens the fund's own page. See question 3 for other options.

The fund does not change the score or the rewards. A player who gives nothing loses nothing.

## 5. What the player sees

| Moment | Screen |
| --- | --- |
| Before | The week card: map picture, modifier icon, fund, the reward tiers with the best tier reached, time left, "Start". |
| Before the run | A 2-line briefing of the modifier ("Night: long-range shooters see less"). |
| During | The normal battle HUD, plus the score and the tier line. A tier sign lights up when the player reaches it. |
| After | Score split into its 5 parts, the tier, the rank among friends and in the world, "Try again", and a small line about the fund with the link. |
| Week end | A short pop-up the next time the game starts: the best tier, the reward, the new card. |

## 6. How it connects to decided items

| Decided item | Link |
| --- | --- |
| Same map, seed and modifier for all; local score; platform leaderboard; cosmetic tiers; no loot boxes; one fund each week | Sections 4.1, 4.2, 4.4, 4.5 |
| Separate progress for each mode; nothing carried over | The mode has no wounds, no experience and no barracks. Cosmetic rewards are the only thing that stays. |
| Enemy variety from modifiers and wave content | The modifier is the main change of each week. No new enemy type is needed. |
| Short sessions; no forced ads | Section 4.3. A run takes 3–5 minutes. |
| Waves: median 7–10, at most 20, growing difficulty | Section 4.1 |
| Squad slots: 3, recon drones in a separate slot | The weekly squad rule (question 1) uses the same slots. |

## 7. What Claude must build or measure

1. **Run setup and run result** for this mode: map, seed, wave list, modifier, squad, score parts. The same seed and the same player commands must give the same result.
2. **Seeded Sim.** No random call outside the seed. A test replays one run twice and compares the score.
3. **Score table and weights** in `unity/Assets/Data`. Measure that a skilled bot, a weak bot and a "build everything early" bot get clearly different scores. No single trick may win each week.
4. **Par score** for each week with the balance tools. Gold must be possible, but not easy. Target: about 1 in 5 active players (confirm after release).
5. **Modifier rows** in a table, with the effect on Sim (night, fog, EW, two directions).
6. **Leaderboards.** Check that Game Center and Google Play Games support a board for each week (or a weekly time span). Check how to stop a changed phone clock and a fake score. A leaderboard without a server cannot be fully safe. A cheater only hurts the rank, never a reward (rewards use local limits, except the Top tier). We accept this risk.
7. **Analytics events:** week start, run start, run end (score parts), tier reached, fund link tap.

## 8. Open questions

**1. Which squad does the weekly challenge use?** (also an open item in progression.md)
- (a) The player's own barracks. Simple, but a strong barracks beats skill. Breaks "same for all".
- (b) A fixed squad given by the week (3 slots + recon). Fair, but the player has no squad choice.
- (c) The player picks 3 types from a fixed list of the week; all units have base level.

Recommendation: **(c)**. Reason: same for all, and the squad choice (the main depth of the game) stays. (b) removes the choice, (a) removes fairness.

**2. How many tiers?**
- (a) Bronze, silver, gold + participation.
- (b) The same, plus a top tier from the platform board (this proposal).
- (c) Only the platform rank; no local tiers.

Recommendation: **(b)**. Reason: local tiers work offline and for a player who is never in the top 100. The top tier is a small honour for those who compete.

**3. How does the fund get money?**
- (a) Link only: the game shows the fund and opens the fund's page. No money in the game. Lowest store risk.
- (b) A share of the ad income of the week goes to the fund. The game shows a public total after the week. It needs a clear promise, a report and a legal check.
- (c) In-app donation through the store. High store risk; only for checked non-profit organisations.

Recommendation: **(a) for release, (b) later** if Yaroslav wants a real share. Reason: (a) is safe and quick. (b) is a public promise; if the total is not shown, it hurts trust.

**4. Who chooses the fund, and how does the game get the data?**
- (a) Yaroslav chooses. The fund list ships inside the game (weeks are planned months ahead).
- (b) The same list in a small static file on a web host (no server logic). The game reads it, and uses the list inside the game if the read fails.

Recommendation: **(b)**. Reason: a fund can change or leave fast, and no store review is needed. Check: fund names are real organisations. The rule "no real names" is for gameplay. Does Yaroslav accept real fund names on the card, and does the legal check (store, country) pass?

**5. When does the week change?**
- (a) Monday 00:00 UTC (this proposal).
- (b) Friday 00:00 UTC, so that a week has two weekends.

Recommendation: **(a)**. Reason: simple. (b) gives more play time on free days, but players who join late lose days.

**6. Can the player buy help in a run?**
- (a) No. No ad and no money gives a better score (this proposal).
- (b) An optional ad gives one "save a unit" help, as in a normal battle.

Recommendation: **(a)**. Reason: the contest is fair only if nothing can be bought. It also keeps the "no forced ads" rule simple.
