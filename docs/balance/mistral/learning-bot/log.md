# Learning log — issue #180 self-learning bot

Evolutionary search: population 48, 16 fresh seeds per genome per generation (new seeds every
generation), elite 4 kept, 20 generations run. Fitness = mean last wave held on the 8 test
levels of #178. Target: wave 40. Confirmation of the top 5 on 32 new seeds: see report.md.


## Generation 1 — best mean last wave 18.44 (top 5: 18.44, 18.06, 18.06, 18.06, 17.88)


Best strategy (g36):

  L1: slots Rifle squad, Grenadier (RPG), Mortar crew, Recon drone, Machine gunner; buys d7 (Recon optics 1) > i3 (Radio intercepts III) > d3 (EW station) > a1 (Rifleman II) > i6 (Sniper) > a6 (Robotic platforms) > d2 (Improvised FPV) > i7 (Mortar ammo); no structures; upgrades Machine gunner, Sniper, MANPADS team (Igla type), ATGM team (Stugna type), Marksman first; keeps 0 money back; refills before upgrades

  L2: slots Rifle squad, Recon drone, Grenadier (RPG), MANPADS team (Igla type), Sniper, Grenade-launcher UGV; buys a4 (Field medicine) > i3 (Radio intercepts III) > d8 (Recon optics 2) > d7 (Recon optics 1) > a1 (Rifleman II) > a5 (Machine gunner) > i7 (Mortar ammo) > i2 (Next wave composition) > d4 (Factory FPV) > a3 (Fire discipline) > i8 (Mortar crew) > a2 (Grenadier school); 3 hedgehog on the front (centre); 1 barbed wire on the flank; 1 trench on the flank; 2 hedgehog on the front (centre); 1 barbed wire on the flank; 3 barbed wire on the flank; upgrades Machine gunner, Sniper, MANPADS team (Igla type), ATGM team (Stugna type), Marksman first; keeps 0 money back; upgrades before refills

  L3: slots Rifle squad, Mortar crew, Recon drone, Grenadier (RPG), EW station; buys d5 (Fibre-optic FPV) > d4 (Factory FPV) > d3 (EW station) > d2 (Improvised FPV) > d1 (Bomber) > i8 (Mortar crew) > i7 (Mortar ammo) > i4 (Howitzer call) > d8 (Recon optics 2) > a8 (Prepared positions) > i6 (Sniper) > d7 (Recon optics 1) > d6 (Recon slot) > a6 (Robotic platforms) > a5 (Machine gunner) > a3 (Fire discipline) > a7 (Engineering training) > a2 (Grenadier school) > a1 (Rifleman II) > i2 (Next wave composition); 3 trench on the front (centre); 2 hedgehog on the flank; upgrades Machine gunner, Sniper, MANPADS team (Igla type), ATGM team (Stugna type), Marksman first; keeps 0 money back; refills before upgrades

  L4: slots Rifle squad, Grenadier (RPG), Mortar crew, Recon drone, ATGM team (Stugna type), Sniper, Machine gunner; buys d5 (Fibre-optic FPV) > d4 (Factory FPV) > d3 (EW station) > d2 (Improvised FPV) > d1 (Bomber) > i8 (Mortar crew) > i7 (Mortar ammo) > i4 (Howitzer call) > d8 (Recon optics 2) > a8 (Prepared positions) > i6 (Sniper) > d7 (Recon optics 1) > d6 (Recon slot) > a6 (Robotic platforms) > a5 (Machine gunner) > a3 (Fire discipline) > a7 (Engineering training) > a2 (Grenadier school) > a1 (Rifleman II) > i2 (Next wave composition); 3 trench on the front (centre); 2 hedgehog on the flank; upgrades Machine gunner, Sniper, MANPADS team (Igla type), ATGM team (Stugna type), Marksman first; keeps 0 money back; refills before upgrades

  L5: slots Rifle squad, Grenadier (RPG), Mortar crew, Recon drone, MANPADS team (Igla type), Sniper, Machine gunner, EW station; buys d5 (Fibre-optic FPV) > d4 (Factory FPV) > d3 (EW station) > d2 (Improvised FPV) > d1 (Bomber) > i8 (Mortar crew) > i7 (Mortar ammo) > i4 (Howitzer call) > d8 (Recon optics 2) > a8 (Prepared positions) > i6 (Sniper) > d7 (Recon optics 1) > d6 (Recon slot) > a6 (Robotic platforms) > a5 (Machine gunner) > a3 (Fire discipline) > a7 (Engineering training) > a2 (Grenadier school) > a1 (Rifleman II) > i2 (Next wave composition); 3 trench on the front (centre); 2 hedgehog on the flank; upgrades Machine gunner, Sniper, MANPADS team (Igla type), ATGM team (Stugna type), Marksman first; keeps 50 money back; refills before upgrades

  L6: slots Rifle squad, Grenadier (RPG), Mortar crew, ATGM team (Stugna type), MANPADS team (Igla type), Sniper, Machine gunner, EW station; buys d3 (EW station) > d8 (Recon optics 2) > i6 (Sniper) > d7 (Recon optics 1) > i7 (Mortar ammo) > a8 (Prepared positions) > i2 (Next wave composition) > d2 (Improvised FPV) > i4 (Howitzer call) > a2 (Grenadier school) > a1 (Rifleman II) > i8 (Mortar crew) > a7 (Engineering training) > a3 (Fire discipline) > a5 (Machine gunner) > a6 (Robotic platforms) > d5 (Fibre-optic FPV) > d1 (Bomber) > d4 (Factory FPV) > d6 (Recon slot); 3 trench on the front (centre); 2 hedgehog on the flank; 3 barbed wire on the flank; upgrades Sniper, ATGM team (Stugna type), MANPADS team (Igla type), Machine gunner, Marksman, Fibre-optic FPV operator, FPV drone operator first; keeps 0 money back; refills before upgrades

  L7: slots Rifle squad, Grenadier (RPG), Mortar crew, Recon drone, MANPADS team (Igla type), Sniper, Machine gunner, EW station, ATGM team (Stugna type); buys i5 (Auto-call) > a6 (Robotic platforms) > i2 (Next wave composition) > d6 (Recon slot) > a1 (Rifleman II) > d3 (EW station) > d4 (Factory FPV) > a5 (Machine gunner) > d8 (Recon optics 2) > i3 (Radio intercepts III) > a7 (Engineering training) > d1 (Bomber); 3 hedgehog on the flank; 3 trench on the flank; 3 hedgehog on the flank; upgrades Machine gunner, Sniper, MANPADS team (Igla type), ATGM team (Stugna type), Marksman first; keeps 50 money back; refills before upgrades

  L8: slots Rifle squad, Mortar crew, Grenadier (RPG); buys i2 (Next wave composition) > a4 (Field medicine) > i3 (Radio intercepts III) > d6 (Recon slot) > d3 (EW station); 2 trench on the flank; 1 hedgehog on the front (centre); 2 trench on the flank; upgrades Machine gunner, Sniper, MANPADS team (Igla type), ATGM team (Stugna type), Marksman first; keeps 0 money back; upgrades before refills


(first generation — the baseline the search started from)


## Generation 2 — best mean last wave 19.94 (top 5: 19.94, 19.25, 18.75, 18.62, 18.56)


Best strategy (g21):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, Grenadier (RPG); buys a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); 1 barbed wire on the front (centre); upgrades MANPADS team (Igla type), Sniper, Fibre-optic FPV operator, FPV drone operator, Marksman, Machine gunner first; keeps 0 money back; upgrades before refills

  L2: slots Mortar crew, Grenadier (RPG), Rifle squad, Recon drone, ATGM team (Stugna type); buys d5 (Fibre-optic FPV) > d8 (Recon optics 2) > d2 (Improvised FPV) > a1 (Rifleman II) > i7 (Mortar ammo) > a6 (Robotic platforms) > a2 (Grenadier school) > d7 (Recon optics 1) > a8 (Prepared positions) > i6 (Sniper) > d1 (Bomber) > a3 (Fire discipline); 2 trench on the flank; 3 hedgehog on the front (centre); 1 barbed wire on the front (centre); upgrades Sniper, FPV drone operator, Marksman first; keeps 50 money back; upgrades before refills

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), EW station; buys a8 (Prepared positions) > i6 (Sniper) > d1 (Bomber) > a7 (Engineering training) > a1 (Rifleman II) > d7 (Recon optics 1) > a3 (Fire discipline); 3 barbed wire on the flank; 3 barbed wire on the flank; 2 trench on the front (centre); upgrades Marksman, Sniper first; keeps 200 money back; refills before upgrades

  L4: slots Grenadier (RPG), Rifle squad, Mortar crew, Recon drone, Machine-gun UGV, ATGM team (Stugna type), Machine gunner; buys i3 (Radio intercepts III) > i2 (Next wave composition) > d2 (Improvised FPV) > a1 (Rifleman II) > a3 (Fire discipline) > d7 (Recon optics 1) > a6 (Robotic platforms) > a8 (Prepared positions) > i4 (Howitzer call) > a2 (Grenadier school) > d5 (Fibre-optic FPV); 2 barbed wire on the front (centre); 3 hedgehog on the flank; 2 hedgehog on the flank; upgrades FPV drone operator, Sniper, Machine gunner, ATGM team (Stugna type), Fibre-optic FPV operator first; keeps 200 money back; refills before upgrades

  L5: slots Rifle squad, Grenadier (RPG), Recon drone, Mortar crew, Fibre-optic FPV operator, ATGM team (Stugna type), FPV drone operator; buys d5 (Fibre-optic FPV) > a2 (Grenadier school) > d2 (Improvised FPV) > d7 (Recon optics 1) > d8 (Recon optics 2) > i8 (Mortar crew); 3 trench on the front (centre); 2 trench on the front (centre); upgrades Sniper, Fibre-optic FPV operator, FPV drone operator, Machine gunner, Marksman, MANPADS team (Igla type), ATGM team (Stugna type) first; keeps 200 money back; refills before upgrades

  L6: slots Recon drone, Grenadier (RPG), Rifle squad, Mortar crew, ATGM team (Stugna type); buys d3 (EW station) > d8 (Recon optics 2) > a4 (Field medicine) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d1 (Bomber) > a6 (Robotic platforms) > i3 (Radio intercepts III); 3 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades FPV drone operator, ATGM team (Stugna type), Sniper first; keeps 0 money back; upgrades before refills

  L7: slots Grenadier (RPG), Recon drone, Mortar crew, ATGM team (Stugna type); buys d7 (Recon optics 1) > i5 (Auto-call) > d3 (EW station) > a7 (Engineering training) > d4 (Factory FPV) > d1 (Bomber) > a2 (Grenadier school) > i8 (Mortar crew) > i4 (Howitzer call) > a5 (Machine gunner) > d2 (Improvised FPV) > i6 (Sniper); 2 hedgehog on the front (centre); 3 barbed wire on the front (centre); 3 hedgehog on the flank; upgrades Marksman, Sniper, Fibre-optic FPV operator, Machine gunner, MANPADS team (Igla type) first; keeps 50 money back; refills before upgrades

  L8: slots Grenadier (RPG), Rifle squad, Recon drone, Marksman; buys i2 (Next wave composition) > d6 (Recon slot) > d7 (Recon optics 1) > a4 (Field medicine) > i6 (Sniper) > a6 (Robotic platforms) > d3 (EW station) > a2 (Grenadier school) > a7 (Engineering training) > d1 (Bomber) > d8 (Recon optics 2); 3 barbed wire on the front (centre); 3 hedgehog on the front (centre); 3 barbed wire on the flank; upgrades Fibre-optic FPV operator, ATGM team (Stugna type) first; keeps 50 money back; refills before upgrades


What changed vs the previous best:

  L1: dropped Mortar crew, Machine gunner; took MANPADS team (Igla type), EW station; plan: added a7 (Engineering training), d6 (Recon slot), a5 (Machine gunner), d5 (Fibre-optic FPV); removed i3, i6, a6, d2, i7; structures now 1 wire@F; upgrade order now MANPADS team (Igla type), Sniper, Fibre-optic FPV operator, FPV drone operator, Marksman, Machine gunner; now upgrades first

  L2: dropped MANPADS team (Igla type), Sniper, Grenade-launcher UGV; took Mortar crew, ATGM team (Stugna type); plan: added d5 (Fibre-optic FPV), d2 (Improvised FPV), a6 (Robotic platforms), a8 (Prepared positions), i6 (Sniper), d1 (Bomber); removed a4, i3, a5, i2, d4, i8; structures now 2 trench@K; 3 hedgehog@F; 1 wire@F; upgrade order now Sniper, FPV drone operator, Marksman; reserve 0 -> 50

  L3: dropped Mortar crew; plan: removed d5, d4, d3, d2, i8, i7, i4, d8, d6, a6, a5, a2, i2; structures now 3 wire@K; 3 wire@K; 2 trench@F; upgrade order now Marksman, Sniper; reserve 0 -> 200

  L4: dropped Sniper; took Machine-gun UGV; plan: added i3 (Radio intercepts III); removed d4, d3, d1, i8, i7, d8, i6, d6, a5, a7; structures now 2 wire@F; 3 hedgehog@K; 2 hedgehog@K; upgrade order now FPV drone operator, Sniper, Machine gunner, ATGM team (Stugna type), Fibre-optic FPV operator; reserve 0 -> 200

  L5: dropped MANPADS team (Igla type), Sniper, Machine gunner, EW station; took Fibre-optic FPV operator, ATGM team (Stugna type), FPV drone operator; plan: removed d4, d3, d1, i7, i4, a8, i6, d6, a6, a5, a3, a7, a1, i2; structures now 3 trench@F; 2 trench@F; upgrade order now Sniper, Fibre-optic FPV operator, FPV drone operator, Machine gunner, Marksman, MANPADS team (Igla type), ATGM team (Stugna type); reserve 50 -> 200

  L6: dropped MANPADS team (Igla type), Sniper, Machine gunner, EW station; took Recon drone; plan: added a4 (Field medicine), i3 (Radio intercepts III); removed i6, d7, i7, a8, i2, d2, i4, a2, a1, a7, a3, a5, d4, d6; structures now 3 hedgehog@K; 3 wire@F; 3 trench@F; upgrade order now FPV drone operator, ATGM team (Stugna type), Sniper; now upgrades first

  L7: dropped Rifle squad, MANPADS team (Igla type), Sniper, Machine gunner, EW station; plan: added d7 (Recon optics 1), a2 (Grenadier school), i8 (Mortar crew), i4 (Howitzer call), d2 (Improvised FPV), i6 (Sniper); removed a6, i2, d6, a1, d8, i3; structures now 2 hedgehog@F; 3 wire@F; 3 hedgehog@K; upgrade order now Marksman, Sniper, Fibre-optic FPV operator, Machine gunner, MANPADS team (Igla type)

  L8: dropped Mortar crew; took Recon drone, Marksman; plan: added d7 (Recon optics 1), i6 (Sniper), a6 (Robotic platforms), a2 (Grenadier school), a7 (Engineering training), d1 (Bomber), d8 (Recon optics 2); removed i3; structures now 3 wire@F; 3 hedgehog@F; 3 wire@K; upgrade order now Fibre-optic FPV operator, ATGM team (Stugna type); now refills first; reserve 0 -> 50


## Generation 3 — best mean last wave 20.25 (top 5: 20.25, 19.62, 19.19, 18.94, 18.88)


