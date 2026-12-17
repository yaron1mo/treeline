# Research (R&D)

Owner: Claude (R&D role, from 2026-12-08). Readers: every agent before visual or tooling work.

Yaroslav sends references (mostly Instagram reels). R&D opens each one, writes what it shows, and decides what Treeline takes from it. This folder keeps those findings so that no agent depends on old chats.

## Files

| File | What |
| --- | --- |
| `art-references.md` | The research log: one entry per reference (`R-001`, `R-002`, ...), the founder wishlist (`W-1`, ...), status and tags |
| `README.md` | This index |

## How to find an entry

1. Search by tag: `rg "Tags:.*#fire" docs/research/`.
2. Search by entry: `graphify section "R-015"` or `rg "### R-015"`.
3. Founder wishes are at the top of `art-references.md` (section "Founder wishlist").

## Status values

| Status | Meaning |
| --- | --- |
| `take` | Use it |
| `test` | Try it first, then decide |
| `backlog` | Saved for later, not reviewed or not now |
| `skip` | Do not use |

## Tags

| Tag | Topic |
| --- | --- |
| `#wishlist` | Yaroslav said "I want this" |
| `#vfx` `#fire` `#explosions` | Effects |
| `#wind` `#trees` `#forest-belts` `#maps` | Map and nature |
| `#stacking` `#vehicles` `#voxel` `#3d` | Vehicle art pipeline |
| `#pixel-art` `#palette` `#pixel-grid` `#lighting` `#normal-maps` | Pixel look |
| `#ai-tools` `#ai-models` `#agents` `#mcp` | AI tools and models |
| `#workflow` `#prompts` `#review` | How agents work |
| `#open-source` `#paid` `#cheap` | Cost and licence |
| `#gameplay` `#physics` `#animation` `#algorithm` | Mechanics and code |
| `#ai` `#attackers` `#balance` `#cover` | Unit AI and balance testing |
| `#competitor` | Other games in or near the genre |

## Index

| Entry | Date | Topic | Main status | Tags |
| --- | --- | --- | --- | --- |
| R-001 | 2026-12-07 | SpriteForge: Claude draws pixel sprites | take (palette rules) | #pixel-art #palette #ai-tools #paid |
| R-002 | 2026-12-08 | pixelfx: 244 code-drawn pixel effects (MIT) | take (10 P1 effects) | #vfx #explosions #open-source #pipeline |
| R-003 | 2026-12-08 | Sonnet vs Opus for art tasks, test 1 | test | #ai-models #sonnet #opus #stacking #test |
| R-004 | 2026-12-08 | Town Brush: field and tree-line map look | take (map rules) | #maps #forest-belts #palette #reference |
| R-005 | 2026-12-08 | Sprite stacking detail gap | take (drawn views) | #stacking #vehicles #voxel |
| R-006 | 2026-12-08 | Prompt chain: one effect first, critic pass | take (workflow) | #workflow #prompts #physics #review |
| R-007 | 2026-12-09 | DOOM fire algorithm | test | #vfx #fire #algorithm #wind |
| R-008 | 2026-12-09 | Concept → AI views → 3D (ComfyUI) | test | #ai-tools #3d #stacking #maps #elevation |
| R-009 | 2026-12-09 | Meshy image to 3D | test (free plan only) | #ai-tools #3d #paid #stacking |
| R-010 | 2026-12-13 | Forma 3D engine for agents | backlog | #ai-tools #3d #open-source #mcp |
| R-011 | 2026-12-13 | MiniMax M3.1 Flash | backlog | #ai-models #agents #cheap |
| R-012 | 2026-12-13 | Astra 6.3 reel | skip | #ai-models #skip |
| R-013 | 2026-12-13 | Agent project map reel | skip | #agents #skip |
| R-014 | 2026-12-14 | Sprite Normals, Pixel Snapper | backlog / test | #lighting #normal-maps #open-source #pixel-grid |
| R-015 | 2026-12-14 | Spreading fire that burns trees down (W-1) | take (wish) | #fire #trees #forest-belts #wishlist #gameplay |
| R-016 | 2026-12-14 | Traveling wave: wind in pixel trees | take | #wind #trees #forest-belts #animation |
| R-017 | 2026-12-15 | xQc builds a game with AI agents: words → spec, video → animation | backlog | #workflow #animation #ai-models #prompts |
| R-018 | 2026-12-16 | Fruit fly brain for goblins (joke); bots for balance | skip (fly) / take (bots) | #ai #attackers #balance #gameplay #fire |
| R-019 | 2026-12-17 | FounderOS: desktop business OS for agents | skip / backlog (idea) | #agents #workflow #dashboard #open-source #paid |
| R-020 | 2026-12-17 | Defilade: solo-dev RTS, smart cover, #1 on Steam | test (cover/evacuation idea) | #competitor #gameplay #ai #attackers #animation #cover |
| R-021 | 2026-12-17 | Agent learns a domain visually (no content) | skip | #agents #prompts #skip |
| R-022 | 2026-12-17 | OpenArt MCP side-hustle ad | skip | #ai-tools #paid #skip |
| R-023 | 2026-12-17 | Free AI coder: Nemotron 3 Ultra + OpenCode | backlog | #ai-models #agents #cheap #free |

## Rules for new entries

1. Add the entry to `art-references.md` with the next `R-` number, a `Tags:` line, the source link, what it shows, and a table "Idea / Status / Note for Treeline".
2. Add one row to the index above.
3. Mark facts that R&D did not check as "not verified".
4. Add one line to `docs/log/CHANGELOG.md`.
