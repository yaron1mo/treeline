# Concept style standard (every new unit)

Written by Claude (CTO), 2026-12-01, after Yaroslav rejected the commander and asked to redo the fat pig: "У нас виходить дуже сильний якийсь дисбаланс між деталізацією рекрутера і деталізацією командира з жирним. Якось немає стандарту якогось." and "вигляд має бути … як зверху … нахил. Десь хоча б 45 градусів … чому голова трошки більше".

The approved recruit (`approved/recruit/final/straight-ready-01.png`, `diagonal-ready-01.png`) IS the standard. A concept that does not pass the checks below goes back. Yaroslav does not see it.

## 1. Camera

- We look at the unit **from above at about 45°** (not at eye level). We see the top of the helmet or cap; the body is short under it (foreshortened); the feet are close under the body.
- Two views: straight (faces the viewer) and front-left diagonal. Light from the top-left.

## 2. Proportions (chibi, as the recruit)

- Head + helmet = **about 45–50 % of the unit height**. Big head, short body, short legs.
- Recruit: body about 50 px high, 36 px wide, on 80 × 80. Bigger units keep the SAME head-to-body logic; they grow in body mass, not in realism.

## 3. Detail level (the most important rule)

- Draw at the **native size** (80 × 80, or 96 × 96 for big units), not a big picture scaled down.
- **At most 24 colours** per unit (the recruit uses about 20). One shared attacker palette (`approved/palette-a-clean.png`) + the agreed zombie tones.
- 1 px dark outline on the outer silhouette. 2–3 tones per material. No soft gradients, no noise, no thin lines of 1 px inside the body.
- Small details (badges, straps, pockets) only if they read at 1× as a cluster of at least 2 × 2 px. Otherwise leave them out.

## 4. Character tone

- Satire, cute-grotesque pigs (not realistic boars). Attackers are a little zombie (grey-green skin patches, dull eyes), but the recruit level of zombie is the base: do not make one unit much darker than the others without a reason.

## 5. How Terra makes a concept

1. Give the image generator the **approved recruit as the input image** (style reference). Do not start from text only.
2. Ask for the new unit "in exactly the same pixel-art style, camera angle, proportions and detail level as the reference".
3. Bring the result to the native grid and to ≤ 24 colours.
4. **Self-check before delivery:** a sheet with the recruit and the new unit side by side at 1× and 4×; count the colours; check the head ratio and the camera angle. Write the numbers on the sheet.