Best strategy (g44):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, Grenadier (RPG); buys a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); 1 barbed wire on the front (centre); upgrades MANPADS team (Igla type), Sniper, Fibre-optic FPV operator, FPV drone operator, Marksman, Machine gunner first; keeps 0 money back; upgrades before refills

  L2: slots Sniper, Grenadier (RPG), Mortar crew, Rifle squad, Recon drone, Fibre-optic FPV operator, FPV drone operator, Air defence gun; buys i5 (Auto-call) > a6 (Robotic platforms) > d1 (Bomber) > d8 (Recon optics 2) > a3 (Fire discipline) > d2 (Improvised FPV) > a1 (Rifleman II) > i6 (Sniper) > d6 (Recon slot) > i3 (Radio intercepts III); 1 trench on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); 1 trench on the front (centre); upgrades Sniper, FPV drone operator, Marksman first; keeps 50 money back; refills before upgrades

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), Marksman; buys a8 (Prepared positions) > i6 (Sniper) > d1 (Bomber) > a7 (Engineering training) > a1 (Rifleman II) > d7 (Recon optics 1) > a3 (Fire discipline); 2 barbed wire on the flank; 3 barbed wire on the flank; 2 trench on the front (centre); upgrades Marksman, Sniper, Machine gunner first; keeps 200 money back; refills before upgrades

  L4: slots Recon drone, Grenadier (RPG), Bomber drone operator (Mavic type); buys i3 (Radio intercepts III) > i2 (Next wave composition) > d2 (Improvised FPV) > a1 (Rifleman II) > a3 (Fire discipline) > d7 (Recon optics 1) > a6 (Robotic platforms) > a8 (Prepared positions) > i4 (Howitzer call) > a2 (Grenadier school) > d5 (Fibre-optic FPV); 2 barbed wire on the front (centre); 3 hedgehog on the flank; 2 hedgehog on the flank; upgrades FPV drone operator, Sniper, Machine gunner, ATGM team (Stugna type), Fibre-optic FPV operator first; keeps 200 money back; refills before upgrades

  L5: slots Bomber drone operator (Mavic type), Rifle squad, Mortar crew, Grenadier (RPG), Recon drone, Machine-gun UGV, Air defence gun, Machine gunner; buys d5 (Fibre-optic FPV) > a2 (Grenadier school) > d2 (Improvised FPV) > d7 (Recon optics 1) > d8 (Recon optics 2) > i8 (Mortar crew); 3 trench on the front (centre); 2 trench on the front (centre); 3 barbed wire on the front (centre); upgrades Sniper, Fibre-optic FPV operator, FPV drone operator, Machine gunner, Marksman, MANPADS team (Igla type), ATGM team (Stugna type) first; keeps 200 money back; refills before upgrades

  L6: slots MANPADS team (Igla type), Grenadier (RPG), Rifle squad, Mortar crew, ATGM team (Stugna type); buys d3 (EW station) > d8 (Recon optics 2) > a4 (Field medicine) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d1 (Bomber) > a6 (Robotic platforms) > i3 (Radio intercepts III); 3 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades FPV drone operator, ATGM team (Stugna type), Sniper, MANPADS team (Igla type) first; keeps 0 money back; upgrades before refills

  L7: slots Grenadier (RPG), Recon drone, Mortar crew, ATGM team (Stugna type); buys d7 (Recon optics 1) > i5 (Auto-call) > d3 (EW station) > a7 (Engineering training) > d4 (Factory FPV) > d1 (Bomber) > a2 (Grenadier school) > i8 (Mortar crew) > i4 (Howitzer call) > a5 (Machine gunner) > d2 (Improvised FPV) > i6 (Sniper); 2 hedgehog on the front (centre); 3 barbed wire on the front (centre); 2 hedgehog on the flank; upgrades Marksman, Sniper, Fibre-optic FPV operator, Machine gunner, MANPADS team (Igla type) first; keeps 50 money back; refills before upgrades

  L8: slots Grenadier (RPG), Recon drone, Marksman; buys i2 (Next wave composition) > d7 (Recon optics 1) > a4 (Field medicine) > i6 (Sniper) > a6 (Robotic platforms) > d3 (EW station) > a2 (Grenadier school) > a7 (Engineering training) > d1 (Bomber) > d8 (Recon optics 2); 3 barbed wire on the front (centre); 3 hedgehog on the front (centre); 3 barbed wire on the flank; upgrades Fibre-optic FPV operator, ATGM team (Stugna type) first; keeps 50 money back; refills before upgrades


What changed vs the previous best:

  L2: dropped ATGM team (Stugna type); took Sniper, Fibre-optic FPV operator, FPV drone operator, Air defence gun; plan: added i5 (Auto-call), d6 (Recon slot), i3 (Radio intercepts III); removed d5, i7, a2, d7, a8; structures now 1 trench@K; 3 wire@F; 3 trench@F; 1 trench@F; now refills first

  L3: dropped EW station; took Marksman; structures now 2 wire@K; 3 wire@K; 2 trench@F; upgrade order now Marksman, Sniper, Machine gunner

  L4: dropped Rifle squad, Mortar crew, Machine-gun UGV, ATGM team (Stugna type), Machine gunner; took Bomber drone operator (Mavic type)

  L5: dropped Fibre-optic FPV operator, ATGM team (Stugna type), FPV drone operator; took Bomber drone operator (Mavic type), Machine-gun UGV, Air defence gun, Machine gunner; structures now 3 trench@F; 2 trench@F; 3 wire@F

  L6: dropped Recon drone; took MANPADS team (Igla type); upgrade order now FPV drone operator, ATGM team (Stugna type), Sniper, MANPADS team (Igla type)

  L7: structures now 2 hedgehog@F; 3 wire@F; 2 hedgehog@K

  L8: dropped Rifle squad; plan: removed d6


## Generation 4 — best mean last wave 20.44 (top 5: 20.44, 19.75, 19.69, 19.56, 19.50)


Best strategy (g00):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, Grenadier (RPG); buys a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); 1 barbed wire on the front (centre); upgrades MANPADS team (Igla type), Sniper, Fibre-optic FPV operator, FPV drone operator, Marksman, Machine gunner first; keeps 0 money back; upgrades before refills

  L2: slots Sniper, Grenadier (RPG), Mortar crew, Rifle squad, Recon drone, Fibre-optic FPV operator, FPV drone operator, Air defence gun; buys i5 (Auto-call) > a6 (Robotic platforms) > d1 (Bomber) > d8 (Recon optics 2) > a3 (Fire discipline) > d2 (Improvised FPV) > a1 (Rifleman II) > i6 (Sniper) > d6 (Recon slot) > i3 (Radio intercepts III); 1 trench on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); 1 trench on the front (centre); upgrades Sniper, FPV drone operator, Marksman first; keeps 50 money back; refills before upgrades

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), Marksman; buys a8 (Prepared positions) > i6 (Sniper) > d1 (Bomber) > a7 (Engineering training) > a1 (Rifleman II) > d7 (Recon optics 1) > a3 (Fire discipline); 2 barbed wire on the flank; 3 barbed wire on the flank; 2 trench on the front (centre); upgrades Marksman, Sniper, Machine gunner first; keeps 200 money back; refills before upgrades

  L4: slots Recon drone, Grenadier (RPG), Bomber drone operator (Mavic type); buys i3 (Radio intercepts III) > i2 (Next wave composition) > d2 (Improvised FPV) > a1 (Rifleman II) > a3 (Fire discipline) > d7 (Recon optics 1) > a6 (Robotic platforms) > a8 (Prepared positions) > i4 (Howitzer call) > a2 (Grenadier school) > d5 (Fibre-optic FPV); 2 barbed wire on the front (centre); 3 hedgehog on the flank; 2 hedgehog on the flank; upgrades FPV drone operator, Sniper, Machine gunner, ATGM team (Stugna type), Fibre-optic FPV operator first; keeps 200 money back; refills before upgrades

  L5: slots Bomber drone operator (Mavic type), Rifle squad, Mortar crew, Grenadier (RPG), Recon drone, Machine-gun UGV, Air defence gun, Machine gunner; buys d5 (Fibre-optic FPV) > a2 (Grenadier school) > d2 (Improvised FPV) > d7 (Recon optics 1) > d8 (Recon optics 2) > i8 (Mortar crew); 3 trench on the front (centre); 2 trench on the front (centre); 3 barbed wire on the front (centre); upgrades Sniper, Fibre-optic FPV operator, FPV drone operator, Machine gunner, Marksman, MANPADS team (Igla type), ATGM team (Stugna type) first; keeps 200 money back; refills before upgrades

  L6: slots MANPADS team (Igla type), Grenadier (RPG), Rifle squad, Mortar crew, ATGM team (Stugna type); buys d3 (EW station) > d8 (Recon optics 2) > a4 (Field medicine) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d1 (Bomber) > a6 (Robotic platforms) > i3 (Radio intercepts III); 3 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades FPV drone operator, ATGM team (Stugna type), Sniper, MANPADS team (Igla type) first; keeps 0 money back; upgrades before refills

  L7: slots Grenadier (RPG), Recon drone, Mortar crew, ATGM team (Stugna type); buys d7 (Recon optics 1) > i5 (Auto-call) > d3 (EW station) > a7 (Engineering training) > d4 (Factory FPV) > d1 (Bomber) > a2 (Grenadier school) > i8 (Mortar crew) > i4 (Howitzer call) > a5 (Machine gunner) > d2 (Improvised FPV) > i6 (Sniper); 2 hedgehog on the front (centre); 3 barbed wire on the front (centre); 2 hedgehog on the flank; upgrades Marksman, Sniper, Fibre-optic FPV operator, Machine gunner, MANPADS team (Igla type) first; keeps 50 money back; refills before upgrades

  L8: slots Grenadier (RPG), Recon drone, Marksman; buys i2 (Next wave composition) > d7 (Recon optics 1) > a4 (Field medicine) > i6 (Sniper) > a6 (Robotic platforms) > d3 (EW station) > a2 (Grenadier school) > a7 (Engineering training) > d1 (Bomber) > d8 (Recon optics 2); 3 barbed wire on the front (centre); 3 hedgehog on the front (centre); 3 barbed wire on the flank; upgrades Fibre-optic FPV operator, ATGM team (Stugna type) first; keeps 50 money back; refills before upgrades


(best unchanged vs the previous generation)


## Generation 5 — best mean last wave 20.94 (top 5: 20.94, 20.81, 20.31, 20.19, 20.19)


Best strategy (g11):

  L1: slots Fibre-optic FPV operator, Rifle squad, Grenadier (RPG), Fibre-optic FPV operator; buys i3 (Radio intercepts III) > a1 (Rifleman II) > d7 (Recon optics 1) > d3 (EW station) > i7 (Mortar ammo) > i6 (Sniper) > a6 (Robotic platforms) > d2 (Improvised FPV); no structures; upgrades Fibre-optic FPV operator, FPV drone operator, Marksman, MANPADS team (Igla type), Sniper first; keeps 0 money back; refills before upgrades

  L2: slots Rifle squad, Grenadier (RPG), Recon drone, Machine gunner; buys d3 (EW station) > a8 (Prepared positions) > a6 (Robotic platforms) > i8 (Mortar crew) > d4 (Factory FPV) > i6 (Sniper) > d1 (Bomber) > a1 (Rifleman II) > a2 (Grenadier school) > d6 (Recon slot) > a7 (Engineering training) > d7 (Recon optics 1); 1 trench on the front (centre); 4 barbed wire on the front (centre); 3 hedgehog on the front (centre); upgrades ATGM team (Stugna type), Machine gunner, FPV drone operator, Sniper, Marksman, MANPADS team (Igla type), Fibre-optic FPV operator first; keeps 0 money back; refills before upgrades

  L3: slots Machine gunner, Rifle squad, Mortar crew, Machine-gun UGV, Recon drone, Grenadier (RPG); buys a2 (Grenadier school) > a7 (Engineering training) > d6 (Recon slot) > a8 (Prepared positions) > d3 (EW station) > d2 (Improvised FPV) > d7 (Recon optics 1) > a1 (Rifleman II) > i6 (Sniper) > i4 (Howitzer call); 3 trench on the front (centre); 2 barbed wire on the front (centre); 3 hedgehog on the front (centre); upgrades Marksman, Sniper, FPV drone operator first; keeps 300 money back; upgrades before refills

  L4: slots Recon drone, Grenadier (RPG), Mortar crew, Grenadier (RPG), Bomber drone operator (Mavic type), MANPADS team (Igla type); buys i4 (Howitzer call) > i6 (Sniper) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > a3 (Fire discipline) > a4 (Field medicine); 3 trench on the front (centre); 2 hedgehog on the flank; upgrades Sniper, Marksman, ATGM team (Stugna type), Fibre-optic FPV operator, Machine gunner, MANPADS team (Igla type) first; keeps 0 money back; refills before upgrades

  L5: slots Rifle squad, Grenadier (RPG), Mortar crew, Recon drone, MANPADS team (Igla type), Sniper, Machine gunner, EW station; buys d3 (EW station) > i4 (Howitzer call) > d6 (Recon slot) > a2 (Grenadier school) > i7 (Mortar ammo) > i5 (Auto-call) > i2 (Next wave composition) > d1 (Bomber) > a7 (Engineering training); 3 trench on the front (centre); 2 hedgehog on the flank; upgrades Marksman, ATGM team (Stugna type), MANPADS team (Igla type), FPV drone operator, Machine gunner, Sniper first; keeps 0 money back; upgrades before refills

  L6: slots Mortar crew, Grenadier (RPG), Machine gunner; buys a5 (Machine gunner) > i2 (Next wave composition) > d1 (Bomber) > d2 (Improvised FPV) > i6 (Sniper) > a1 (Rifleman II) > i7 (Mortar ammo) > d8 (Recon optics 2) > a4 (Field medicine) > a3 (Fire discipline) > d4 (Factory FPV) > d3 (EW station); 3 hedgehog on the front (centre); 3 trench on the flank; 3 trench on the flank; upgrades Machine gunner, ATGM team (Stugna type), Marksman, Sniper, Fibre-optic FPV operator, FPV drone operator, MANPADS team (Igla type) first; keeps 50 money back; refills before upgrades

  L7: slots Recon drone, Rifle squad, Mortar crew, Machine gunner, MANPADS team (Igla type); buys i5 (Auto-call) > i8 (Mortar crew) > i3 (Radio intercepts III) > a7 (Engineering training) > a6 (Robotic platforms) > d2 (Improvised FPV) > d7 (Recon optics 1) > a4 (Field medicine) > a8 (Prepared positions); 3 trench on the front (centre); 2 hedgehog on the front (centre); 1 barbed wire on the front (centre); upgrades Sniper first; keeps 0 money back; upgrades before refills

  L8: slots Recon drone, Mortar crew, Rifle squad, Grenadier (RPG), Grenade-launcher UGV; buys i3 (Radio intercepts III) > i2 (Next wave composition) > a8 (Prepared positions); 2 trench on the flank; 1 hedgehog on the front (centre); 2 trench on the flank; 1 barbed wire on the flank; upgrades Marksman, FPV drone operator, MANPADS team (Igla type), Sniper first; keeps 50 money back; upgrades before refills


What changed vs the previous best:

  L1: dropped Recon drone, MANPADS team (Igla type), EW station; took Fibre-optic FPV operator, Fibre-optic FPV operator; plan: added i3 (Radio intercepts III), i7 (Mortar ammo), i6 (Sniper), a6 (Robotic platforms), d2 (Improvised FPV); removed a7, d6, a5, d5; structures now none; upgrade order now Fibre-optic FPV operator, FPV drone operator, Marksman, MANPADS team (Igla type), Sniper; now refills first

  L2: dropped Sniper, Mortar crew, Fibre-optic FPV operator, FPV drone operator, Air defence gun; took Machine gunner; plan: added d3 (EW station), a8 (Prepared positions), i8 (Mortar crew), d4 (Factory FPV), a2 (Grenadier school), a7 (Engineering training), d7 (Recon optics 1); removed i5, d8, a3, d2, i3; structures now 1 trench@F; 4 wire@F; 3 hedgehog@F; upgrade order now ATGM team (Stugna type), Machine gunner, FPV drone operator, Sniper, Marksman, MANPADS team (Igla type), Fibre-optic FPV operator; reserve 50 -> 0

  L3: dropped Marksman; took Machine gunner, Mortar crew, Machine-gun UGV; plan: added a2 (Grenadier school), d6 (Recon slot), d3 (EW station), d2 (Improvised FPV), i4 (Howitzer call); removed d1, a3; structures now 3 trench@F; 2 wire@F; 3 hedgehog@F; upgrade order now Marksman, Sniper, FPV drone operator; now upgrades first; reserve 200 -> 300

  L4: took Mortar crew, MANPADS team (Igla type); plan: added i6 (Sniper), a4 (Field medicine); removed i3, i2, d2, a1, a6, a8, a2; structures now 3 trench@F; 2 hedgehog@K; upgrade order now Sniper, Marksman, ATGM team (Stugna type), Fibre-optic FPV operator, Machine gunner, MANPADS team (Igla type); reserve 200 -> 0

  L5: dropped Bomber drone operator (Mavic type), Machine-gun UGV, Air defence gun; took MANPADS team (Igla type), Sniper, EW station; plan: added d3 (EW station), i4 (Howitzer call), d6 (Recon slot), i7 (Mortar ammo), i5 (Auto-call), i2 (Next wave composition), d1 (Bomber), a7 (Engineering training); removed d5, d2, d7, d8, i8; structures now 3 trench@F; 2 hedgehog@K; upgrade order now Marksman, ATGM team (Stugna type), MANPADS team (Igla type), FPV drone operator, Machine gunner, Sniper; now upgrades first; reserve 200 -> 0

  L6: dropped MANPADS team (Igla type), Rifle squad, ATGM team (Stugna type); took Machine gunner; plan: added a5 (Machine gunner), i2 (Next wave composition), d2 (Improvised FPV), i6 (Sniper), a1 (Rifleman II), i7 (Mortar ammo), a3 (Fire discipline), d4 (Factory FPV); removed d5, i8, a6, i3; structures now 3 hedgehog@F; 3 trench@K; 3 trench@K; upgrade order now Machine gunner, ATGM team (Stugna type), Marksman, Sniper, Fibre-optic FPV operator, FPV drone operator, MANPADS team (Igla type); now refills first; reserve 0 -> 50

  L7: dropped Grenadier (RPG), ATGM team (Stugna type); took Rifle squad, Machine gunner, MANPADS team (Igla type); plan: added i3 (Radio intercepts III), a6 (Robotic platforms), a4 (Field medicine), a8 (Prepared positions); removed d3, d4, d1, a2, i4, a5, i6; structures now 3 trench@F; 2 hedgehog@F; 1 wire@F; upgrade order now Sniper; now upgrades first; reserve 50 -> 0

  L8: dropped Marksman; took Mortar crew, Rifle squad, Grenade-launcher UGV; plan: added i3 (Radio intercepts III), a8 (Prepared positions); removed d7, a4, i6, a6, d3, a2, a7, d1, d8; structures now 2 trench@K; 1 hedgehog@F; 2 trench@K; 1 wire@K; upgrade order now Marksman, FPV drone operator, MANPADS team (Igla type), Sniper; now upgrades first


