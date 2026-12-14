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
         "--json", "number,title,labels,createdAt", parse=True)


def busy(agent):
    for i in issues:
        ls = labels(i)
        if f"agent:{agent}" in ls:
            return True
        if "in-progress" in ls and (agent in i["title"].lower() or any(agent in l for l in ls)):
            return True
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
    if "ready-to-merge" in ls and "needs:yaroslav" not in ls and age(p["createdAt"]) > timedelta(hours=2):
        n = str(p["number"])
        try:
            checks = gh("pr", "checks", n)
        except subprocess.CalledProcessError as e:
            checks = e.stdout or ""
        bad = [l.split("\t")[0] for l in checks.splitlines() if "\tfail" in l or "\tpending" in l]
        why = ", ".join(bad[:5]) or "no failed check found"
        act("pr", "comment", n, "--body", f"Dispatcher: ready-to-merge for more than 2 hours. Checks: {why}. @yaron1mo")
        act("pr", "edit", n, "--add-label", "needs:yaroslav", note=f"PR #{n} not merged ({why})")

# 5. Report. Write to the log issue only when something happened (less noise).
summary = f"{NOW:%Y-%m-%d %H:%M} UTC. " + ("; ".join(done) + "." if done else "Nothing to do.") + \
          f" Free: {', '.join(free) or 'none'}."
print(summary)
if done:
    log = [i for i in issues if i["title"].strip().lower() == "dispatcher log"]
    if log:
        act("issue", "comment", str(log[0]["number"]), "--body", summary)
