# Context protocol: one memory for every chat and agent

Yaroslav, 2026-12-14: "context must always be kept, wherever I write from" (Claude Code terminal, claude.ai chat, Codex, ChatGPT).
The repo is the memory. A chat is not. No agent reads old chats.

## 1. Where the context lives (read in this order, nothing else at start)

| File | What | Rule |
| --- | --- | --- |
| `docs/agents/status.md` | Now: open items, waiting for Yaroslav, running work | Overwrite at the end of a session |
| `docs/context/decisions.md` | Owner decisions in force | Append-only |
| `docs/context/inbox/` | Raw saves from chats that cannot write to the repo | Filed and deleted by the next agent with repo access |
| GitHub issues | Each task, with Yaroslav's words quoted | One issue per task |
| `docs/log/CHANGELOG.md` | What changed | One line per change |

Deep detail (design, balance, art) stays in `docs/design/`, `docs/balance/`, linked from those files. Read it only when the task needs it.

## 2. Start of any session (any tool)

Read `docs/agents/status.md` and `docs/context/decisions.md`. If `docs/context/inbox/` has files, file them first (section 4). Then work.

## 3. Save: when Yaroslav writes "збережи" / "save", at the end of a topic, and before a chat gets long

Sort everything new in the chat into four groups, and write only that, not the chat:

```
TREELINE SAVE — YYYY-MM-DD HH:MM — <tool: claude-code | claude-chat | codex | chatgpt>
DECISIONS: (owner decisions, his words where possible)
TASKS: (new work: who, what, done-when)
FACTS: (new info worth keeping: refs, numbers, links)
DROPPED: (ideas rejected or parked, one line why)
OPEN QUESTIONS: (only what Yaroslav must answer)
```

- **With repo access** (Claude Code, Codex, Claude chat with the computer link): put DECISIONS in `decisions.md`, TASKS as issues, FACTS in the right doc, DROPPED as a line in `decisions.md` (`dropped:`), OPEN QUESTIONS in `status.md`. Commit `context: save <date>` and push.
- **Without repo access** (ChatGPT chat, phone): print the block. Yaroslav pastes it into any tool with repo access, or into a new file `docs/context/inbox/<date>-<tool>.md`.

## 4. Filing the inbox

For each file in `docs/context/inbox/`: do section 3 (with repo access), then delete the file in the same commit.

## 5. Size rules

- A chat is for one topic. After a save, start a new chat with: "Read docs/context/README.md and docs/agents/status.md".
- Never paste whole files or logs into a chat; link the path.
- Code search: use the code graph (Graphify, `AGENTS.md` work rule 0), not full file reads. Decisions and status stay in the files above, not in the graph.