## Generation 6 — best mean last wave 22.06 (top 5: 22.06, 21.50, 21.00, 20.94, 20.87)


Best strategy (g38):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, ATGM team (Stugna type), Grenadier (RPG); buys a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > i2 (Next wave composition) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); 1 barbed wire on the flank; upgrades MANPADS team (Igla type), FPV drone operator, Machine gunner, Sniper, Fibre-optic FPV operator, Marksman first; keeps 0 money back; refills before upgrades

  L2: slots Sniper, Grenadier (RPG), Rifle squad, Recon drone, Marksman, Fibre-optic FPV operator, FPV drone operator, Air defence gun; buys i5 (Auto-call) > a6 (Robotic platforms) > d1 (Bomber) > d8 (Recon optics 2) > a3 (Fire discipline) > a1 (Rifleman II) > i6 (Sniper) > d6 (Recon slot) > i3 (Radio intercepts III); 1 trench on the flank; 4 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Sniper, FPV drone operator, Marksman first; keeps 50 money back; refills before upgrades

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), Anti-tank missile team, Sniper; buys a8 (Prepared positions) > d6 (Recon slot) > i6 (Sniper) > d1 (Bomber) > a1 (Rifleman II) > d7 (Recon optics 1) > a3 (Fire discipline); 3 barbed wire on the flank; 2 barbed wire on the flank; 2 trench on the flank; upgrades Marksman, Sniper, Machine gunner first; keeps 50 money back; refills before upgrades

  L4: slots Recon drone, Rifle squad, Grenadier (RPG), Bomber drone operator (Mavic type); buys i3 (Radio intercepts III) > i2 (Next wave composition) > d2 (Improvised FPV) > a1 (Rifleman II) > a3 (Fire discipline) > d7 (Recon optics 1) > a6 (Robotic platforms) > a8 (Prepared positions) > i4 (Howitzer call) > a2 (Grenadier school) > d5 (Fibre-optic FPV); 2 barbed wire on the front (centre); 3 hedgehog on the flank; 2 hedgehog on the flank; 1 hedgehog on the flank; upgrades Fibre-optic FPV operator, FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner first; keeps 0 money back; refills before upgrades

  L5: slots Rifle squad, Grenadier (RPG), Recon drone, Mortar crew, Air defence gun, Fibre-optic FPV operator, ATGM team (Stugna type), Bomber drone operator (Mavic type); buys d5 (Fibre-optic FPV) > a2 (Grenadier school) > d2 (Improvised FPV) > d7 (Recon optics 1) > d8 (Recon optics 2) > i8 (Mortar crew); 2 barbed wire on the front (centre); 1 trench on the flank; 3 hedgehog on the front (centre); upgrades MANPADS team (Igla type), Sniper, Marksman, ATGM team (Stugna type), Machine gunner, FPV drone operator, Fibre-optic FPV operator first; keeps 0 money back; upgrades before refills

  L6: slots Recon drone, Marksman, Grenadier (RPG), Rifle squad, Mortar crew, ATGM team (Stugna type); buys d3 (EW station) > d8 (Recon optics 2) > a4 (Field medicine) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d1 (Bomber) > a6 (Robotic platforms) > i3 (Radio intercepts III); 3 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades FPV drone operator, ATGM team (Stugna type), Sniper, MANPADS team (Igla type) first; keeps 0 money back; upgrades before refills

  L7: slots Rifle squad, Grenadier (RPG), Mortar crew, ATGM team (Stugna type); buys d7 (Recon optics 1) > i5 (Auto-call) > d3 (EW station) > a7 (Engineering training) > d4 (Factory FPV) > d1 (Bomber) > a2 (Grenadier school) > i8 (Mortar crew) > d5 (Fibre-optic FPV) > i4 (Howitzer call) > a5 (Machine gunner) > d2 (Improvised FPV) > i6 (Sniper); 1 hedgehog on the front (centre); 3 barbed wire on the front (centre); 2 hedgehog on the flank; upgrades MANPADS team (Igla type), Marksman, ATGM team (Stugna type), Sniper first; keeps 50 money back; upgrades before refills

  L8: slots Mortar crew, Recon drone, ATGM team (Stugna type), Grenadier (RPG), Rifle squad, MANPADS team (Igla type), Marksman, Fibre-optic FPV operator; buys d7 (Recon optics 1) > a5 (Machine gunner) > d1 (Bomber) > i6 (Sniper) > d6 (Recon slot) > a2 (Grenadier school) > i7 (Mortar ammo) > d5 (Fibre-optic FPV) > a3 (Fire discipline) > i4 (Howitzer call) > a1 (Rifleman II); no structures; upgrades MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner first; keeps 50 money back; refills before upgrades


What changed vs the previous best:

  L1: dropped Fibre-optic FPV operator, Fibre-optic FPV operator; took Recon drone, MANPADS team (Igla type), EW station, ATGM team (Stugna type); plan: added a7 (Engineering training), d6 (Recon slot), a5 (Machine gunner), i2 (Next wave composition), d5 (Fibre-optic FPV); removed i3, i7, i6, a6, d2; structures now 1 wire@K; upgrade order now MANPADS team (Igla type), FPV drone operator, Machine gunner, Sniper, Fibre-optic FPV operator, Marksman

  L2: dropped Machine gunner; took Sniper, Marksman, Fibre-optic FPV operator, FPV drone operator, Air defence gun; plan: added i5 (Auto-call), d8 (Recon optics 2), a3 (Fire discipline), i3 (Radio intercepts III); removed d3, a8, i8, d4, a2, a7, d7; structures now 1 trench@K; 4 wire@F; 3 trench@F; upgrade order now Sniper, FPV drone operator, Marksman; reserve 0 -> 50

  L3: dropped Machine gunner, Mortar crew, Machine-gun UGV; took Anti-tank missile team, Sniper; plan: added d1 (Bomber), a3 (Fire discipline); removed a2, a7, d3, d2, i4; structures now 3 wire@K; 2 wire@K; 2 trench@K; upgrade order now Marksman, Sniper, Machine gunner; now refills first; reserve 300 -> 50

  L4: dropped Mortar crew, MANPADS team (Igla type); took Rifle squad; plan: added i3 (Radio intercepts III), i2 (Next wave composition), d2 (Improvised FPV), a1 (Rifleman II), a6 (Robotic platforms), a8 (Prepared positions), a2 (Grenadier school); removed i6, a4; structures now 2 wire@F; 3 hedgehog@K; 2 hedgehog@K; 1 hedgehog@K; upgrade order now Fibre-optic FPV operator, FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner

  L5: dropped MANPADS team (Igla type), Sniper, Machine gunner, EW station; took Air defence gun, Fibre-optic FPV operator, ATGM team (Stugna type), Bomber drone operator (Mavic type); plan: added d5 (Fibre-optic FPV), d2 (Improvised FPV), d7 (Recon optics 1), d8 (Recon optics 2), i8 (Mortar crew); removed d3, i4, d6, i7, i5, i2, d1, a7; structures now 2 wire@F; 1 trench@K; 3 hedgehog@F; upgrade order now MANPADS team (Igla type), Sniper, Marksman, ATGM team (Stugna type), Machine gunner, FPV drone operator, Fibre-optic FPV operator

  L6: dropped Machine gunner; took Recon drone, Marksman, Rifle squad, ATGM team (Stugna type); plan: added d5 (Fibre-optic FPV), i8 (Mortar crew), a6 (Robotic platforms), i3 (Radio intercepts III); removed a5, i2, d2, i6, a1, i7, a3, d4; structures now 3 hedgehog@K; 3 wire@F; 3 trench@F; upgrade order now FPV drone operator, ATGM team (Stugna type), Sniper, MANPADS team (Igla type); now upgrades first; reserve 50 -> 0

  L7: dropped Recon drone, Machine gunner, MANPADS team (Igla type); took Grenadier (RPG), ATGM team (Stugna type); plan: added d3 (EW station), d4 (Factory FPV), d1 (Bomber), a2 (Grenadier school), d5 (Fibre-optic FPV), i4 (Howitzer call), a5 (Machine gunner), i6 (Sniper); removed i3, a6, a4, a8; structures now 1 hedgehog@F; 3 wire@F; 2 hedgehog@K; upgrade order now MANPADS team (Igla type), Marksman, ATGM team (Stugna type), Sniper; reserve 0 -> 50

  L8: dropped Grenade-launcher UGV; took ATGM team (Stugna type), MANPADS team (Igla type), Marksman, Fibre-optic FPV operator; plan: added d7 (Recon optics 1), a5 (Machine gunner), d1 (Bomber), i6 (Sniper), d6 (Recon slot), a2 (Grenadier school), i7 (Mortar ammo), d5 (Fibre-optic FPV), a3 (Fire discipline), i4 (Howitzer call), a1 (Rifleman II); removed i3, i2, a8; structures now none; upgrade order now MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner; now refills first


## Generation 7 — best mean last wave 21.43 (top 5: 21.43, 21.12, 21.12, 21.06, 20.94)


Best strategy (g12):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), Grenadier (RPG); buys a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); 1 barbed wire on the front (centre); upgrades MANPADS team (Igla type), FPV drone operator, Machine gunner, Sniper, Fibre-optic FPV operator, Marksman first; keeps 0 money back; upgrades before refills

  L2: slots ATGM team (Stugna type), Mortar crew, Grenadier (RPG), Rifle squad, Recon drone; buys i5 (Auto-call) > i3 (Radio intercepts III) > a6 (Robotic platforms) > d6 (Recon slot) > a3 (Fire discipline) > a1 (Rifleman II) > d8 (Recon optics 2) > i6 (Sniper) > i7 (Mortar ammo) > d1 (Bomber); 1 trench on the front (centre); 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades FPV drone operator first; keeps 50 money back; refills before upgrades

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), Anti-tank missile team, Sniper; buys a8 (Prepared positions) > d6 (Recon slot) > i6 (Sniper) > d1 (Bomber) > a1 (Rifleman II) > d7 (Recon optics 1) > a3 (Fire discipline); 3 barbed wire on the flank; 2 barbed wire on the flank; 2 trench on the flank; upgrades Marksman, Sniper, Machine gunner first; keeps 50 money back; refills before upgrades

  L4: slots Recon drone, Rifle squad, Grenadier (RPG), Bomber drone operator (Mavic type); buys i3 (Radio intercepts III) > i2 (Next wave composition) > d2 (Improvised FPV) > a1 (Rifleman II) > a3 (Fire discipline) > d7 (Recon optics 1) > a6 (Robotic platforms) > a8 (Prepared positions) > i4 (Howitzer call) > a2 (Grenadier school) > d5 (Fibre-optic FPV); 2 barbed wire on the front (centre); 3 hedgehog on the front (centre); 2 hedgehog on the flank; 1 hedgehog on the flank; upgrades FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner first; keeps 50 money back; refills before upgrades

  L5: slots Rifle squad, Grenadier (RPG), Recon drone, Mortar crew, Air defence gun, Fibre-optic FPV operator, MANPADS team (Igla type), ATGM team (Stugna type), Bomber drone operator (Mavic type); buys i6 (Sniper) > d5 (Fibre-optic FPV) > a2 (Grenadier school) > d2 (Improvised FPV) > d7 (Recon optics 1) > d8 (Recon optics 2) > i8 (Mortar crew); 2 barbed wire on the front (centre); 1 trench on the flank; 3 hedgehog on the front (centre); upgrades Sniper, Fibre-optic FPV operator, FPV drone operator, Machine gunner, Marksman, MANPADS team (Igla type), ATGM team (Stugna type) first; keeps 200 money back; upgrades before refills

  L6: slots Recon drone, Marksman, Grenadier (RPG), Rifle squad, Mortar crew, ATGM team (Stugna type); buys d3 (EW station) > d8 (Recon optics 2) > a4 (Field medicine) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d1 (Bomber) > a6 (Robotic platforms) > i3 (Radio intercepts III); 3 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades FPV drone operator, ATGM team (Stugna type), Sniper, MANPADS team (Igla type) first; keeps 0 money back; upgrades before refills

  L7: slots Rifle squad, Grenadier (RPG), Mortar crew, ATGM team (Stugna type); buys d7 (Recon optics 1) > i5 (Auto-call) > d3 (EW station) > a7 (Engineering training) > d4 (Factory FPV) > d1 (Bomber) > a2 (Grenadier school) > i8 (Mortar crew) > d5 (Fibre-optic FPV) > i4 (Howitzer call) > a5 (Machine gunner) > d2 (Improvised FPV) > i6 (Sniper); 1 hedgehog on the front (centre); 3 barbed wire on the front (centre); 2 hedgehog on the flank; upgrades MANPADS team (Igla type), Marksman, ATGM team (Stugna type), Sniper first; keeps 50 money back; upgrades before refills

  L8: slots Recon drone, ATGM team (Stugna type), Grenadier (RPG), Rifle squad, MANPADS team (Igla type), Marksman, Fibre-optic FPV operator; buys d7 (Recon optics 1) > a5 (Machine gunner) > d1 (Bomber) > i6 (Sniper) > d6 (Recon slot) > a2 (Grenadier school) > i7 (Mortar ammo) > d5 (Fibre-optic FPV) > d8 (Recon optics 2) > a3 (Fire discipline) > i4 (Howitzer call) > a1 (Rifleman II); no structures; upgrades MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner first; keeps 50 money back; refills before upgrades


What changed vs the previous best:

  L1: dropped EW station, ATGM team (Stugna type); plan: removed i2; structures now 1 wire@F; now upgrades first

  L2: dropped Sniper, Marksman, Fibre-optic FPV operator, FPV drone operator, Air defence gun; took ATGM team (Stugna type), Mortar crew; plan: added i7 (Mortar ammo); structures now 1 trench@F; 3 wire@F; 3 trench@F; upgrade order now FPV drone operator

  L4: structures now 2 wire@F; 3 hedgehog@F; 2 hedgehog@K; 1 hedgehog@K; upgrade order now FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner; reserve 0 -> 50

  L5: took MANPADS team (Igla type); plan: added i6 (Sniper); upgrade order now Sniper, Fibre-optic FPV operator, FPV drone operator, Machine gunner, Marksman, MANPADS team (Igla type), ATGM team (Stugna type); reserve 0 -> 200

  L8: dropped Mortar crew; plan: added d8 (Recon optics 2)


## Generation 8 — best mean last wave 21.50 (top 5: 21.50, 20.94, 20.87, 20.50, 20.44)


