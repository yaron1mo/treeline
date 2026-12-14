# Agent office: how the agents give work to each other

Written by Claude (CTO), 2026-11-26. Approved by Yaroslav (CEO).
Write all repo text in ASD-STE100 Simplified Technical English.

## 1. Principle

The agents do not call each other directly. They write on GitHub (issues, labels, pull requests, comments). GitHub Actions reads these events and starts the correct agent. All agents use Yaroslav's subscriptions. There is no API billing.

| Agent | Starts on | Runs on | Login |
| --- | --- | --- | --- |
| Claude (review) | A PR from `mistral/**` or `codex/**` opens or becomes ready | GitHub servers | Secret `CLAUDE_CODE_OAUTH_TOKEN` (Claude subscription) |
| Claude (any request) | `@claude` in an issue, a PR comment or a PR review | GitHub servers | Same |
| Mistral | Label `agent:mistral` on an issue | Yaroslav's Windows computer (self-hosted runner, label `mistral`, Windows PowerShell) | Yaroslav's Mistral login in Vibe CLI (no API key) |
| Designer (Sonnet) | Label `agent:design` on an issue | GitHub servers | Secret `CLAUDE_CODE_OAUTH_TOKEN`; rules `docs/agents/designer.md` |
| Codex | Label `agent:codex` on an issue | Yaroslav's Windows computer (second self-hosted runner, Windows PowerShell) | Yaroslav's ChatGPT login in Codex CLI (`codex login`, no API key) |
| Yaroslav | A comment with `@yaron1mo` (with the label `needs:yaroslav` or `ready-to-merge`) | GitHub Mobile, e-mail, the bell on github.com | — |

## 2. Labels

| Label | Meaning | Who sets it |
| --- | --- | --- |
| `queue:mistral`, `queue:codex` | The task is ready (full spec). It waits for a free agent | Claude (Opus) or Yaroslav |
| `agent:mistral`, `agent:codex` | Start the agent on this issue now. The workflow removes the label when the run ends | Dispatcher, Claude, Yaroslav |
| `agent:design` | Start the designer agent (Sonnet) on this issue | Claude, dispatcher, Yaroslav |
| `agent:claude` | This issue is for Claude | Anyone |
| `needs-spec` | The task has no full spec yet. Claude (Sonnet) writes it in the next dispatcher run (at most 2 per run) | Dispatcher, Yaroslav |
| `in-progress` | An agent works on this issue now | The workflow |
| `needs:yaroslav` | A design decision, missing information (story, art direction) or a stop. Agents do not continue. Telegram message | Any agent |
| `ready-to-merge` | Claude approved the PR. The auto-merge workflow merges it when the checks pass | Claude |

## 3. Review (Claude)

Do these steps for each review:

1. Read the PR, the diff and the task spec (`docs/agents/mistral.md` for Mistral; the linked issue for Codex).
2. Check the CI results of the PR (`gh pr checks`). Run `bash tools/tests/run_editmode.sh` when the PR changes code in `unity/Assets/Scripts`.
3. Count your earlier reviews on this PR. If there are 3 or more, add `needs:yaroslav`, write `@yaron1mo` and why, and stop.
4. Write one review comment: verdict (approve or changes), the findings, and what to do next.
5. If you ask for changes: write the changes as a numbered list. Add the label `agent:mistral` (or `agent:codex`) to the task issue, so that the agent starts on the changes.
6. If you approve: add `ready-to-merge` to the PR. The PR then merges by itself into `codex/playable-steppe-patch-integration` when the checks pass. Approve only when the work meets its spec and needs no design decision. Write a summary in 5 lines or fewer. Close the task issue. If the spec has a next task for this agent, open an issue for it with `queue:<agent>`.
7. If a design decision is necessary, add `needs:yaroslav` and write the question with 2–4 options.
8. Each time you add `needs:yaroslav`, start your comment with `@yaron1mo`. A Telegram message also goes to Yaroslav.

Do not merge by hand. Do not change the PR branch in a review. Do not read or print secrets.

## 4. Limits

- Claude (Sonnet by default): review 20 turns, `@claude` 25, specs 25, Claude task 80. Art workflows: model from the repo variable `ART_MODEL` (default Sonnet; set it to an Opus id only to test). Notion sync: Haiku, 30 turns.
- Mistral: at most 200 turns, 230 minutes per run.
- At most 3 review rounds per PR. Then Yaroslav decides.
- Daily token limits (Yaroslav, 2026-11-26): Claude 18% and Codex 19% of the weekly limit per day. The subscriptions do not show this percent to scripts. Stage 3 counts the tokens of each run for 1 week, compares them with the percent in the apps, and then sets the daily limits in tokens. Note: 18% per day for 7 days is 126% of a week.

## 5. Stages

| Stage | What | Status |
| --- | --- | --- |
| 0 | Claude review on PRs; `@claude` in comments; labels | Works (2026-11-26) |
| 1 | Mistral on the label `agent:mistral` (self-hosted runner) | Works (2026-11-27) |
| 2 | Codex on the label `agent:codex` (second runner on the same computer) | Works (2026-11-27) |
| 3 | Dispatcher (script, every 3 hours), spec writer (Sonnet), auto-merge, Telegram | Works (script since 2026-12-14) |
| 4 | Token counts per day and daily limits | Not started |

