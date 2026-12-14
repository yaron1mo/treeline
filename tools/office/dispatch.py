#!/usr/bin/env python3
"""Treeline dispatcher without an AI model (Yaroslav, 2026-12-14: cut token use).

Rules: docs/agents/dispatcher.md. Usage: python3 tools/office/dispatch.py <owner/repo>
Env: GH_TOKEN (needs issues, pull-requests and actions write), DRY_RUN=1 to only print.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

REPO = sys.argv[1]
DRY = os.environ.get("DRY_RUN") == "1"
NOW = datetime.now(timezone.utc)
AGENTS = {"mistral": "mistral-task.yml", "codex": "codex-task.yml", "design": "design-task.yml"}
done = []


def gh(*args, parse=False):
    cmd = ["gh", *args, "--repo", REPO]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    return json.loads(out) if parse else out


def act(*args, note=None):
    print("ACT:", " ".join(args))
    if note:
        done.append(note)
    if not DRY:
        gh(*args)


def age(ts):
    return NOW - datetime.fromisoformat(ts.replace("Z", "+00:00"))


def labels(item):
    return {l["name"] for l in item.get("labels", [])}


issues = gh("issue", "list", "--state", "open", "--limit", "200",
            "--json", "number,title,labels,updatedAt", parse=True)
prs = gh("pr", "list", "--state", "open", "--limit", "100",
         "--json", "number,title,labels,createdAt,headRefName,isDraft", parse=True)


def api(path):
    out = subprocess.run(["gh", "api", path], capture_output=True, text=True).stdout
    try:
        return json.loads(out)
    except ValueError:
        return []


def label_age(n, name):
    """Time since the label was last added (PR created time if no event is found)."""
    times = [e["created_at"] for e in api(f"repos/{REPO}/issues/{n}/events?per_page=100")
             if e.get("event") == "labeled" and e.get("label", {}).get("name") == name]
    return age(times[-1]) if times else None


def running(agent):
    """True when the agent's workflow has a queued or running run (the real state, not only labels)."""
    for status in ("in_progress", "queued"):
        runs = api(f"repos/{REPO}/actions/workflows/{AGENTS[agent]}/runs?status={status}&per_page=1")
        if isinstance(runs, dict) and runs.get("total_count"):
            return True
    return False


def busy(agent):
    # Before 2026-12-14 a label alone made the agent busy. A label that stayed after a run that never started
    # (#177, #181: agent:codex from 7-8 December) blocked the queue of that agent for days.
    if running(agent):
        return True
    for i in issues:
        ls = labels(i)
        if f"agent:{agent}" in ls and "needs:yaroslav" not in ls and age(i["updatedAt"]) > timedelta(hours=6):
            n = str(i["number"])
            act("issue", "comment", n, "--body",
                f"Dispatcher: label agent:{agent}, but no {agent} run for 6 hours. Start again (remove and add the label) or remove it. @yaron1mo")
            act("issue", "edit", n, "--add-label", "needs:yaroslav", note=f"#{n} stale agent:{agent}")
    return False


# 2. Give one ready task to each free agent.
free = []
for agent, wf in AGENTS.items():
    if busy(agent):
        continue
    ready = sorted(
        (i for i in issues
         if f"queue:{agent}" in labels(i) and not labels(i) & {"needs:yaroslav", "needs-spec"}),
        key=lambda i: i["number"])
    if not ready:
        free.append(agent)
        continue
    n = str(ready[0]["number"])
    act("issue", "edit", n, "--remove-label", f"queue:{agent}", "--add-label", f"agent:{agent}")
    # A label set with GITHUB_TOKEN does not start a workflow, so start it directly.
    act("workflow", "run", wf, "-f", f"issue={n}")
    act("issue", "comment", n, "--body", f"Dispatcher: started {agent}.", note=f"started {agent} on #{n}")

# 3. Find stuck work. Failed or stalled runs: the Watchdog restarts them.
for i in issues:
    ls = labels(i)
    if "in-progress" in ls and "needs:yaroslav" not in ls and age(i["updatedAt"]) > timedelta(hours=5):
        n = str(i["number"])
        act("issue", "comment", n, "--body",
            "Dispatcher: no progress for 5 hours. The runner computer may be off. @yaron1mo")
        act("issue", "edit", n, "--add-label", "needs:yaroslav", note=f"#{n} no progress 5 h")

for p in prs:
    ls = labels(p)
    waited = label_age(p["number"], "ready-to-merge") if "ready-to-merge" in ls else None
    if waited and "needs:yaroslav" not in ls and waited > timedelta(hours=2):
        n = str(p["number"])
        try:
            checks = gh("pr", "checks", n)
        except subprocess.CalledProcessError as e:
            checks = e.stdout or ""
        bad = [l.split("\t")[0] for l in checks.splitlines() if "\tfail" in l or "\tpending" in l]
        why = ", ".join(bad[:5]) or "no failed check found"
        act("pr", "comment", n, "--body", f"Dispatcher: ready-to-merge for more than 2 hours. Checks: {why}. @yaron1mo")
        act("pr", "edit", n, "--add-label", "needs:yaroslav", note=f"PR #{n} not merged ({why})")

# 3.3 New review after changes (2026-12-14). claude-review.yml starts only when a PR opens; nothing started a
# review after the agent pushed the changes that the review asked for. Start it when the PR has commits newer than
# the last Claude review, the newest commit is 30 minutes old (the agent stopped), and Claude reviewed fewer than 3 times.
AGENT_BRANCHES = ("mistral/", "codex/", "design/")
INTEGRATION = "codex/playable-steppe-patch-integration"
rereviews = 0
for p in prs:
    if rereviews >= 2:
        break  # at most 2 new reviews per run (token limit)
    ls = labels(p)
    if (p["isDraft"] or p["headRefName"] == INTEGRATION or not p["headRefName"].startswith(AGENT_BRANCHES)
            or ls & {"ready-to-merge", "needs:yaroslav"}):
        continue
    n = str(p["number"])
    info = gh("pr", "view", n, "--json", "commits,comments,reviews", parse=True)
    if not info["commits"]:
        continue
    last_commit = info["commits"][-1]["committedDate"]
    reviews = [c["createdAt"] for c in info["comments"] + info["reviews"]
               if c.get("author", {}).get("login") in ("claude", "claude[bot]")]
    if not reviews or len(reviews) >= 3:
        continue  # first review: claude-review.yml; 3 or more: Claude adds needs:yaroslav by office.md section 3
    if age(last_commit) > timedelta(minutes=30) and last_commit > max(reviews):
        act("workflow", "run", "claude-review.yml", "-f", f"pr={n}", note=f"new review of PR #{n}")
        rereviews += 1

# 5. Report. Write to the log issue only when something happened (less noise).
summary = f"{NOW:%Y-%m-%d %H:%M} UTC. " + ("; ".join(done) + "." if done else "Nothing to do.") + \
          f" Free: {', '.join(free) or 'none'}."
print(summary)
if done:
    log = [i for i in issues if i["title"].strip().lower() == "dispatcher log"]
    if log:
        act("issue", "comment", str(log[0]["number"]), "--body", summary)