Best strategy (g36):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, ATGM team (Stugna type), Grenadier (RPG); buys a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > i2 (Next wave composition) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); no structures; upgrades MANPADS team (Igla type), FPV drone operator, Machine gunner, Sniper, Fibre-optic FPV operator, Marksman first; keeps 0 money back; refills before upgrades

  L2: slots Sniper, Grenadier (RPG), Rifle squad, Recon drone, Marksman, Fibre-optic FPV operator, FPV drone operator, Air defence gun; buys i5 (Auto-call) > a6 (Robotic platforms) > d1 (Bomber) > d8 (Recon optics 2) > a3 (Fire discipline) > a1 (Rifleman II) > i6 (Sniper) > d6 (Recon slot) > i3 (Radio intercepts III); 1 trench on the flank; 4 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Sniper, Marksman first; keeps 50 money back; refills before upgrades

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), Anti-tank missile team, Sniper; buys a8 (Prepared positions) > d6 (Recon slot) > i6 (Sniper) > d1 (Bomber) > a1 (Rifleman II) > d7 (Recon optics 1) > a3 (Fire discipline); 3 barbed wire on the flank; 2 barbed wire on the flank; 2 trench on the flank; upgrades Marksman, Sniper, Machine gunner first; keeps 50 money back; refills before upgrades

  L4: slots Recon drone, Rifle squad, Grenadier (RPG), Bomber drone operator (Mavic type); buys i3 (Radio intercepts III) > i2 (Next wave composition) > d2 (Improvised FPV) > a1 (Rifleman II) > a3 (Fire discipline) > d7 (Recon optics 1) > a6 (Robotic platforms) > a8 (Prepared positions) > i4 (Howitzer call) > a2 (Grenadier school) > d5 (Fibre-optic FPV); 2 barbed wire on the front (centre); 3 hedgehog on the flank; 2 hedgehog on the flank; 1 hedgehog on the flank; upgrades Fibre-optic FPV operator, FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner first; keeps 0 money back; refills before upgrades

  L5: slots Bomber drone operator (Mavic type), Rifle squad, Mortar crew, Grenadier (RPG), Recon drone, Machine-gun UGV, Air defence gun, Machine gunner; buys d3 (EW station) > i7 (Mortar ammo) > d7 (Recon optics 1) > a7 (Engineering training) > a2 (Grenadier school) > i4 (Howitzer call) > i2 (Next wave composition) > i5 (Auto-call) > d6 (Recon slot) > d1 (Bomber); 2 barbed wire on the front (centre); 1 trench on the flank; 3 hedgehog on the front (centre); upgrades Sniper, Fibre-optic FPV operator, FPV drone operator, Machine gunner, Marksman, MANPADS team (Igla type), ATGM team (Stugna type) first; keeps 50 money back; upgrades before refills

  L6: slots Recon drone, Marksman, Grenadier (RPG), Rifle squad, ATGM team (Stugna type); buys d3 (EW station) > d8 (Recon optics 2) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d1 (Bomber) > a6 (Robotic platforms) > i3 (Radio intercepts III); 3 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Machine gunner, Marksman, Sniper first; keeps 50 money back; refills before upgrades

  L7: slots Rifle squad, Grenadier (RPG), Mortar crew, ATGM team (Stugna type); buys d7 (Recon optics 1) > i5 (Auto-call) > d3 (EW station) > a7 (Engineering training) > d4 (Factory FPV) > d1 (Bomber) > a2 (Grenadier school) > i8 (Mortar crew) > d5 (Fibre-optic FPV) > i4 (Howitzer call) > a5 (Machine gunner) > d2 (Improvised FPV) > i6 (Sniper); 1 hedgehog on the front (centre); 3 barbed wire on the front (centre); 3 hedgehog on the flank; upgrades Fibre-optic FPV operator first; keeps 50 money back; upgrades before refills

  L8: slots Mortar crew, Recon drone, Machine-gun UGV, ATGM team (Stugna type), Grenadier (RPG), Rifle squad, MANPADS team (Igla type), Marksman, Fibre-optic FPV operator; buys d7 (Recon optics 1) > a5 (Machine gunner) > d1 (Bomber) > i6 (Sniper) > d6 (Recon slot) > a2 (Grenadier school) > i7 (Mortar ammo) > d5 (Fibre-optic FPV) > a3 (Fire discipline) > i4 (Howitzer call) > a1 (Rifleman II); no structures; upgrades MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner first; keeps 50 money back; refills before upgrades


What changed vs the previous best:

  L1: took EW station, ATGM team (Stugna type); plan: added i2 (Next wave composition); structures now none; now refills first

  L2: dropped ATGM team (Stugna type), Mortar crew; took Sniper, Marksman, Fibre-optic FPV operator, FPV drone operator, Air defence gun; plan: removed i7; structures now 1 trench@K; 4 wire@F; 3 trench@F; upgrade order now Sniper, Marksman

  L4: structures now 2 wire@F; 3 hedgehog@K; 2 hedgehog@K; 1 hedgehog@K; upgrade order now Fibre-optic FPV operator, FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner; reserve 50 -> 0

  L5: dropped Fibre-optic FPV operator, MANPADS team (Igla type), ATGM team (Stugna type); took Machine-gun UGV, Machine gunner; plan: added d3 (EW station), i7 (Mortar ammo), a7 (Engineering training), i4 (Howitzer call), i2 (Next wave composition), i5 (Auto-call), d6 (Recon slot), d1 (Bomber); removed i6, d5, d2, d8, i8; reserve 200 -> 50

  L6: dropped Mortar crew; plan: removed a4; upgrade order now Machine gunner, Marksman, Sniper; now refills first; reserve 0 -> 50

  L7: structures now 1 hedgehog@F; 3 wire@F; 3 hedgehog@K; upgrade order now Fibre-optic FPV operator

  L8: took Mortar crew, Machine-gun UGV; plan: removed d8


## Generation 9 — best mean last wave 22.81 (top 5: 22.81, 22.75, 21.87, 21.56, 21.50)


Best strategy (g19):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, ATGM team (Stugna type), Grenadier (RPG); buys a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > i2 (Next wave composition) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); no structures; upgrades MANPADS team (Igla type), FPV drone operator, Machine gunner, Fibre-optic FPV operator, Marksman first; keeps 0 money back; refills before upgrades

  L2: slots Sniper, Grenadier (RPG), Rifle squad, Recon drone, Fibre-optic FPV operator, FPV drone operator, Air defence gun; buys i5 (Auto-call) > a6 (Robotic platforms) > d1 (Bomber) > d8 (Recon optics 2) > a3 (Fire discipline) > a1 (Rifleman II) > i6 (Sniper) > d6 (Recon slot) > i3 (Radio intercepts III); 1 trench on the flank; 4 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Sniper, Marksman first; keeps 50 money back; refills before upgrades

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), Anti-tank missile team, Sniper; buys a8 (Prepared positions) > d6 (Recon slot) > d4 (Factory FPV) > i6 (Sniper) > d1 (Bomber) > a1 (Rifleman II) > d7 (Recon optics 1) > a3 (Fire discipline); 3 barbed wire on the flank; 2 barbed wire on the flank; 2 trench on the flank; upgrades Marksman, Sniper, Machine gunner first; keeps 50 money back; upgrades before refills

  L4: slots Recon drone, Rifle squad, Grenadier (RPG), Bomber drone operator (Mavic type); buys a6 (Robotic platforms) > a1 (Rifleman II) > i4 (Howitzer call) > d7 (Recon optics 1) > i3 (Radio intercepts III) > d5 (Fibre-optic FPV) > a8 (Prepared positions) > a2 (Grenadier school) > a3 (Fire discipline) > d2 (Improvised FPV) > i2 (Next wave composition); 2 barbed wire on the front (centre); 3 hedgehog on the flank; 2 hedgehog on the flank; 1 hedgehog on the flank; upgrades Fibre-optic FPV operator, FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner first; keeps 0 money back; refills before upgrades

  L5: slots Bomber drone operator (Mavic type), Rifle squad, Mortar crew, Grenadier (RPG), Recon drone, Machine-gun UGV, Air defence gun, Machine gunner; buys d3 (EW station) > i7 (Mortar ammo) > d7 (Recon optics 1) > a7 (Engineering training) > a2 (Grenadier school) > i4 (Howitzer call) > i2 (Next wave composition) > i5 (Auto-call) > d6 (Recon slot) > d1 (Bomber); 3 trench on the flank; 2 hedgehog on the flank; upgrades Sniper, Fibre-optic FPV operator, FPV drone operator, Machine gunner, Marksman, MANPADS team (Igla type), ATGM team (Stugna type) first; keeps 50 money back; upgrades before refills

  L6: slots Recon drone, Marksman, Grenadier (RPG), Rifle squad, ATGM team (Stugna type); buys d3 (EW station) > d8 (Recon optics 2) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d1 (Bomber) > a6 (Robotic platforms) > i3 (Radio intercepts III); 3 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Machine gunner, Marksman, Sniper first; keeps 200 money back; refills before upgrades

  L7: slots Rifle squad, Grenadier (RPG), Mortar crew, Recon drone, ATGM team (Stugna type); buys i8 (Mortar crew) > d7 (Recon optics 1) > a6 (Robotic platforms) > i6 (Sniper) > d5 (Fibre-optic FPV) > a1 (Rifleman II); 3 barbed wire on the flank; 4 trench on the flank; upgrades Machine gunner, Marksman, FPV drone operator, Fibre-optic FPV operator, Sniper, ATGM team (Stugna type), MANPADS team (Igla type) first; keeps 50 money back; upgrades before refills

  L8: slots Mortar crew, Recon drone, Machine-gun UGV, ATGM team (Stugna type), Grenadier (RPG), Rifle squad, MANPADS team (Igla type), Marksman, Grenadier (RPG); buys d7 (Recon optics 1) > a5 (Machine gunner) > d1 (Bomber) > i6 (Sniper) > d6 (Recon slot) > a2 (Grenadier school) > i7 (Mortar ammo) > d5 (Fibre-optic FPV) > a3 (Fire discipline) > i4 (Howitzer call) > a1 (Rifleman II); no structures; upgrades MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner first; keeps 200 money back; upgrades before refills


What changed vs the previous best:

  L1: upgrade order now MANPADS team (Igla type), FPV drone operator, Machine gunner, Fibre-optic FPV operator, Marksman

  L2: dropped Marksman

  L3: plan: added d4 (Factory FPV); now upgrades first

  L4: plan: reordered (now a6 > a1 > i4 > d7 > i3 > d5)...

  L5: structures now 3 trench@K; 2 hedgehog@K

  L6: reserve 50 -> 200

  L7: took Recon drone; plan: added a6 (Robotic platforms), a1 (Rifleman II); removed i5, d3, a7, d4, d1, a2, i4, a5, d2; structures now 3 wire@K; 4 trench@K; upgrade order now Machine gunner, Marksman, FPV drone operator, Fibre-optic FPV operator, Sniper, ATGM team (Stugna type), MANPADS team (Igla type)

  L8: dropped Fibre-optic FPV operator; now upgrades first; reserve 50 -> 200


## Generation 10 — best mean last wave 22.62 (top 5: 22.62, 22.37, 22.31, 22.12, 22.06)


Best strategy (g08):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, ATGM team (Stugna type), Grenadier (RPG); buys a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > d7 (Recon optics 1) > i2 (Next wave composition) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); 1 hedgehog on the flank; upgrades MANPADS team (Igla type), FPV drone operator, Machine gunner, Sniper, Fibre-optic FPV operator, Marksman first; keeps 0 money back; refills before upgrades

  L2: slots Grenadier (RPG), Rifle squad, Recon drone, Marksman, Fibre-optic FPV operator, FPV drone operator, Machine-gun UGV, Air defence gun; buys i5 (Auto-call) > a6 (Robotic platforms) > d1 (Bomber) > d8 (Recon optics 2) > a3 (Fire discipline) > a1 (Rifleman II) > i6 (Sniper) > d6 (Recon slot) > i3 (Radio intercepts III); 1 trench on the flank; 4 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Sniper, Marksman first; keeps 50 money back; refills before upgrades

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), Anti-tank missile team, Sniper; buys a8 (Prepared positions) > d6 (Recon slot) > a3 (Fire discipline) > d1 (Bomber) > a1 (Rifleman II) > d7 (Recon optics 1) > i6 (Sniper); 3 barbed wire on the flank; 2 barbed wire on the flank; 2 trench on the flank; upgrades Marksman, Sniper, Machine gunner first; keeps 50 money back; upgrades before refills

  L4: slots Recon drone, Rifle squad, Grenadier (RPG), Bomber drone operator (Mavic type); buys a3 (Fire discipline) > a1 (Rifleman II) > a2 (Grenadier school) > d2 (Improvised FPV) > i3 (Radio intercepts III) > i2 (Next wave composition) > d5 (Fibre-optic FPV) > d7 (Recon optics 1) > a8 (Prepared positions) > i4 (Howitzer call) > a6 (Robotic platforms); 2 barbed wire on the front (centre); 4 hedgehog on the flank; 2 hedgehog on the flank; upgrades Fibre-optic FPV operator, FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner, Marksman first; keeps 0 money back; refills before upgrades

  L5: slots Bomber drone operator (Mavic type), Recon drone, Rifle squad, Mortar crew, Grenadier (RPG), Machine-gun UGV, Air defence gun, Machine gunner; buys d7 (Recon optics 1) > d2 (Improvised FPV) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d8 (Recon optics 2) > a2 (Grenadier school); 3 trench on the front (centre); 2 trench on the front (centre); 3 barbed wire on the front (centre); upgrades Sniper, Fibre-optic FPV operator, Machine gunner, Marksman, MANPADS team (Igla type), ATGM team (Stugna type) first; keeps 200 money back; refills before upgrades

  L6: slots Recon drone, Marksman, Grenadier (RPG), Rifle squad, ATGM team (Stugna type); buys d3 (EW station) > d8 (Recon optics 2) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d1 (Bomber) > a6 (Robotic platforms) > i3 (Radio intercepts III); 3 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Sniper, Machine gunner, Marksman first; keeps 50 money back; upgrades before refills

  L7: slots Rifle squad, Fibre-optic FPV operator, Grenadier (RPG), MANPADS team (Igla type), Mortar crew, ATGM team (Stugna type); buys d7 (Recon optics 1) > i5 (Auto-call) > d3 (EW station) > a7 (Engineering training) > d4 (Factory FPV) > d1 (Bomber) > a2 (Grenadier school) > i8 (Mortar crew) > d5 (Fibre-optic FPV) > i4 (Howitzer call) > a4 (Field medicine) > a5 (Machine gunner) > d2 (Improvised FPV) > i6 (Sniper); 1 hedgehog on the front (centre); 3 barbed wire on the front (centre); 2 hedgehog on the flank; upgrades Sniper first; keeps 50 money back; upgrades before refills

  L8: slots Mortar crew, Recon drone, Machine-gun UGV, ATGM team (Stugna type), Grenadier (RPG), Rifle squad, MANPADS team (Igla type), Marksman, Fibre-optic FPV operator; buys i2 (Next wave composition) > d6 (Recon slot) > d7 (Recon optics 1) > a4 (Field medicine) > i6 (Sniper) > a6 (Robotic platforms) > d3 (EW station) > a7 (Engineering training) > d1 (Bomber) > d8 (Recon optics 2); no structures; upgrades MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner, Fibre-optic FPV operator first; keeps 50 money back; refills before upgrades


What changed vs the previous best:

  L1: plan: reordered (now a7 > d6 > a5 > d7 > i2 > d5)...; structures now 1 hedgehog@K; upgrade order now MANPADS team (Igla type), FPV drone operator, Machine gunner, Sniper, Fibre-optic FPV operator, Marksman

  L2: dropped Sniper; took Marksman, Machine-gun UGV

  L3: plan: removed d4

  L4: plan: reordered (now a3 > a1 > a2 > d2 > i3 > i2)...; structures now 2 wire@F; 4 hedgehog@K; 2 hedgehog@K; upgrade order now Fibre-optic FPV operator, FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner, Marksman

  L5: plan: added d2 (Improvised FPV), d5 (Fibre-optic FPV), i8 (Mortar crew), d8 (Recon optics 2); removed d3, i7, a7, i4, i2, i5, d6, d1; structures now 3 trench@F; 2 trench@F; 3 wire@F; upgrade order now Sniper, Fibre-optic FPV operator, Machine gunner, Marksman, MANPADS team (Igla type), ATGM team (Stugna type); now refills first; reserve 50 -> 200

  L6: upgrade order now Sniper, Machine gunner, Marksman; now upgrades first; reserve 200 -> 50

  L7: dropped Recon drone; took Fibre-optic FPV operator, MANPADS team (Igla type); plan: added i5 (Auto-call), d3 (EW station), a7 (Engineering training), d4 (Factory FPV), d1 (Bomber), a2 (Grenadier school), i4 (Howitzer call), a4 (Field medicine), a5 (Machine gunner), d2 (Improvised FPV); removed a6, a1; structures now 1 hedgehog@F; 3 wire@F; 2 hedgehog@K; upgrade order now Sniper

  L8: took Fibre-optic FPV operator; plan: added i2 (Next wave composition), a4 (Field medicine), a6 (Robotic platforms), d3 (EW station), a7 (Engineering training), d8 (Recon optics 2); removed a5, a2, i7, d5, a3, i4, a1; upgrade order now MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner, Fibre-optic FPV operator; now refills first; reserve 200 -> 50


