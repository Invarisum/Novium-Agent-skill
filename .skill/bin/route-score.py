#!/usr/bin/env python3
"""
NOVIUM ROUTER CONFIDENCE SCORER
Scores a user request against each specialist skill description using keyword
overlap, returning (skill, confidence). Auto-route only when confidence >=
threshold; otherwise answer directly.

Usage:
  python .skill/bin/route-score.py "user request here"
  python .skill/bin/route-score.py --threshold 0.35 "user request"

Prints: SKILL<TAB>CONFIDENCE  e.g.  ceo-review	0.72
"""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SKILL_DIR = HERE / "skills"

SPECIALISTS = {
    "ceo-review":   ["new idea", "worth building", "pitch", "strategy", "scope", "ambition", "think bigger", "product", "founder", "10-star", "build", "app", "should i build", "is this worth"],
    "eng-review":   ["architecture", "data flow", "edge cases", "design makes sense", "review architecture", "lock the plan", "diagram", "system", "buildable", "api", "endpoint", "architecture", "database", "schema"],
    "review":       ["review code", "diff", "blocking bugs", "pre-landing", "look at my changes", "bugs that pass CI", "production", "code review", "pull request", "diff"],
    "qa":           ["test site", "find bugs", "qa", "does this work", "reproduce", "regression", "api", "cli", "webhook", "test", "bug", "reproduce", "quality"],
    "ship":         ["ship", "push", "create pr", "land this", "send it", "tests", "pr", "release", "deploy", "publish", "merge"],
    "plan":         ["spec", "file an issue", "turn into a ticket", "vague intent", "executable spec", "ticket", "issue", "plan"],
    "guard":        ["destructive", "rm -rf", "drop table", "force-push", "safety scope", "careful", "guard", "delete", "drop"],
    "delegate":     ["sub-task", "sub-agent", "worktree", "multi-agent", "parallel", "delegate", "merge", "split", "parallelize"],
    "context-save": ["save progress", "checkpoint", "save my work", "context-save", "save state"],
    "context-restore": ["resume", "where was i", "restore", "context-restore", "where was i"],
    "recall": ["past decision", "what did we decide", "what did we learn", "how did we fix", "why did we choose", "recall", "remember", "last time", "memory", "previous session", "prior decision", "did we already"],
}

request_parts = []
for a in sys.argv[1:]:
    if a in ("--threshold", "-t"):
        continue
    elif a.startswith("--threshold=") or a.startswith("-t="):
        continue
    else:
        request_parts.append(a)

request = " ".join(request_parts).strip()
if not request:
    request = sys.stdin.read().strip()

low = request.lower()
results = []
for skill, keywords in SPECIALISTS.items():
    matched = [kw for kw in keywords if kw in low]
    matched_count = len(matched)
    if matched_count > 0:
        # each matched keyword adds 0.4, capped at 1.0
        conf = min(1.0, matched_count * 0.4)
        results.append((conf, skill, matched))

results.sort(reverse=True)

if results:
    best_conf, best_skill, best_matched = results[0]
    if best_conf >= 0.4:
        print(f"{best_skill}\t{best_conf:.2f}")
    else:
        print(f"direct\t{best_conf:.2f}")
else:
    print(f"direct\t0.00")
