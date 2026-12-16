# AGENTS.md — rules for every agent working in this repo

Read this file first. It applies to Claude, Codex, Mistral and any other agent. **Context protocol (every session, every tool): `docs/context/README.md` — start from `docs/agents/status.md` and `docs/context/decisions.md`, save with the TREELINE SAVE block, never rely on old chats.** The human owner is Yaroslav (analyst, not a developer): explain in plain words, keep changes small and reviewable.

## The game

**Treeline** — a mobile tower-defence game about defending against an invasion on open terrain in eastern Ukraine. Free-form terrain (no visible grid), attackers choose their own routes and learn where the defence is, with a delay. Realistic but low-detail "drone feed" look. Store builds use fictional names (Apple guideline 1.1.2). Monetisation: ads plus a $1 remove-ads purchase. Target: phones first (Android, then iOS). Web prototype is MVP-only.

**Game feel (Yaroslav, 2026-12-02):** a horde slasher on a serious war theme: tens to hundreds of zombie pigs, satisfying destructible kills, a juicy but serious and brutal look. Read `docs/design/vision.md`.

## Repo layout

| Path | What | Main owner |
| --- | --- | --- |
| `unity/` | Unity 6.3 LTS project (6000.3.28f1), Universal 2D | see below |
| `unity/Assets/Data` | Game content built from tables (CSV/JSON) | Claude |
| `unity/Assets/Scripts/Sim` | Pure C# simulation, **no UnityEngine** | Claude |
| `unity/Assets/Scripts/Game` | Bridge: runs Sim, owns game loop, scenes | Claude |
| `unity/Assets/Scripts/Analytics` | Event tracking | Claude |
| `unity/Assets/Scripts/Meta` | Everything outside the battle: campaign, endless mode, weekly challenges, commanders, progression, menus flow (created when work starts) | Codex |
| `unity/Assets/Scripts/Render` | Drawing terrain, units, effects | Codex |
| `unity/Assets/Scripts/UI`, `unity/Assets/UI` | Menus, HUD (UI Toolkit) | Codex |
| `unity/Assets/Art`, `unity/Assets/Audio` | Visuals, sound | Codex |
| `unity/Assets/Tests` | Tests | whoever changes the code |
| `rules/` | Current rules JSON (to become CSV tables in `unity/Assets/Data`) | Claude |
| `fields/`, `tools/` | Field files and helper scripts | Claude |
| `prototype-web/` | Web prototype — reference for algorithms, do not extend | frozen |
| `docs/` | Design notes and change logs | both |
| `docs/story/` | Story, setting, names, texts | Codex (Claude may edit, must log) |

**Who owns what (decided 2026-11-05, Yaroslav).** Claude: units and every in-game process (the battle: simulation, rules, balance, data tables for units and obstacles, analytics). Codex / ChatGPT: everything that is not the battle: story, maps and their content, game modes (campaign, endless, weekly challenges), commander selection and progression, menus, easter eggs and similar. Shared: the economy of progression and monetisation, decided with Yaroslav.

**Team roles (decided 2026-11-23, Yaroslav).**

| Who | Role | Does |
| --- | --- | --- |
| Yaroslav | CEO, founder, creative director | Vision, design decisions, approves targets, merges pull requests |
| Claude | CTO, co-founder | Architecture, `Sim` core, measuring tools, task specs for Mistral, code review, analysis, reports to Yaroslav |
| Codex / ChatGPT | Chief Design Officer | Visuals (`Render`, UI, art), works on its own |
| Mistral | Developer, works to specs from Claude | Large, repeated work: balance and wave loops. Rules: `docs/agents/mistral.md` |

**Notion (decided 2026-11-24).** Plan: Notion page "10 — Strategy & Roadmap". Work: the Tasks database (epics with subtasks, Milestone "Release 10.12").
1. When you start a task, set Status to "In progress".
2. After each step, add a comment to the task: date, what you did, the PR or run link.
3. When the task is done, set "Needs verification", put the link in Evidence and the date in Last checked.
4. If you are blocked, set "Blocked" and write the reason in a comment.
5. Only Yaroslav sets "Done". Do not make tasks for small steps; use comments.

Ownership is a default, not a wall. Either agent may edit anything, but **say so in the log** when touching the other's area.

**Deputy CTO (decided 2026-12-02, Yaroslav).** Claude stays CTO. When Claude is not available, Astra (Codex, CDO) is the deputy CTO and does the CTO work. Every acting CTO follows `docs/agents/cto.md` and starts and ends each session with `docs/agents/status.md`.

## The contract between layers

- `Sim` knows nothing about Unity, rendering or UI. It takes data and time steps, and exposes state and events.
- `Render` and `UI` read `Sim` state and listen to its events. They never change simulation values directly; they send commands (place defence, start wave).
- `Game` is the only place that connects the three.
- The meta layer (modes, commanders, progression) talks to `Sim` only through a run setup (field, wave list, mode, commander) and a run result. It never changes unit numbers; commanders and upgrades are data rows that point at unit and obstacle `id`s. Claude defines this interface; Codex fills it with content.
- Every number that affects balance lives in `unity/Assets/Data`, never hard-coded in scripts.
- Assembly definitions enforce this: `Treeline.Sim` has no Unity references; `Render`, `UI`, `Analytics` reference `Sim`/`Game` but not each other.

## Work rules

0. **Code search: use the code graph, not whole files** (Yaroslav, 2026-12-14, token cut). Before code work run `graphify update .` (about 10 s, no AI model, no tokens; if missing: `pip install graphifyy`). Then ask the graph: `graphify def NAME`, `graphify callers NAME`, `graphify callees NAME`, `graphify outline FILE`, `graphify affected NAME`, `graphify tests NAME`. Read only the lines it points to. Never read `graphify-out/graph.json` or `GRAPH_REPORT.md` whole. `graphify-out/` is not committed. **After you change code, run `graphify update .` again**, so the next question sees the new code. Claude Code also gets a hook from `.claude/settings.json` that points to the graph before Grep/Read.

1. **Branches**: `claude/<topic>`, `codex/<topic>` and `mistral/<topic>`. Never two agents on the same branch. A push to `mistral/**` starts the `Balance run` workflow. Merge to `main` through a pull request; Yaroslav approves.
2. **Logs are mandatory.** Every change that is more than a typo gets a dated line in `docs/log/CHANGELOG.md` (newest on top): `YYYY-MM-DD — [agent] area — what changed and why`. Story, names, texts and setting changes **also** go in `docs/story/log.md` with the old and new wording. Never rewrite old log entries; add new ones.
3. **Unity files**: commit every `.meta` file together with its asset. Never commit `Library/`, `Temp/`, `Logs/`, `UserSettings/`. Do not rename or move assets outside the Unity editor without moving the `.meta` too. Scenes and prefabs are text (YAML) — keep diffs small, and avoid two agents editing the same scene; prefer building content from data in code.
4. **Binaries** (png, wav, mp3, ttf…) go through Git LFS (see `.gitattributes`).
5. **Data first**: units, defences, armour and cover are rows in tables; special behaviour is a `behaviour` column mapped to code, not an `if` on a unit name.
6. **Mobile rules**: touch-only input, safe areas, readable at phone size, offline-capable assets, steady 60 fps on a mid-range phone, no per-frame allocations in `Sim`.
7. **Music and art**: only CC0 / CC-BY or explicit permission; keep licence notes in `docs/licenses/`.
8. **Tell the owner the truth about size and risk.** If something is unclear, ask Yaroslav one short question instead of guessing on anything that is hard to undo.