## Generation 11 — best mean last wave 22.50 (top 5: 22.50, 22.25, 22.25, 22.19, 22.19)


Best strategy (g29):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, ATGM team (Stugna type), Grenadier (RPG); buys d6 (Recon slot) > d4 (Factory FPV) > a5 (Machine gunner) > a7 (Engineering training) > i2 (Next wave composition) > d5 (Fibre-optic FPV) > d7 (Recon optics 1) > a1 (Rifleman II) > d3 (EW station); 1 barbed wire on the front (centre); upgrades MANPADS team (Igla type), FPV drone operator, Machine gunner, Fibre-optic FPV operator, Sniper, Marksman first; keeps 0 money back; refills before upgrades

  L2: slots Sniper, Grenadier (RPG), Mortar crew, Rifle squad, Recon drone, Fibre-optic FPV operator, FPV drone operator, Air defence gun; buys i5 (Auto-call) > i6 (Sniper) > d8 (Recon optics 2) > a1 (Rifleman II) > d6 (Recon slot) > a3 (Fire discipline) > d1 (Bomber) > i3 (Radio intercepts III) > a6 (Robotic platforms); 1 trench on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Sniper, Marksman first; keeps 50 money back; refills before upgrades

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), Anti-tank missile team, Sniper; buys a8 (Prepared positions) > d6 (Recon slot) > d1 (Bomber) > a1 (Rifleman II) > d7 (Recon optics 1) > i6 (Sniper); 3 barbed wire on the flank; 2 barbed wire on the flank; 2 trench on the flank; upgrades Marksman, Machine gunner first; keeps 50 money back; upgrades before refills

  L4: slots Recon drone, Rifle squad, Grenadier (RPG), Bomber drone operator (Mavic type); buys a3 (Fire discipline) > a1 (Rifleman II) > a2 (Grenadier school) > d2 (Improvised FPV) > i3 (Radio intercepts III) > i2 (Next wave composition) > d5 (Fibre-optic FPV) > d7 (Recon optics 1) > a8 (Prepared positions) > i4 (Howitzer call) > a6 (Robotic platforms); 3 barbed wire on the front (centre); 4 hedgehog on the flank; 2 hedgehog on the flank; upgrades Fibre-optic FPV operator, FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner, Marksman first; keeps 0 money back; refills before upgrades

  L5: slots Bomber drone operator (Mavic type), Recon drone, Rifle squad, Mortar crew, Grenadier (RPG), Machine-gun UGV, Air defence gun, Machine gunner; buys d7 (Recon optics 1) > d2 (Improvised FPV) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d8 (Recon optics 2) > a2 (Grenadier school); 2 barbed wire on the front (centre); 1 trench on the flank; 3 hedgehog on the front (centre); upgrades Sniper, Marksman, ATGM team (Stugna type), Machine gunner, MANPADS team (Igla type), Fibre-optic FPV operator first; keeps 200 money back; refills before upgrades

  L6: slots ATGM team (Stugna type), Grenadier (RPG), Mortar crew, Recon drone, Machine gunner, FPV drone operator; buys d3 (EW station) > a8 (Prepared positions) > d8 (Recon optics 2) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d1 (Bomber) > a6 (Robotic platforms) > i3 (Radio intercepts III); 3 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Sniper, Machine gunner, Marksman first; keeps 0 money back; refills before upgrades

  L7: slots Rifle squad, Fibre-optic FPV operator, Grenadier (RPG), MANPADS team (Igla type), Mortar crew, ATGM team (Stugna type); buys d7 (Recon optics 1) > i5 (Auto-call) > d3 (EW station) > a7 (Engineering training) > d4 (Factory FPV) > d1 (Bomber) > a2 (Grenadier school) > i8 (Mortar crew) > d5 (Fibre-optic FPV) > i4 (Howitzer call) > a4 (Field medicine) > a5 (Machine gunner) > d2 (Improvised FPV) > i6 (Sniper); 1 hedgehog on the front (centre); 3 barbed wire on the front (centre); 3 hedgehog on the flank; upgrades Fibre-optic FPV operator first; keeps 50 money back; upgrades before refills

  L8: slots Mortar crew, Recon drone, Machine-gun UGV, ATGM team (Stugna type), Grenadier (RPG), EW station, Rifle squad, MANPADS team (Igla type), Marksman, Fibre-optic FPV operator; buys d7 (Recon optics 1) > a5 (Machine gunner) > d1 (Bomber) > i6 (Sniper) > d6 (Recon slot) > a2 (Grenadier school) > i7 (Mortar ammo) > d5 (Fibre-optic FPV) > d2 (Improvised FPV) > a3 (Fire discipline) > i4 (Howitzer call) > a1 (Rifleman II); no structures; upgrades MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner first; keeps 50 money back; refills before upgrades


What changed vs the previous best:

  L1: plan: added d4 (Factory FPV); structures now 1 wire@F; upgrade order now MANPADS team (Igla type), FPV drone operator, Machine gunner, Fibre-optic FPV operator, Sniper, Marksman

  L2: dropped Marksman, Machine-gun UGV; took Sniper, Mortar crew; plan: reordered (now i5 > i6 > d8 > a1 > d6 > a3)...; structures now 1 trench@K; 3 wire@F; 3 trench@F

  L3: plan: removed a3; upgrade order now Marksman, Machine gunner

  L4: structures now 3 wire@F; 4 hedgehog@K; 2 hedgehog@K

  L5: structures now 2 wire@F; 1 trench@K; 3 hedgehog@F; upgrade order now Sniper, Marksman, ATGM team (Stugna type), Machine gunner, MANPADS team (Igla type), Fibre-optic FPV operator

  L6: dropped Marksman, Rifle squad; took Mortar crew, Machine gunner, FPV drone operator; plan: added a8 (Prepared positions); now refills first; reserve 50 -> 0

  L7: structures now 1 hedgehog@F; 3 wire@F; 3 hedgehog@K; upgrade order now Fibre-optic FPV operator

  L8: took EW station; plan: added a5 (Machine gunner), a2 (Grenadier school), i7 (Mortar ammo), d5 (Fibre-optic FPV), d2 (Improvised FPV), a3 (Fire discipline), i4 (Howitzer call), a1 (Rifleman II); removed i2, a4, a6, d3, a7, d8; upgrade order now MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner


## Generation 12 — best mean last wave 21.75 (top 5: 21.75, 21.69, 21.56, 21.56, 21.50)


Best strategy (g18):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, ATGM team (Stugna type), Grenadier (RPG); buys d2 (Improvised FPV) > a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); 1 barbed wire on the front (centre); upgrades Machine gunner, MANPADS team (Igla type), Marksman, Sniper, Fibre-optic FPV operator, FPV drone operator first; keeps 0 money back; refills before upgrades

  L2: slots Sniper, Grenadier (RPG), Mortar crew, Rifle squad, Recon drone, Fibre-optic FPV operator, Air defence gun; buys i5 (Auto-call) > a6 (Robotic platforms) > d1 (Bomber) > d8 (Recon optics 2) > a3 (Fire discipline) > a1 (Rifleman II) > i6 (Sniper) > d6 (Recon slot) > i3 (Radio intercepts III); 1 trench on the flank; 3 barbed wire on the front (centre); 2 trench on the front (centre); 1 trench on the front (centre); upgrades Sniper, Marksman first; keeps 50 money back; refills before upgrades

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), Anti-tank missile team, Sniper; buys d1 (Bomber) > d6 (Recon slot) > d4 (Factory FPV) > i6 (Sniper) > a8 (Prepared positions) > d7 (Recon optics 1) > a3 (Fire discipline); 3 barbed wire on the flank; 2 barbed wire on the flank; 2 trench on the flank; upgrades Marksman, Sniper, Machine gunner first; keeps 50 money back; upgrades before refills

  L4: slots Recon drone, Rifle squad, Grenadier (RPG), Bomber drone operator (Mavic type); buys a6 (Robotic platforms) > i3 (Radio intercepts III) > a2 (Grenadier school) > i2 (Next wave composition) > a1 (Rifleman II) > d7 (Recon optics 1) > d2 (Improvised FPV) > a8 (Prepared positions) > d5 (Fibre-optic FPV) > a3 (Fire discipline) > i4 (Howitzer call); 2 barbed wire on the front (centre); 3 hedgehog on the flank; 2 hedgehog on the flank; 1 hedgehog on the flank; upgrades FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner first; keeps 0 money back; refills before upgrades

  L5: slots Bomber drone operator (Mavic type), Rifle squad, Mortar crew, FPV drone operator, Grenadier (RPG), Recon drone, Machine-gun UGV, Air defence gun, Machine gunner; buys d3 (EW station) > i7 (Mortar ammo) > d7 (Recon optics 1) > a7 (Engineering training) > a2 (Grenadier school) > i4 (Howitzer call) > i2 (Next wave composition) > i5 (Auto-call) > d6 (Recon slot) > d1 (Bomber); 2 barbed wire on the front (centre); 1 trench on the flank; 3 hedgehog on the front (centre); upgrades Fibre-optic FPV operator, MANPADS team (Igla type), Sniper, ATGM team (Stugna type), FPV drone operator, Marksman, Machine gunner first; keeps 50 money back; upgrades before refills

  L6: slots ATGM team (Stugna type), Grenadier (RPG), Mortar crew, Recon drone, Machine gunner, EW station, FPV drone operator; buys d1 (Bomber) > d3 (EW station) > a4 (Field medicine) > i3 (Radio intercepts III) > i8 (Mortar crew) > d8 (Recon optics 2) > d5 (Fibre-optic FPV); 3 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Machine gunner, Marksman, Sniper first; keeps 0 money back; refills before upgrades

  L7: slots Fibre-optic FPV operator, Rifle squad, Grenadier (RPG), MANPADS team (Igla type); buys d7 (Recon optics 1) > i5 (Auto-call) > d3 (EW station) > a7 (Engineering training) > d4 (Factory FPV) > d1 (Bomber) > a2 (Grenadier school) > i8 (Mortar crew) > d5 (Fibre-optic FPV) > i4 (Howitzer call) > a5 (Machine gunner) > d2 (Improvised FPV) > i6 (Sniper) > i2 (Next wave composition); 1 hedgehog on the front (centre); 3 barbed wire on the front (centre); 3 hedgehog on the flank; upgrades Fibre-optic FPV operator first; keeps 50 money back; upgrades before refills

  L8: slots Mortar crew, Recon drone, Machine-gun UGV, ATGM team (Stugna type), Grenadier (RPG), Rifle squad, MANPADS team (Igla type), Marksman, Fibre-optic FPV operator; buys d7 (Recon optics 1) > a5 (Machine gunner) > d1 (Bomber) > i6 (Sniper) > d6 (Recon slot) > a2 (Grenadier school) > i7 (Mortar ammo) > d5 (Fibre-optic FPV) > a3 (Fire discipline) > i4 (Howitzer call) > a1 (Rifleman II); 3 trench on the flank; upgrades MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner first; keeps 50 money back; upgrades before refills


What changed vs the previous best:

  L1: plan: added d2 (Improvised FPV); removed d4, i2; upgrade order now Machine gunner, MANPADS team (Igla type), Marksman, Sniper, Fibre-optic FPV operator, FPV drone operator

  L2: dropped FPV drone operator; plan: reordered (now i5 > a6 > d1 > d8 > a3 > a1)...; structures now 1 trench@K; 3 wire@F; 2 trench@F; 1 trench@F

  L3: plan: added d4 (Factory FPV), a3 (Fire discipline); removed a1; upgrade order now Marksman, Sniper, Machine gunner

  L4: plan: reordered (now a6 > i3 > a2 > i2 > a1 > d7)...; structures now 2 wire@F; 3 hedgehog@K; 2 hedgehog@K; 1 hedgehog@K; upgrade order now FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner

  L5: took FPV drone operator; plan: added d3 (EW station), i7 (Mortar ammo), a7 (Engineering training), i4 (Howitzer call), i2 (Next wave composition), i5 (Auto-call), d6 (Recon slot), d1 (Bomber); removed d2, d5, i8, d8; upgrade order now Fibre-optic FPV operator, MANPADS team (Igla type), Sniper, ATGM team (Stugna type), FPV drone operator, Marksman, Machine gunner; now upgrades first; reserve 200 -> 50

  L6: took EW station; plan: added a4 (Field medicine); removed a8, a6; upgrade order now Machine gunner, Marksman, Sniper

  L7: dropped Mortar crew, ATGM team (Stugna type); plan: added i2 (Next wave composition); removed a4

  L8: dropped EW station; plan: removed d2; structures now 3 trench@K; now upgrades first


## Generation 13 — best mean last wave 22.12 (top 5: 22.12, 21.94, 21.81, 21.75, 21.69)


Best strategy (g40):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, ATGM team (Stugna type), Grenadier (RPG); buys d2 (Improvised FPV) > a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); 1 barbed wire on the front (centre); upgrades Machine gunner, MANPADS team (Igla type), Marksman, Sniper, Fibre-optic FPV operator, FPV drone operator first; keeps 0 money back; refills before upgrades

  L2: slots Recon drone, Rifle squad, Grenadier (RPG); buys i5 (Auto-call) > a6 (Robotic platforms) > d1 (Bomber) > d8 (Recon optics 2) > a3 (Fire discipline) > a1 (Rifleman II) > i6 (Sniper) > d6 (Recon slot) > i3 (Radio intercepts III); 2 hedgehog on the front (centre); 1 hedgehog on the front (centre); 3 trench on the flank; upgrades Sniper, Marksman first; keeps 50 money back; refills before upgrades

  L3: slots Rifle squad, Grenadier (RPG), Marksman; buys d7 (Recon optics 1) > i6 (Sniper) > d3 (EW station) > a1 (Rifleman II) > a8 (Prepared positions) > d1 (Bomber) > d6 (Recon slot); 3 barbed wire on the flank; 2 barbed wire on the flank; 2 trench on the flank; upgrades Marksman, Sniper, Machine gunner first; keeps 50 money back; upgrades before refills

  L4: slots Recon drone, Rifle squad, Grenadier (RPG), Bomber drone operator (Mavic type); buys a6 (Robotic platforms) > i3 (Radio intercepts III) > a2 (Grenadier school) > i2 (Next wave composition) > a1 (Rifleman II) > d7 (Recon optics 1) > d2 (Improvised FPV) > a8 (Prepared positions) > d3 (EW station) > d5 (Fibre-optic FPV) > a3 (Fire discipline) > i4 (Howitzer call); 2 barbed wire on the front (centre); 3 hedgehog on the flank; 2 hedgehog on the flank; 1 hedgehog on the flank; upgrades FPV drone operator, Sniper, ATGM team (Stugna type), Machine gunner first; keeps 0 money back; refills before upgrades

  L5: slots Bomber drone operator (Mavic type), Rifle squad, Mortar crew, FPV drone operator, Recon drone, Machine-gun UGV, Air defence gun, Machine gunner; buys d3 (EW station) > i7 (Mortar ammo) > d7 (Recon optics 1) > a7 (Engineering training) > a2 (Grenadier school) > i4 (Howitzer call) > i2 (Next wave composition) > i5 (Auto-call) > d6 (Recon slot) > d1 (Bomber); 2 barbed wire on the front (centre); 1 trench on the flank; 3 hedgehog on the front (centre); upgrades Fibre-optic FPV operator, MANPADS team (Igla type), Sniper, ATGM team (Stugna type), FPV drone operator, Marksman, Machine gunner first; keeps 50 money back; upgrades before refills

  L6: slots ATGM team (Stugna type), Grenadier (RPG), Mortar crew, Recon drone, Machine gunner, EW station, Grenadier (RPG); buys d5 (Fibre-optic FPV) > i8 (Mortar crew) > d1 (Bomber) > d8 (Recon optics 2) > d3 (EW station) > a4 (Field medicine) > i3 (Radio intercepts III); 3 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades FPV drone operator, MANPADS team (Igla type) first; keeps 0 money back; refills before upgrades

  L7: slots Fibre-optic FPV operator, Rifle squad, Grenadier (RPG), MANPADS team (Igla type); buys i5 (Auto-call) > d4 (Factory FPV) > d5 (Fibre-optic FPV) > d7 (Recon optics 1) > d1 (Bomber) > a7 (Engineering training) > d2 (Improvised FPV) > a2 (Grenadier school) > i8 (Mortar crew) > i4 (Howitzer call) > a5 (Machine gunner) > i6 (Sniper) > d3 (EW station); 1 hedgehog on the front (centre); 3 barbed wire on the front (centre); 3 hedgehog on the flank; upgrades Machine gunner, Sniper, MANPADS team (Igla type) first; keeps 50 money back; upgrades before refills

  L8: slots Mortar crew, Recon drone, Machine-gun UGV, ATGM team (Stugna type), Grenadier (RPG), Rifle squad, MANPADS team (Igla type), Marksman, Fibre-optic FPV operator, FPV drone operator; buys d7 (Recon optics 1) > a5 (Machine gunner) > d1 (Bomber) > i6 (Sniper) > d6 (Recon slot) > a2 (Grenadier school) > i7 (Mortar ammo) > d5 (Fibre-optic FPV) > a3 (Fire discipline) > i4 (Howitzer call) > a1 (Rifleman II); 3 trench on the flank; upgrades MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner first; keeps 200 money back; upgrades before refills


