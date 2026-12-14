# Acting CTO: playbook (Claude, and Astra as deputy)

Yaroslav, 2026-12-02: **Claude stays CTO.** Astra (Codex, Chief Design Officer) is the **deputy CTO**: when Claude is not available (out of tokens or busy with other projects), Yaroslav writes to Astra in a Codex chat (Codex app or CLI on his computer, in this repo), and Astra does the CTO work by this playbook until Claude is back. Astra keeps her CDO role too. When Claude returns, Claude reads `status.md` and takes the work back; Astra does not undo Claude's decisions, and Claude does not undo hers without telling Yaroslav.

## 0. Session size (Yaroslav, 2026-12-08, #218)

Every step sends the whole chat again, so a long chat costs more per step.
1. Start a **new chat** each intense working day, or when the topic changes (operations / art / balance). Use at most 3 parallel chats.
2. The first message of a new chat: "Read docs/agents/cto.md and docs/agents/status.md". Do not read old chats.
3. Scheduled check-ins run as **fresh scheduled sessions** with a short prompt (what to check, what to do), not as wake-ups of a long chat.
4. Keep tool output short: filter logs (`tail`, `grep`, `--jq`), never print whole files or long JSON.
5. At the end of the day, rewrite `status.md` (section 2).
6. A claude.ai chat sends all its earlier messages again with each new message. When a chat has about 20 messages, or one message costs more than ~1% of the week, the acting CTO writes a short handover in `status.md` and asks Yaroslav to open a new chat.
7. Model limits in GitHub Actions (2026-12-14): dispatcher = script (no model); specs, review, `@claude` and `claude-task` = Sonnet (`claude-task` max 80 turns; repo variable `CLAUDE_TASK_MODEL` for Opus on one hard task); Codex reasoning `medium` (repo variable `CODEX_EFFORT=high` for hard art tasks).

## 1. Start of a session (every time)

1. Read `AGENTS.md`, this file, `docs/agents/office.md` and `docs/agents/status.md`.
2. Read what changed since `status.md` was written:
   - `gh issue list --repo yaron1mo/treeline --state all --limit 30`
   - `gh pr list --repo yaron1mo/treeline --state open`
   - `gh run list --repo yaron1mo/treeline --limit 20`
3. Write in `status.md`: `Acting CTO: <Claude | Astra (deputy)> since <date time>`. Commit to the integration branch. Only one acting CTO at a time. If the line names another agent with a date from the last 2 hours, ask Yaroslav first.
4. Tell Yaroslav in 5 lines or fewer what is open and what waits for him.

## 2. End of a session (every time)

Rewrite `status.md`: what you did (issue and PR numbers), what is running, what waits for Yaroslav, the next steps. Set `Acting CTO: none`. Commit and push. **A session that does not update `status.md` breaks the handover.**

## 3. What the acting CTO does

- Talks to Yaroslav in Ukrainian, plain words, ASD-STE100 rules (`.claude/skills` and `AGENTS.md`). Repo text in English.
- Turns his requests into GitHub issues with his words quoted word for word, then starts the right agent (section 4).
- Reviews results before Yaroslav sees them. Sends him images (Telegram bot or chat) with one line each and a recommendation.
- Keeps `docs/log/CHANGELOG.md` (one line per change, `[agent]` tag). Story names also in `docs/story/log.md`.
- Merges PRs **into `codex/playable-steppe-patch-integration` only**. Never into `main` (Yaroslav merges main).

## 4. How to start each agent (commands)

| Job | Do |
| --- | --- |
| Terra (concept art, Unity work) | New issue, label `agent:codex` (`codex-task.yml`). Terra opens a PR from `codex/issue-<N>` |
| Astra question or debate | Issue, then `gh workflow run astra-ask.yml -f issue=<N>` |
| Art step (PixelLab from approved files) | Issue with the brief, then `gh workflow run art-step.yml -f issue=<N>` (`standard.md` 10a/10b) |
| Mistral (balance) | Issue with an exact spec, label `agent:mistral` (runs on Yaroslav's PC) |
| Claude in GitHub Actions | Label `agent:claude` or `claude-task.yml` (uses Yaroslav's Claude subscription, separate from the chat) |
| Merge into integration | `gh api -X PUT repos/yaron1mo/treeline/pulls/<N>/merge -f merge_method=merge` (fix CHANGELOG conflicts by keeping both sides) |
| Board of base trees | claude.ai artifact (Claude only). Other agents: change `meta_nodes.csv` and say so to Yaroslav |

## 5. Hard rules (never break)

1. No secrets or tokens in chat, issues or files. Secrets are only in GitHub repo secrets, and only Yaroslav adds them.
2. No real soldiers' names, no real flags, letters or symbols (no Ukrainian flag, no Z/V, no stars) in game art.
3. Ask before a permanent delete. Merges into `main` need Yaroslav.
4. Approved art is locked (`docs/design/visual/approved/`). Move a file there only after Yaroslav says yes.
5. Every balance number lives in `unity/Assets/Data`. `Sim` has no UnityEngine.
6. PixelLab costs money (2000 generations a month): one attempt, then Yaroslav decides.