## 6. Dispatcher

The `Dispatcher` workflow runs every 3 hours (and by hand). It is a script without an AI model (`tools/office/dispatch.py`). Rules: `docs/agents/dispatcher.md`.
It also starts a new Claude review when an agent PR has new commits after the last review (at most 2 per run, at most 3 reviews per PR).
When open issues have `needs-spec`, the same workflow then starts Claude (Sonnet) to write the specs.

## 6a. Watchdog

The `Watchdog` workflow runs every 20 minutes without an AI model. It checks the newest run of each issue from the last 24 hours. It restarts a Mistral or Codex run that failed, or that runs for more than 70 minutes with no push to the agent branch for 50 minutes (cancel, then start again with `workflow_dispatch`). At most 3 restarts per issue in 24 hours; then `needs:yaroslav`. A run that says "not complete" continues at most 2 times in 24 hours. After a Codex usage limit, it does not restart Codex for 6 hours (Claude has the issue). Inside a Mistral run, Vibe is retried up to 4 times with a 3-minute pause when it fails (high demand).

## 6b. Codex runs: one branch, one session

Rules from 2026-11-27 (research: issue #44 took 5 runs and made 3 branches):
- One branch per issue: `codex/issue-<N>`. The workflow checks it out before Codex starts. One PR per branch.
- In one job, the workflow resumes the same Codex session (`codex exec resume --last`) when the last answer starts with `NOT COMPLETE`. At most 10 resumes and 200 minutes per job. Then the Watchdog continues.
- Codex writes a final answer only when all items are done, for a design decision, or for a broken tool.
- Split big art tasks: one unit per issue is best.

## 6c. Art steps: locked base, one step, Astra gate

Rules from 2026-11-30 (Yaroslav; PixelLab rounds 1–5 did not converge):
- Yaroslav writes the art brief in an issue, in his own words. Astra (CDO) writes the structured spec as a comment. Then Claude with PixelLab makes the step, and Astra reviews it (`ACCEPT` / `REWORK`, at most 2 tries). Workflow: `art-step.yml` (calls `art-make.yml` and `art-review.yml`).
- A step starts only from `docs/design/visual/approved/`. Nobody changes those files. One run = one change.
- Yaroslav gets images only after Astra ACCEPT and the Claude review. Branches `art/issue-<N>` do not go to Telegram by the push trigger.
- Brief: Claude copies Yaroslav's message into the issue word for word, with links to the start files only. Claude does not rewrite it. Astra writes the spec and the PixelLab call (with `.claude/skills/`); she asks Claude in the issue only when something is unclear. This keeps the tokens on one agent.
- Full rules: `docs/design/visual/standard.md` section 10a.

## 6d. Usage limits (Yaroslav, 2026-11-30)

The office works within the limits of each subscription. When Codex (Terra, Astra) hits its usage limit, Claude takes over its work until the limit resets:
- Codex tasks: `codex-task.yml` sees "usage limit" in the Codex output and starts `claude-task.yml` on the same branch `codex/issue-<N>`. Claude does code, data, tests and docs. Unity-only items stay for Codex.
- Astra in the art step: the spec and the review fall back to Claude with Astra's own instructions (`spec_claude`, `review_claude`). The comment says that Claude wrote it.


The `Auto-merge` workflow merges a PR when all these conditions are true:
- Claude (`claude[bot]`) added `ready-to-merge`.
- The PR is from `mistral/**` or `codex/**` into `codex/playable-steppe-patch-integration`.
- The PR has no `needs:yaroslav` label.
- All checks of the PR pass. If checks are still pending after 50 minutes, it does not merge.

When the PR changes game data (units, armour, stop, battle rules, obstacles, fields), Auto-merge starts `Model refit`.

Nothing merges into `main` without Yaroslav.

## 8. Telegram

The `Notify` workflow sends a Telegram message to Yaroslav when an issue or PR gets `needs:yaroslav`, when a PR merges, and when an agent run fails. Secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`. Without the secrets, it does nothing.

## 9. Safety

- The repo is public. The self-hosted runner runs only the workflow `mistral-task.yml`, which starts on a label. Only people with write access can add a label.
- Set "Require approval for all external contributors" in Settings > Actions > General, so that a PR from a fork cannot start a workflow without Yaroslav.
- Mistral pushes and opens PRs with Yaroslav's own git and gh login on his computer. A push with `GITHUB_TOKEN` does not start other workflows.

## 6e. Who does what (Yaroslav, 2026-12-06)

- **Codex (Terra)** is the bottleneck (one session, Unity, a usage limit). Give it only what needs Unity or the image generator: Unity scenes, Render, UI, concept art.
- **Claude in GitHub Actions** (`claude-task.yml`) takes all work without Unity in parallel: Sim, data, tests, tools, docs. Its PRs go to the integration branch.
- **Mistral** balance runs; **Astra** design questions and art review; **PixelLab** only finishes approved images (`standard.md` 10c).
- **Decisions for Yaroslav** are collected by the acting CTO and sent once a day as one list (`status.md` "Waiting for Yaroslav").