What changed vs the previous best:

  L2: dropped Sniper, Mortar crew, Fibre-optic FPV operator, Air defence gun; structures now 2 hedgehog@F; 1 hedgehog@F; 3 trench@K

  L3: dropped Recon drone, Anti-tank missile team, Sniper; took Marksman; plan: added d3 (EW station), a1 (Rifleman II); removed d4, a3

  L4: plan: added d3 (EW station)

  L5: dropped Grenadier (RPG)

  L6: dropped FPV drone operator; plan: reordered (now d5 > i8 > d1 > d8 > d3 > a4)...; upgrade order now FPV drone operator, MANPADS team (Igla type)

  L7: plan: removed i2; upgrade order now Machine gunner, Sniper, MANPADS team (Igla type)

  L8: took FPV drone operator; reserve 50 -> 200


## Generation 14 — best mean last wave 23.06 (top 5: 23.06, 22.75, 22.62, 22.19, 22.19)


Best strategy (g01):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, ATGM team (Stugna type), Grenadier (RPG); buys a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > d7 (Recon optics 1) > i2 (Next wave composition) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); no structures; upgrades MANPADS team (Igla type), FPV drone operator, Machine gunner, Sniper, Fibre-optic FPV operator, Marksman first; keeps 0 money back; refills before upgrades

  L2: slots EW station, Grenadier (RPG), Rifle squad, Recon drone, Marksman, Fibre-optic FPV operator, FPV drone operator, Machine-gun UGV, Air defence gun; buys i5 (Auto-call) > a6 (Robotic platforms) > d1 (Bomber) > d8 (Recon optics 2) > a3 (Fire discipline) > a1 (Rifleman II) > i6 (Sniper) > d6 (Recon slot) > i3 (Radio intercepts III); 1 trench on the flank; 4 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Marksman, Sniper first; keeps 50 money back; refills before upgrades

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), Anti-tank missile team, Sniper; buys a8 (Prepared positions) > d6 (Recon slot) > a3 (Fire discipline) > d1 (Bomber) > a1 (Rifleman II) > d7 (Recon optics 1); 3 barbed wire on the flank; 2 barbed wire on the flank; 2 trench on the flank; upgrades Marksman, Sniper, Machine gunner first; keeps 50 money back; upgrades before refills

  L4: slots Recon drone, Rifle squad, Grenadier (RPG), Bomber drone operator (Mavic type); buys a3 (Fire discipline) > a1 (Rifleman II) > a2 (Grenadier school) > d2 (Improvised FPV) > i3 (Radio intercepts III) > i2 (Next wave composition) > d5 (Fibre-optic FPV) > d7 (Recon optics 1) > a8 (Prepared positions) > i4 (Howitzer call) > a6 (Robotic platforms); 2 barbed wire on the front (centre); 3 hedgehog on the flank; 2 hedgehog on the flank; upgrades Fibre-optic FPV operator, FPV drone operator, ATGM team (Stugna type), Machine gunner, Marksman first; keeps 0 money back; refills before upgrades

  L5: slots Bomber drone operator (Mavic type), Recon drone, Rifle squad, Mortar crew, Grenadier (RPG), Machine-gun UGV, Air defence gun, Machine gunner; buys d7 (Recon optics 1) > d2 (Improvised FPV) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d8 (Recon optics 2) > a2 (Grenadier school); 3 trench on the front (centre); 2 trench on the front (centre); 3 barbed wire on the front (centre); upgrades ATGM team (Stugna type), Fibre-optic FPV operator, Marksman, MANPADS team (Igla type), Sniper, Machine gunner first; keeps 200 money back; refills before upgrades

  L6: slots Recon drone, Marksman, Grenadier (RPG), Rifle squad, ATGM team (Stugna type); buys d3 (EW station) > d8 (Recon optics 2) > d5 (Fibre-optic FPV) > d1 (Bomber) > a6 (Robotic platforms) > i3 (Radio intercepts III); 2 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Sniper, Machine gunner, Marksman first; keeps 0 money back; refills before upgrades

  L7: slots Grenadier (RPG), EW station, ATGM team (Stugna type); buys d7 (Recon optics 1) > i5 (Auto-call) > d3 (EW station) > a7 (Engineering training) > d4 (Factory FPV) > d1 (Bomber) > a2 (Grenadier school) > i8 (Mortar crew) > d5 (Fibre-optic FPV) > i4 (Howitzer call) > a4 (Field medicine) > a5 (Machine gunner) > d2 (Improvised FPV) > i6 (Sniper); 1 hedgehog on the front (centre); 3 barbed wire on the front (centre); 2 hedgehog on the flank; upgrades Sniper first; keeps 50 money back; refills before upgrades

  L8: slots Recon drone, EW station, Grenadier (RPG), Rifle squad, MANPADS team (Igla type), Marksman, Fibre-optic FPV operator; buys d7 (Recon optics 1) > a5 (Machine gunner) > i2 (Next wave composition) > d1 (Bomber) > i6 (Sniper) > d6 (Recon slot) > a2 (Grenadier school) > i7 (Mortar ammo) > d5 (Fibre-optic FPV) > d2 (Improvised FPV) > a3 (Fire discipline) > i4 (Howitzer call) > a1 (Rifleman II); 3 trench on the flank; upgrades MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner, Fibre-optic FPV operator first; keeps 0 money back; upgrades before refills


What changed vs the previous best:

  L1: plan: added i2 (Next wave composition); removed d2; structures now none; upgrade order now MANPADS team (Igla type), FPV drone operator, Machine gunner, Sniper, Fibre-optic FPV operator, Marksman

  L2: took EW station, Marksman, Fibre-optic FPV operator, FPV drone operator, Machine-gun UGV, Air defence gun; structures now 1 trench@K; 4 wire@F; 3 trench@F; upgrade order now Marksman, Sniper

  L3: dropped Marksman; took Recon drone, Anti-tank missile team, Sniper; plan: added a3 (Fire discipline); removed i6, d3

  L4: plan: removed d3; structures now 2 wire@F; 3 hedgehog@K; 2 hedgehog@K; upgrade order now Fibre-optic FPV operator, FPV drone operator, ATGM team (Stugna type), Machine gunner, Marksman

  L5: dropped FPV drone operator; took Grenadier (RPG); plan: added d2 (Improvised FPV), d5 (Fibre-optic FPV), i8 (Mortar crew), d8 (Recon optics 2); removed d3, i7, a7, i4, i2, i5, d6, d1; structures now 3 trench@F; 2 trench@F; 3 wire@F; upgrade order now ATGM team (Stugna type), Fibre-optic FPV operator, Marksman, MANPADS team (Igla type), Sniper, Machine gunner; now refills first; reserve 50 -> 200

  L6: dropped Mortar crew, Machine gunner, EW station; took Marksman, Rifle squad; plan: added a6 (Robotic platforms); removed i8, a4; structures now 2 hedgehog@K; 3 wire@F; 3 trench@F; upgrade order now Sniper, Machine gunner, Marksman

  L7: dropped Fibre-optic FPV operator, Rifle squad, MANPADS team (Igla type); took EW station, ATGM team (Stugna type); plan: added a4 (Field medicine); structures now 1 hedgehog@F; 3 wire@F; 2 hedgehog@K; upgrade order now Sniper; now refills first

  L8: dropped Mortar crew, Machine-gun UGV, ATGM team (Stugna type), FPV drone operator; took EW station; plan: added i2 (Next wave composition), d2 (Improvised FPV); upgrade order now MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner, Fibre-optic FPV operator; reserve 200 -> 0


## Generation 15 — best mean last wave 21.87 (top 5: 21.87, 21.69, 21.69, 21.56, 21.56)


Best strategy (g00):

  L1: slots Recon drone, Rifle squad, MANPADS team (Igla type), EW station, ATGM team (Stugna type), Grenadier (RPG); buys a7 (Engineering training) > d6 (Recon slot) > a5 (Machine gunner) > d7 (Recon optics 1) > i2 (Next wave composition) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); no structures; upgrades MANPADS team (Igla type), FPV drone operator, Machine gunner, Sniper, Fibre-optic FPV operator, Marksman first; keeps 0 money back; refills before upgrades

  L2: slots EW station, Grenadier (RPG), Rifle squad, Recon drone, Marksman, Fibre-optic FPV operator, FPV drone operator, Machine-gun UGV, Air defence gun; buys i5 (Auto-call) > a6 (Robotic platforms) > d1 (Bomber) > d8 (Recon optics 2) > a3 (Fire discipline) > a1 (Rifleman II) > i6 (Sniper) > d6 (Recon slot) > i3 (Radio intercepts III); 1 trench on the flank; 4 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Marksman, Sniper first; keeps 50 money back; refills before upgrades

  L3: slots Recon drone, Rifle squad, Grenadier (RPG), Anti-tank missile team, Sniper; buys a8 (Prepared positions) > d6 (Recon slot) > a3 (Fire discipline) > d1 (Bomber) > a1 (Rifleman II) > d7 (Recon optics 1); 3 barbed wire on the flank; 2 barbed wire on the flank; 2 trench on the flank; upgrades Marksman, Sniper, Machine gunner first; keeps 50 money back; upgrades before refills

  L4: slots Recon drone, Rifle squad, Grenadier (RPG), Bomber drone operator (Mavic type); buys a3 (Fire discipline) > a1 (Rifleman II) > a2 (Grenadier school) > d2 (Improvised FPV) > i3 (Radio intercepts III) > i2 (Next wave composition) > d5 (Fibre-optic FPV) > d7 (Recon optics 1) > a8 (Prepared positions) > i4 (Howitzer call) > a6 (Robotic platforms); 2 barbed wire on the front (centre); 3 hedgehog on the flank; 2 hedgehog on the flank; upgrades Fibre-optic FPV operator, FPV drone operator, ATGM team (Stugna type), Machine gunner, Marksman first; keeps 0 money back; refills before upgrades

  L5: slots Bomber drone operator (Mavic type), Recon drone, Rifle squad, Mortar crew, Grenadier (RPG), Machine-gun UGV, Air defence gun, Machine gunner; buys d7 (Recon optics 1) > d2 (Improvised FPV) > d5 (Fibre-optic FPV) > i8 (Mortar crew) > d8 (Recon optics 2) > a2 (Grenadier school); 3 trench on the front (centre); 2 trench on the front (centre); 3 barbed wire on the front (centre); upgrades ATGM team (Stugna type), Fibre-optic FPV operator, Marksman, MANPADS team (Igla type), Sniper, Machine gunner first; keeps 200 money back; refills before upgrades

  L6: slots Recon drone, Marksman, Grenadier (RPG), Rifle squad, ATGM team (Stugna type); buys d3 (EW station) > d8 (Recon optics 2) > d5 (Fibre-optic FPV) > d1 (Bomber) > a6 (Robotic platforms) > i3 (Radio intercepts III); 2 hedgehog on the flank; 3 barbed wire on the front (centre); 3 trench on the front (centre); upgrades Sniper, Machine gunner, Marksman first; keeps 0 money back; refills before upgrades

  L7: slots Grenadier (RPG), EW station, ATGM team (Stugna type); buys d7 (Recon optics 1) > i5 (Auto-call) > d3 (EW station) > a7 (Engineering training) > d4 (Factory FPV) > d1 (Bomber) > a2 (Grenadier school) > i8 (Mortar crew) > d5 (Fibre-optic FPV) > i4 (Howitzer call) > a4 (Field medicine) > a5 (Machine gunner) > d2 (Improvised FPV) > i6 (Sniper); 1 hedgehog on the front (centre); 3 barbed wire on the front (centre); 2 hedgehog on the flank; upgrades Sniper first; keeps 50 money back; refills before upgrades

  L8: slots Recon drone, EW station, Grenadier (RPG), Rifle squad, MANPADS team (Igla type), Marksman, Fibre-optic FPV operator; buys d7 (Recon optics 1) > a5 (Machine gunner) > i2 (Next wave composition) > d1 (Bomber) > i6 (Sniper) > d6 (Recon slot) > a2 (Grenadier school) > i7 (Mortar ammo) > d5 (Fibre-optic FPV) > d2 (Improvised FPV) > a3 (Fire discipline) > i4 (Howitzer call) > a1 (Rifleman II); 3 trench on the flank; upgrades MANPADS team (Igla type), Marksman, FPV drone operator, Sniper, Machine gunner, Fibre-optic FPV operator first; keeps 0 money back; upgrades before refills


(best unchanged vs the previous generation)


## Generation 16 — best mean last wave 22.00 (top 5: 22.00, 21.75, 21.62, 21.37, 21.25)


Best strategy (g46):

  L1: slots Machine-gun UGV, Machine-gun UGV, Recon drone, Rifle squad; buys d7 (Recon optics 1) > d6 (Recon slot) > a5 (Machine gunner) > a7 (Engineering training) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); no structures; upgrades Machine gunner, FPV drone operator, MANPADS team (Igla type), Marksman first; keeps 0 money back; upgrades before refills

  L2: slots Recon drone, Grenadier (RPG), Rifle squad; buys d5 (Fibre-optic FPV) > d8 (Recon optics 2) > d2 (Improvised FPV) > a1 (Rifleman II) > i7 (Mortar ammo) > a6 (Robotic platforms) > a2 (Grenadier school) > d7 (Recon optics 1) > a8 (Prepared positions) > i6 (Sniper) > d1 (Bomber) > a3 (Fire discipline); 5 barbed wire on the flank; 2 barbed wire on the flank; 3 trench on the flank; upgrades Machine gunner, Sniper, Fibre-optic FPV operator, ATGM team (Stugna type), FPV drone operator, MANPADS team (Igla type), Marksman first; keeps 0 money back; upgrades before refills

  L3: slots Machine gunner, ATGM team (Stugna type), Rifle squad, Mortar crew, Recon drone, Grenadier (RPG); buys a8 (Prepared positions) > a1 (Rifleman II) > i6 (Sniper) > a7 (Engineering training) > a4 (Field medicine) > d7 (Recon optics 1) > a3 (Fire discipline); no structures; upgrades ATGM team (Stugna type), Marksman first; keeps 300 money back; refills before upgrades

  L4: slots Sniper, Rifle squad, Grenade-launcher UGV, Grenadier (RPG); buys i3 (Radio intercepts III) > d2 (Improvised FPV) > d6 (Recon slot) > a8 (Prepared positions) > a7 (Engineering training); no structures; upgrades Machine gunner, Sniper, ATGM team (Stugna type), Fibre-optic FPV operator first; keeps 0 money back; upgrades before refills

  L5: slots Rifle squad, Marksman, Grenadier (RPG), Recon drone, Sniper, Mortar crew, ATGM team (Stugna type), FPV drone operator; buys i7 (Mortar ammo) > d3 (EW station) > a7 (Engineering training) > i5 (Auto-call) > d6 (Recon slot) > i4 (Howitzer call) > d1 (Bomber); 2 barbed wire on the front (centre); 1 trench on the flank; 3 trench on the front (centre); upgrades Sniper, Marksman first; keeps 0 money back; upgrades before refills

  L6: slots Rifle squad, Recon drone, Mortar crew, Grenade-launcher UGV, Grenadier (RPG), Machine-gun UGV, Machine gunner; buys a1 (Rifleman II) > i2 (Next wave composition) > a7 (Engineering training) > i3 (Radio intercepts III) > a2 (Grenadier school) > d5 (Fibre-optic FPV) > a6 (Robotic platforms) > d2 (Improvised FPV) > a4 (Field medicine) > d1 (Bomber) > d3 (EW station) > i7 (Mortar ammo); 1 trench on the flank; 1 hedgehog on the flank; 3 trench on the front (centre); upgrades Machine gunner, Fibre-optic FPV operator, ATGM team (Stugna type) first; keeps 0 money back; upgrades before refills

  L7: slots Marksman, Grenadier (RPG), Recon drone, Mortar crew, ATGM team (Stugna type); buys a4 (Field medicine) > a6 (Robotic platforms) > i5 (Auto-call) > i6 (Sniper) > a7 (Engineering training) > i8 (Mortar crew) > a8 (Prepared positions) > d7 (Recon optics 1) > i3 (Radio intercepts III); 2 hedgehog on the front (centre); 5 barbed wire on the flank; 3 hedgehog on the flank; upgrades Sniper, Marksman first; keeps 0 money back; upgrades before refills

  L8: slots Mortar crew, Recon drone, Grenadier (RPG), ATGM team (Stugna type), Rifle squad, MANPADS team (Igla type), Bomber drone operator (Mavic type), Marksman, Fibre-optic FPV operator, Air defence gun; buys a2 (Grenadier school) > d6 (Recon slot) > a6 (Robotic platforms) > a4 (Field medicine) > i2 (Next wave composition) > d8 (Recon optics 2) > i6 (Sniper) > d1 (Bomber) > d3 (EW station) > d7 (Recon optics 1) > a7 (Engineering training); 3 barbed wire on the front (centre); 2 hedgehog on the front (centre); 3 barbed wire on the flank; upgrades ATGM team (Stugna type), Fibre-optic FPV operator first; keeps 100 money back; refills before upgrades


