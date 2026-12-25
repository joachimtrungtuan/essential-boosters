#!/usr/bin/env python3
"""Claude Code PreToolUse hook: run the full suite before the agent commits.

Reads the hook event on stdin. When the shell command is a `git commit`, it
runs the `full_suite` commands from `.agent-workflow.json` at the project root,
in order. The first failure denies the commit and hands the tail of the output
back to the agent. An empty list or a missing config lets the commit through.

This gates the agent's commits only. `pre-commit` in the same folder is the
plain-git equivalent for other runtimes; install one or the other, not both,
or the suite runs twice. Standard library only.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

# `git commit`, also behind options such as `git -C path commit`.
COMMIT_RE = re.compile(r"(?:^|[\s;&|(`])git\b[^;&|\n]*?\bcommit\b")
TAIL_LINES = 40


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(event, dict) or event.get("tool_name") != "Bash":
        return 0
    command = str((event.get("tool_input") or {}).get("command") or "")
    if not COMMIT_RE.search(command):
        return 0

    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".")
    try:
        data = json.loads((root / ".agent-workflow.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    suite = data.get("full_suite") if isinstance(data, dict) else None
    if not isinstance(suite, list):
        return 0

    for step in suite:
        if not isinstance(step, str) or not step.strip():
            continue
        run = subprocess.run(step, shell=True, cwd=root, capture_output=True, text=True)
        if run.returncode != 0:
            tail = "\n".join((run.stdout + run.stderr).splitlines()[-TAIL_LINES:])
            print(json.dumps({
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": (
                        f"Full suite failed at '{step}', so the commit is stopped. "
                        f"Fix the failure, then commit again.\n{tail}"
                    ),
                }
            }))
            return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
