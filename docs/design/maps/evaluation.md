# How we score a map (draft, 2026-12-07)

A map is interesting when the player must make choices, and the choices change the result. We measure this in 2 steps: the bot first, then people.

## Step 1. Bot runs (Mistral, 200 runs per map, 40 waves)

| # | Metric | What it shows | Good | Bad |
|---|---|---|---|---|
| 1 | Placement spread | Number of different defender layouts in the top 10% of bot runs | 3 or more | 1 layout wins always |
| 2 | Terrain value | Last wave with best use of terrain, minus last wave on a flat copy of the map | +3 waves or more | 0 to +1 (terrain is decoration) |
| 3 | Route spread | Share of attackers on the most used of the 3 entries | 50% or less | more than 70% |
| 4 | Close calls | Waves where the line falls below 70% and the player survives | 2 to 5 per level | 0 (too easy) or a loss every time |
| 5 | Re-planning | Share of waves where the best bot moves or adds a defender after it sees the next wave direction | 30% or more | 0% (place once, wait) |
| 6 | Fairness | Spread of the last wave across seeds | ±3 waves | ±8 waves (luck decides) |

## Step 2. People (web test)

Ask 3 questions after each level:

1. Did you change your plan during the level? (yes/no)
2. Which moment do you remember? (free text)
3. Do you want to play this map again? (1–5)

A map passes when 2 or more bot metrics are bad at most, and the replay score is 3.5 or more.