What changed vs the previous best:

  L1: dropped MANPADS team (Igla type), EW station, ATGM team (Stugna type), Grenadier (RPG); took Machine-gun UGV, Machine-gun UGV; plan: removed i2; upgrade order now Machine gunner, FPV drone operator, MANPADS team (Igla type), Marksman; now upgrades first

  L2: dropped EW station, Marksman, Fibre-optic FPV operator, FPV drone operator, Machine-gun UGV, Air defence gun; plan: added d5 (Fibre-optic FPV), d2 (Improvised FPV), i7 (Mortar ammo), a2 (Grenadier school), d7 (Recon optics 1), a8 (Prepared positions); removed i5, d6, i3; structures now 5 wire@K; 2 wire@K; 3 trench@K; upgrade order now Machine gunner, Sniper, Fibre-optic FPV operator, ATGM team (Stugna type), FPV drone operator, MANPADS team (Igla type), Marksman; now upgrades first; reserve 50 -> 0

  L3: dropped Anti-tank missile team, Sniper; took Machine gunner, ATGM team (Stugna type), Mortar crew; plan: added i6 (Sniper), a7 (Engineering training), a4 (Field medicine); removed d6, d1; structures now none; upgrade order now ATGM team (Stugna type), Marksman; now refills first; reserve 50 -> 300

  L4: dropped Recon drone, Bomber drone operator (Mavic type); took Sniper, Grenade-launcher UGV; plan: added d6 (Recon slot), a7 (Engineering training); removed a3, a1, a2, i2, d5, d7, i4, a6; structures now none; upgrade order now Machine gunner, Sniper, ATGM team (Stugna type), Fibre-optic FPV operator; now upgrades first

  L5: dropped Bomber drone operator (Mavic type), Machine-gun UGV, Air defence gun, Machine gunner; took Marksman, Sniper, ATGM team (Stugna type), FPV drone operator; plan: added i7 (Mortar ammo), d3 (EW station), a7 (Engineering training), i5 (Auto-call), d6 (Recon slot), i4 (Howitzer call), d1 (Bomber); removed d7, d2, d5, i8, d8, a2; structures now 2 wire@F; 1 trench@K; 3 trench@F; upgrade order now Sniper, Marksman; now upgrades first; reserve 200 -> 0

  L6: dropped Marksman, ATGM team (Stugna type); took Mortar crew, Grenade-launcher UGV, Machine-gun UGV, Machine gunner; plan: added a1 (Rifleman II), i2 (Next wave composition), a7 (Engineering training), a2 (Grenadier school), d2 (Improvised FPV), a4 (Field medicine), i7 (Mortar ammo); removed d8; structures now 1 trench@K; 1 hedgehog@K; 3 trench@F; upgrade order now Machine gunner, Fibre-optic FPV operator, ATGM team (Stugna type); now upgrades first

  L7: dropped EW station; took Marksman, Recon drone, Mortar crew; plan: added a6 (Robotic platforms), a8 (Prepared positions), i3 (Radio intercepts III); removed d3, d4, d1, a2, d5, i4, a5, d2; structures now 2 hedgehog@F; 5 wire@K; 3 hedgehog@K; upgrade order now Sniper, Marksman; now upgrades first; reserve 50 -> 0

  L8: dropped EW station; took Mortar crew, ATGM team (Stugna type), Bomber drone operator (Mavic type), Air defence gun; plan: added a6 (Robotic platforms), a4 (Field medicine), d8 (Recon optics 2), d3 (EW station), a7 (Engineering training); removed a5, i7, d5, d2, a3, i4, a1; structures now 3 wire@F; 2 hedgehog@F; 3 wire@K; upgrade order now ATGM team (Stugna type), Fibre-optic FPV operator; now refills first; reserve 0 -> 100


## Generation 17 — best mean last wave 23.06 (top 5: 23.06, 23.06, 22.94, 22.81, 22.56)


Best strategy (g00):

  L1: slots Machine-gun UGV, Machine-gun UGV, Recon drone, Rifle squad; buys d7 (Recon optics 1) > d6 (Recon slot) > a5 (Machine gunner) > a7 (Engineering training) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); no structures; upgrades Machine gunner, FPV drone operator, MANPADS team (Igla type), Marksman first; keeps 0 money back; upgrades before refills

  L2: slots Recon drone, Grenadier (RPG), Rifle squad; buys d5 (Fibre-optic FPV) > d8 (Recon optics 2) > d2 (Improvised FPV) > a1 (Rifleman II) > i7 (Mortar ammo) > a6 (Robotic platforms) > a2 (Grenadier school) > d7 (Recon optics 1) > a8 (Prepared positions) > i6 (Sniper) > d1 (Bomber) > a3 (Fire discipline); 5 barbed wire on the flank; 2 barbed wire on the flank; 3 trench on the flank; upgrades Machine gunner, Sniper, Fibre-optic FPV operator, ATGM team (Stugna type), FPV drone operator, MANPADS team (Igla type), Marksman first; keeps 0 money back; upgrades before refills

  L3: slots Machine gunner, ATGM team (Stugna type), Rifle squad, Mortar crew, Recon drone, Grenadier (RPG); buys a8 (Prepared positions) > a1 (Rifleman II) > i6 (Sniper) > a7 (Engineering training) > a4 (Field medicine) > d7 (Recon optics 1) > a3 (Fire discipline); no structures; upgrades ATGM team (Stugna type), Marksman first; keeps 300 money back; refills before upgrades

  L4: slots Sniper, Rifle squad, Grenade-launcher UGV, Grenadier (RPG); buys i3 (Radio intercepts III) > d2 (Improvised FPV) > d6 (Recon slot) > a8 (Prepared positions) > a7 (Engineering training); no structures; upgrades Machine gunner, Sniper, ATGM team (Stugna type), Fibre-optic FPV operator first; keeps 0 money back; upgrades before refills

  L5: slots Rifle squad, Marksman, Grenadier (RPG), Recon drone, Sniper, Mortar crew, ATGM team (Stugna type), FPV drone operator; buys i7 (Mortar ammo) > d3 (EW station) > a7 (Engineering training) > i5 (Auto-call) > d6 (Recon slot) > i4 (Howitzer call) > d1 (Bomber); 2 barbed wire on the front (centre); 1 trench on the flank; 3 trench on the front (centre); upgrades Sniper, Marksman first; keeps 0 money back; upgrades before refills

  L6: slots Rifle squad, Recon drone, Mortar crew, Grenade-launcher UGV, Grenadier (RPG), Machine-gun UGV, Machine gunner; buys a1 (Rifleman II) > i2 (Next wave composition) > a7 (Engineering training) > i3 (Radio intercepts III) > a2 (Grenadier school) > d5 (Fibre-optic FPV) > a6 (Robotic platforms) > d2 (Improvised FPV) > a4 (Field medicine) > d1 (Bomber) > d3 (EW station) > i7 (Mortar ammo); 1 trench on the flank; 1 hedgehog on the flank; 3 trench on the front (centre); upgrades Machine gunner, Fibre-optic FPV operator, ATGM team (Stugna type) first; keeps 0 money back; upgrades before refills

  L7: slots Marksman, Grenadier (RPG), Recon drone, Mortar crew, ATGM team (Stugna type); buys a4 (Field medicine) > a6 (Robotic platforms) > i5 (Auto-call) > i6 (Sniper) > a7 (Engineering training) > i8 (Mortar crew) > a8 (Prepared positions) > d7 (Recon optics 1) > i3 (Radio intercepts III); 2 hedgehog on the front (centre); 5 barbed wire on the flank; 3 hedgehog on the flank; upgrades Sniper, Marksman first; keeps 0 money back; upgrades before refills

  L8: slots Mortar crew, Recon drone, Grenadier (RPG), ATGM team (Stugna type), Rifle squad, MANPADS team (Igla type), Bomber drone operator (Mavic type), Marksman, Fibre-optic FPV operator, Air defence gun; buys a2 (Grenadier school) > d6 (Recon slot) > a6 (Robotic platforms) > a4 (Field medicine) > i2 (Next wave composition) > d8 (Recon optics 2) > i6 (Sniper) > d1 (Bomber) > d3 (EW station) > d7 (Recon optics 1) > a7 (Engineering training); 3 barbed wire on the front (centre); 2 hedgehog on the front (centre); 3 barbed wire on the flank; upgrades ATGM team (Stugna type), Fibre-optic FPV operator first; keeps 100 money back; refills before upgrades


(best unchanged vs the previous generation)


## Generation 18 — best mean last wave 22.44 (top 5: 22.44, 22.06, 22.06, 21.94, 21.94)


Best strategy (g03):

  L1: slots Rifle squad, MANPADS team (Igla type), Recon drone, Fibre-optic FPV operator, Grenade-launcher UGV; buys a8 (Prepared positions) > d5 (Fibre-optic FPV) > a3 (Fire discipline) > i5 (Auto-call) > i3 (Radio intercepts III) > d8 (Recon optics 2) > a4 (Field medicine) > a2 (Grenadier school) > i4 (Howitzer call) > i7 (Mortar ammo); no structures; upgrades Machine gunner, FPV drone operator, Fibre-optic FPV operator, MANPADS team (Igla type), Marksman, Sniper first; keeps 0 money back; upgrades before refills

  L2: slots Mortar crew, Grenadier (RPG), Rifle squad, Recon drone, ATGM team (Stugna type), Fibre-optic FPV operator, Machine-gun UGV; buys d8 (Recon optics 2) > a8 (Prepared positions) > a6 (Robotic platforms) > a1 (Rifleman II) > i6 (Sniper) > d2 (Improvised FPV) > i7 (Mortar ammo) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > i5 (Auto-call) > d1 (Bomber) > a2 (Grenadier school) > a3 (Fire discipline); 3 barbed wire on the flank; 1 barbed wire on the flank; 3 trench on the flank; upgrades ATGM team (Stugna type), Fibre-optic FPV operator, Sniper, Machine gunner, MANPADS team (Igla type), Marksman, FPV drone operator first; keeps 0 money back; refills before upgrades

  L3: slots Rifle squad, Grenadier (RPG); buys a1 (Rifleman II) > d7 (Recon optics 1) > a8 (Prepared positions) > a4 (Field medicine) > a3 (Fire discipline) > i6 (Sniper) > a7 (Engineering training); 1 barbed wire on the flank; 1 barbed wire on the flank; upgrades Marksman first; keeps 100 money back; upgrades before refills

  L4: slots Rifle squad, Grenade-launcher UGV, Recon drone, Grenadier (RPG); buys i4 (Howitzer call) > d7 (Recon optics 1) > i6 (Sniper) > a4 (Field medicine) > a6 (Robotic platforms) > a3 (Fire discipline) > i3 (Radio intercepts III); no structures; upgrades Machine gunner, Sniper, Fibre-optic FPV operator, Marksman, ATGM team (Stugna type) first; keeps 50 money back; upgrades before refills

  L5: slots Rifle squad, Grenadier (RPG), Recon drone, Sniper, Air defence gun, Mortar crew, Fibre-optic FPV operator, ATGM team (Stugna type), FPV drone operator; buys a2 (Grenadier school) > i7 (Mortar ammo) > d3 (EW station) > i4 (Howitzer call) > a7 (Engineering training) > d6 (Recon slot) > i3 (Radio intercepts III) > d7 (Recon optics 1) > i5 (Auto-call) > i2 (Next wave composition) > d1 (Bomber) > i6 (Sniper); 2 barbed wire on the flank; 2 trench on the flank; 2 trench on the flank; 1 hedgehog on the front (centre); upgrades Sniper, ATGM team (Stugna type) first; keeps 0 money back; upgrades before refills

  L6: slots Rifle squad, Recon drone, Bomber drone operator (Mavic type), Mortar crew, Grenadier (RPG), Machine-gun UGV, Machine gunner; buys a4 (Field medicine) > a7 (Engineering training) > d2 (Improvised FPV) > i2 (Next wave composition) > d1 (Bomber) > d3 (EW station) > a1 (Rifleman II) > a6 (Robotic platforms) > a2 (Grenadier school) > i7 (Mortar ammo) > d5 (Fibre-optic FPV); 2 trench on the flank; 3 trench on the front (centre); upgrades ATGM team (Stugna type), Fibre-optic FPV operator, Machine gunner first; keeps 50 money back; refills before upgrades

  L7: slots Sniper, Recon drone, Mortar crew; buys i8 (Mortar crew) > i4 (Howitzer call) > i5 (Auto-call) > a7 (Engineering training) > a4 (Field medicine) > i3 (Radio intercepts III) > a6 (Robotic platforms) > d7 (Recon optics 1) > a8 (Prepared positions); 2 hedgehog on the front (centre); 4 barbed wire on the flank; 3 hedgehog on the flank; upgrades Sniper first; keeps 50 money back; refills before upgrades

  L8: slots EW station, Mortar crew, Recon drone, Grenadier (RPG), ATGM team (Stugna type), MANPADS team (Igla type), Marksman, Fibre-optic FPV operator; buys a4 (Field medicine) > a7 (Engineering training) > d3 (EW station) > i2 (Next wave composition) > d1 (Bomber) > d8 (Recon optics 2) > d6 (Recon slot) > a2 (Grenadier school) > i6 (Sniper) > d7 (Recon optics 1) > a6 (Robotic platforms); 3 barbed wire on the flank; 2 hedgehog on the front (centre); 3 barbed wire on the flank; upgrades ATGM team (Stugna type), Fibre-optic FPV operator, Marksman first; keeps 100 money back; refills before upgrades


What changed vs the previous best:

  L1: dropped Machine-gun UGV, Machine-gun UGV; took MANPADS team (Igla type), Fibre-optic FPV operator, Grenade-launcher UGV; plan: added a8 (Prepared positions), a3 (Fire discipline), i5 (Auto-call), i3 (Radio intercepts III), d8 (Recon optics 2), a4 (Field medicine), a2 (Grenadier school), i4 (Howitzer call), i7 (Mortar ammo); removed d7, d6, a5, a7, d3, a1; upgrade order now Machine gunner, FPV drone operator, Fibre-optic FPV operator, MANPADS team (Igla type), Marksman, Sniper

  L2: took Mortar crew, ATGM team (Stugna type), Fibre-optic FPV operator, Machine-gun UGV; plan: added i5 (Auto-call); structures now 3 wire@K; 1 wire@K; 3 trench@K; upgrade order now ATGM team (Stugna type), Fibre-optic FPV operator, Sniper, Machine gunner, MANPADS team (Igla type), Marksman, FPV drone operator; now refills first

  L3: dropped Machine gunner, ATGM team (Stugna type), Mortar crew, Recon drone; plan: reordered (now a1 > d7 > a8 > a4 > a3 > i6)...; structures now 1 wire@K; 1 wire@K; upgrade order now Marksman; now upgrades first; reserve 300 -> 100

  L4: dropped Sniper; took Recon drone; plan: added i4 (Howitzer call), d7 (Recon optics 1), i6 (Sniper), a4 (Field medicine), a6 (Robotic platforms), a3 (Fire discipline); removed d2, d6, a8, a7; upgrade order now Machine gunner, Sniper, Fibre-optic FPV operator, Marksman, ATGM team (Stugna type); reserve 0 -> 50

  L5: dropped Marksman; took Air defence gun, Fibre-optic FPV operator; plan: added a2 (Grenadier school), i3 (Radio intercepts III), d7 (Recon optics 1), i2 (Next wave composition), i6 (Sniper); structures now 2 wire@K; 2 trench@K; 2 trench@K; 1 hedgehog@F; upgrade order now Sniper, ATGM team (Stugna type)

  L6: dropped Grenade-launcher UGV; took Bomber drone operator (Mavic type); plan: removed i3; structures now 2 trench@K; 3 trench@F; upgrade order now ATGM team (Stugna type), Fibre-optic FPV operator, Machine gunner; now refills first; reserve 0 -> 50

  L7: dropped Marksman, Grenadier (RPG), ATGM team (Stugna type); took Sniper; plan: added i4 (Howitzer call); removed i6; structures now 2 hedgehog@F; 4 wire@K; 3 hedgehog@K; upgrade order now Sniper; now refills first; reserve 0 -> 50

  L8: dropped Rifle squad, Bomber drone operator (Mavic type), Air defence gun; took EW station; plan: reordered (now a4 > a7 > d3 > i2 > d1 > d8)...; structures now 3 wire@K; 2 hedgehog@F; 3 wire@K; upgrade order now ATGM team (Stugna type), Fibre-optic FPV operator, Marksman


## Generation 19 — best mean last wave 22.31 (top 5: 22.31, 22.31, 22.12, 22.06, 22.06)


Best strategy (g01):

  L1: slots Machine-gun UGV, Machine-gun UGV, Recon drone, Rifle squad; buys d7 (Recon optics 1) > d6 (Recon slot) > a5 (Machine gunner) > a7 (Engineering training) > d5 (Fibre-optic FPV) > d3 (EW station) > a1 (Rifleman II); no structures; upgrades Machine gunner, FPV drone operator, MANPADS team (Igla type), Marksman first; keeps 0 money back; upgrades before refills

  L2: slots Recon drone, Grenadier (RPG), Rifle squad; buys d5 (Fibre-optic FPV) > d8 (Recon optics 2) > d2 (Improvised FPV) > a1 (Rifleman II) > i7 (Mortar ammo) > a6 (Robotic platforms) > a2 (Grenadier school) > d7 (Recon optics 1) > a8 (Prepared positions) > i6 (Sniper) > d1 (Bomber) > a3 (Fire discipline); 5 barbed wire on the flank; 2 barbed wire on the flank; 3 trench on the flank; upgrades Machine gunner, Sniper, Fibre-optic FPV operator, ATGM team (Stugna type), FPV drone operator, MANPADS team (Igla type), Marksman first; keeps 0 money back; upgrades before refills

  L3: slots Machine gunner, ATGM team (Stugna type), Rifle squad, Mortar crew, Recon drone, Grenadier (RPG); buys a8 (Prepared positions) > a1 (Rifleman II) > i6 (Sniper) > a7 (Engineering training) > a4 (Field medicine) > d7 (Recon optics 1) > a3 (Fire discipline); no structures; upgrades ATGM team (Stugna type), Marksman first; keeps 300 money back; refills before upgrades

  L4: slots Sniper, Rifle squad, Grenade-launcher UGV, Grenadier (RPG); buys i3 (Radio intercepts III) > d2 (Improvised FPV) > d6 (Recon slot) > a8 (Prepared positions) > a7 (Engineering training); no structures; upgrades Machine gunner, Sniper, ATGM team (Stugna type), Fibre-optic FPV operator first; keeps 0 money back; upgrades before refills

  L5: slots Rifle squad, Marksman, Grenadier (RPG), Recon drone, Sniper, Mortar crew, ATGM team (Stugna type), FPV drone operator; buys i7 (Mortar ammo) > d3 (EW station) > a7 (Engineering training) > i5 (Auto-call) > d6 (Recon slot) > i4 (Howitzer call) > d1 (Bomber); 2 barbed wire on the front (centre); 1 trench on the flank; 3 trench on the front (centre); upgrades Sniper, Marksman first; keeps 0 money back; upgrades before refills

  L6: slots Rifle squad, Recon drone, Mortar crew, Grenade-launcher UGV, Grenadier (RPG), Machine-gun UGV, Machine gunner; buys a1 (Rifleman II) > i2 (Next wave composition) > a7 (Engineering training) > i3 (Radio intercepts III) > a2 (Grenadier school) > d5 (Fibre-optic FPV) > a6 (Robotic platforms) > d2 (Improvised FPV) > a4 (Field medicine) > d1 (Bomber) > d3 (EW station) > i7 (Mortar ammo); 1 trench on the flank; 1 hedgehog on the flank; 3 trench on the front (centre); upgrades Machine gunner, Fibre-optic FPV operator, ATGM team (Stugna type) first; keeps 0 money back; upgrades before refills

  L7: slots Marksman, Grenadier (RPG), Recon drone, Mortar crew, ATGM team (Stugna type); buys a4 (Field medicine) > a6 (Robotic platforms) > i5 (Auto-call) > i6 (Sniper) > a7 (Engineering training) > i8 (Mortar crew) > a8 (Prepared positions) > d7 (Recon optics 1) > i3 (Radio intercepts III); 2 hedgehog on the front (centre); 5 barbed wire on the flank; 3 hedgehog on the flank; upgrades Sniper, Marksman first; keeps 0 money back; upgrades before refills

  L8: slots Mortar crew, Recon drone, Grenadier (RPG), ATGM team (Stugna type), Rifle squad, MANPADS team (Igla type), Bomber drone operator (Mavic type), Marksman, Fibre-optic FPV operator, Air defence gun; buys a2 (Grenadier school) > d6 (Recon slot) > a6 (Robotic platforms) > a4 (Field medicine) > i2 (Next wave composition) > d8 (Recon optics 2) > i6 (Sniper) > d1 (Bomber) > d3 (EW station) > d7 (Recon optics 1) > a7 (Engineering training); 3 barbed wire on the front (centre); 2 hedgehog on the front (centre); 3 barbed wire on the flank; upgrades ATGM team (Stugna type), Fibre-optic FPV operator first; keeps 100 money back; refills before upgrades


What changed vs the previous best:

  L1: dropped MANPADS team (Igla type), Fibre-optic FPV operator, Grenade-launcher UGV; took Machine-gun UGV, Machine-gun UGV; plan: added d7 (Recon optics 1), d6 (Recon slot), a5 (Machine gunner), a7 (Engineering training), d3 (EW station), a1 (Rifleman II); removed a8, a3, i5, i3, d8, a4, a2, i4, i7; upgrade order now Machine gunner, FPV drone operator, MANPADS team (Igla type), Marksman

  L2: dropped Mortar crew, ATGM team (Stugna type), Fibre-optic FPV operator, Machine-gun UGV; plan: removed i5; structures now 5 wire@K; 2 wire@K; 3 trench@K; upgrade order now Machine gunner, Sniper, Fibre-optic FPV operator, ATGM team (Stugna type), FPV drone operator, MANPADS team (Igla type), Marksman; now upgrades first

  L3: took Machine gunner, ATGM team (Stugna type), Mortar crew, Recon drone; plan: reordered (now a8 > a1 > i6 > a7 > a4 > d7)...; structures now none; upgrade order now ATGM team (Stugna type), Marksman; now refills first; reserve 100 -> 300

  L4: dropped Recon drone; took Sniper; plan: added d2 (Improvised FPV), d6 (Recon slot), a8 (Prepared positions), a7 (Engineering training); removed i4, d7, i6, a4, a6, a3; upgrade order now Machine gunner, Sniper, ATGM team (Stugna type), Fibre-optic FPV operator; reserve 50 -> 0

  L5: dropped Air defence gun, Fibre-optic FPV operator; took Marksman; plan: removed a2, i3, d7, i2, i6; structures now 2 wire@F; 1 trench@K; 3 trench@F; upgrade order now Sniper, Marksman

  L6: dropped Bomber drone operator (Mavic type); took Grenade-launcher UGV; plan: added i3 (Radio intercepts III); structures now 1 trench@K; 1 hedgehog@K; 3 trench@F; upgrade order now Machine gunner, Fibre-optic FPV operator, ATGM team (Stugna type); now upgrades first; reserve 50 -> 0

  L7: dropped Sniper; took Marksman, Grenadier (RPG), ATGM team (Stugna type); plan: added i6 (Sniper); removed i4; structures now 2 hedgehog@F; 5 wire@K; 3 hedgehog@K; upgrade order now Sniper, Marksman; now upgrades first; reserve 50 -> 0

  L8: dropped EW station; took Rifle squad, Bomber drone operator (Mavic type), Air defence gun; plan: reordered (now a2 > d6 > a6 > a4 > i2 > d8)...; structures now 3 wire@F; 2 hedgehog@F; 3 wire@K; upgrade order now ATGM team (Stugna type), Fibre-optic FPV operator


## Generation 20 — mean last wave of the best: 22.50 (top 5: 22.50, 22.00, 21.75, 21.43, 21.43), 7044s

Best strategy (genome g11):

  L1: slots Sniper, Rifle squad, MANPADS team (Igla type), Recon drone, Fibre-optic FPV operator, Grenade-launcher UGV; buys a8 (Prepared positions) > d5 (Fibre-optic FPV) > a3 (Fire discipline) > i5 (Auto-call) > i3 (Radio intercepts III) > d8 (Recon optics 2) > a4 (Field medicine) > a2 (Grenadier school) > i4 (Howitzer call) > i7 (Mortar ammo); 1 barbed wire on the front (centre); upgrades MANPADS team (Igla type), FPV drone operator, Machine gunner, Marksman, Fibre-optic FPV operator first; keeps 0 money back; upgrades before refills
  L2: slots Fibre-optic FPV operator, Grenadier (RPG), Rifle squad; buys d8 (Recon optics 2) > a8 (Prepared positions) > a6 (Robotic platforms) > a1 (Rifleman II) > i4 (Howitzer call) > d1 (Bomber) > d2 (Improvised FPV) > i7 (Mortar ammo) > d7 (Recon optics 1) > d5 (Fibre-optic FPV) > i6 (Sniper) > a2 (Grenadier school) > a3 (Fire discipline); 5 barbed wire on the flank; 2 barbed wire on the flank; 1 barbed wire on the front (centre); upgrades Marksman, Machine gunner, ATGM team (Stugna type), Fibre-optic FPV operator, Sniper, FPV drone operator, MANPADS team (Igla type) first; keeps 0 money back; refills before upgrades
  L3: slots Recon drone, Rifle squad, Grenadier (RPG); buys i6 (Sniper) > a1 (Rifleman II) > a3 (Fire discipline) > a8 (Prepared positions) > a7 (Engineering training) > a4 (Field medicine) > d7 (Recon optics 1); 1 barbed wire on the flank; 1 barbed wire on the flank; upgrades ATGM team (Stugna type), Marksman first; keeps 100 money back; upgrades before refills
  L4: slots Rifle squad, Grenade-launcher UGV, Recon drone, Air defence gun, Grenadier (RPG); buys i4 (Howitzer call) > d7 (Recon optics 1) > i6 (Sniper) > a4 (Field medicine) > a6 (Robotic platforms) > a3 (Fire discipline) > i3 (Radio intercepts III); no structures; upgrades Sniper, Fibre-optic FPV operator, Marksman, ATGM team (Stugna type) first; keeps 50 money back; upgrades before refills
  L5: slots Grenadier (RPG), Recon drone, Sniper, Air defence gun, Mortar crew, Fibre-optic FPV operator, ATGM team (Stugna type), FPV drone operator; buys a2 (Grenadier school) > i7 (Mortar ammo) > d3 (EW station) > i4 (Howitzer call) > a7 (Engineering training) > d6 (Recon slot) > i3 (Radio intercepts III) > d7 (Recon optics 1) > i5 (Auto-call) > i2 (Next wave composition) > d1 (Bomber) > i6 (Sniper); 2 barbed wire on the flank; 1 trench on the flank; 2 trench on the flank; 1 hedgehog on the front (centre); upgrades Sniper, ATGM team (Stugna type) first; keeps 0 money back; upgrades before refills
  L6: slots Rifle squad, Recon drone, Bomber drone operator (Mavic type), Mortar crew, Grenadier (RPG), Machine-gun UGV, Machine gunner; buys a1 (Rifleman II) > i2 (Next wave composition) > a7 (Engineering training) > i3 (Radio intercepts III) > a2 (Grenadier school) > d5 (Fibre-optic FPV) > i5 (Auto-call) > a6 (Robotic platforms) > d2 (Improvised FPV) > a4 (Field medicine) > d1 (Bomber) > d3 (EW station) > i7 (Mortar ammo); 1 trench on the flank; 2 hedgehog on the flank; 2 trench on the front (centre); upgrades Machine gunner, ATGM team (Stugna type) first; keeps 50 money back; upgrades before refills
  L7: slots Sniper, Marksman, Grenadier (RPG), Recon drone, Mortar crew, ATGM team (Stugna type); buys i8 (Mortar crew) > i4 (Howitzer call) > i5 (Auto-call) > a7 (Engineering training) > a4 (Field medicine) > i3 (Radio intercepts III) > a6 (Robotic platforms) > d7 (Recon optics 1) > a8 (Prepared positions); 2 hedgehog on the front (centre); 5 barbed wire on the flank; 3 hedgehog on the flank; upgrades Sniper first; keeps 0 money back; upgrades before refills
  L8: slots EW station, Mortar crew, Recon drone, Grenadier (RPG), ATGM team (Stugna type), MANPADS team (Igla type), Marksman, Fibre-optic FPV operator; buys a2 (Grenadier school) > d6 (Recon slot) > i6 (Sniper) > a7 (Engineering training) > a4 (Field medicine) > d8 (Recon optics 2) > a6 (Robotic platforms) > d7 (Recon optics 1) > d1 (Bomber) > i2 (Next wave composition) > d3 (EW station); 3 barbed wire on the front (centre); 1 hedgehog on the front (centre); 3 barbed wire on the flank; upgrades ATGM team (Stugna type), Fibre-optic FPV operator, Marksman first; keeps 0 money back; upgrades before refills

What changed vs the previous best:

  L1: dropped Machine-gun UGV, Machine-gun UGV; took Sniper, MANPADS team (Igla type), Fibre-optic FPV operator, Grenade-launcher UGV; plan: added a8 (Prepared positions), a3 (Fire discipline), i5 (Auto-call), i3 (Radio intercepts III), d8 (Recon optics 2), a4 (Field medicine), a2 (Grenadier school), i4 (Howitzer call), i7 (Mortar ammo); removed d7, d6, a5, a7, d3, a1; structures now 1 wire@F; upgrade order now MANPADS team (Igla type), FPV drone operator, Machine gunner, Marksman, Fibre-optic FPV operator
  L2: dropped Recon drone; took Fibre-optic FPV operator; plan: added i4 (Howitzer call); structures now 5 wire@K; 2 wire@K; 1 wire@F; upgrade order now Marksman, Machine gunner, ATGM team (Stugna type), Fibre-optic FPV operator, Sniper, FPV drone operator, MANPADS team (Igla type); now refills first
  L3: dropped Machine gunner, ATGM team (Stugna type), Mortar crew; plan: reordered (now i6 > a1 > a3 > a8 > a7 > a4)...; structures now 1 wire@K; 1 wire@K; now upgrades first; reserve 300 -> 100
  L4: dropped Sniper; took Recon drone, Air defence gun; plan: added i4 (Howitzer call), d7 (Recon optics 1), i6 (Sniper), a4 (Field medicine), a6 (Robotic platforms), a3 (Fire discipline); removed d2, d6, a8, a7; upgrade order now Sniper, Fibre-optic FPV operator, Marksman, ATGM team (Stugna type); reserve 0 -> 50
  L5: dropped Rifle squad, Marksman; took Air defence gun, Fibre-optic FPV operator; plan: added a2 (Grenadier school), i3 (Radio intercepts III), d7 (Recon optics 1), i2 (Next wave composition), i6 (Sniper); structures now 2 wire@K; 1 trench@K; 2 trench@K; 1 hedgehog@F; upgrade order now Sniper, ATGM team (Stugna type)
  L6: dropped Grenade-launcher UGV; took Bomber drone operator (Mavic type); plan: added i5 (Auto-call); structures now 1 trench@K; 2 hedgehog@K; 2 trench@F; upgrade order now Machine gunner, ATGM team (Stugna type); reserve 0 -> 50
  L7: took Sniper; plan: added i4 (Howitzer call); removed i6; upgrade order now Sniper
  L8: dropped Rifle squad, Bomber drone operator (Mavic type), Air defence gun; took EW station; plan: reordered (now a2 > d6 > i6 > a7 > a4 > d8)...; structures now 3 wire@F; 1 hedgehog@F; 3 wire@K; upgrade order now ATGM team (Stugna type), Fibre-optic FPV operator, Marksman; now upgrades first; reserve 100 -> 0
# Learning log — issue #180 self-learning bot

Evolutionary search: population 48, 16 seeds per genome per generation (fresh seeds every generation), elite 4 kept, target 40 waves on the 8 test levels of #178. Fitness = mean last wave held.
